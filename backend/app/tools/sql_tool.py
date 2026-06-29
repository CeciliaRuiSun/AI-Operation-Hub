import json
import re
from typing import Any

import sqlparse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.model_router import TaskType
from app.services.openai_service import OpenAIService
from app.tools.base import AgentTool, ToolResult

FORBIDDEN_SQL = re.compile(
    r"\b(insert|update|delete|drop|alter|truncate|create|grant|revoke|copy|execute|call)\b",
    re.IGNORECASE,
)

SCHEMA_CONTEXT = """
Available read-only supply-chain tables:
- shipments(shipment_number, origin, destination, carrier, status, planned_delivery_date,
  actual_delivery_date, delay_days, sku, quantity)
- inventory(sku, product_name, warehouse, quantity_on_hand, reorder_point, unit_cost)
- suppliers(name, region, reliability_score)
- purchase_orders(po_number, supplier_id, sku, quantity, status, expected_date)

Return PostgreSQL SELECT statements only. Prefer LIMIT 25 unless the user asks otherwise.
"""


class SQLTool(AgentTool):
    """Tool that translates business questions into safe supply-chain SQL."""

    name = "sql_query"
    description = "Answer questions about supply-chain data by generating and running safe read-only SQL."
    parameters = {
        "type": "object",
        "properties": {
            "question": {
                "type": "string",
                "description": "Natural language question to answer with supply-chain SQL.",
            }
        },
        "required": ["question"],
        "additionalProperties": False,
    }

    def __init__(self, session: AsyncSession, openai_service: OpenAIService | None = None) -> None:
        self.session = session
        self.openai_service = openai_service or OpenAIService()

    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        """Generate SQL, validate it, run it, and return structured rows."""

        question = str(arguments["question"])
        sql = await self._generate_sql(question)
        validated_sql = validate_read_only_sql(sql)

        # text() lets SQLAlchemy execute the generated query while still using
        # the managed async session and connection pool.
        result = await self.session.execute(text(validated_sql))
        rows = [dict(row._mapping) for row in result.fetchall()]

        return ToolResult(
            content=json.dumps({"sql": validated_sql, "rows": rows}, default=str),
            metadata={"sql": validated_sql, "row_count": len(rows)},
        )

    async def _generate_sql(self, question: str) -> str:
        """Ask the LLM for SQL, or use a deterministic fallback locally."""

        if not self.openai_service.client:
            return heuristic_sql(question)

        try:
            response = await self.openai_service.response(
                instructions=(
                    "You are a senior analytics engineer. Generate exactly one safe PostgreSQL SELECT "
                    f"query. Do not include markdown.\n{SCHEMA_CONTEXT}"
                ),
                input_messages=[{"role": "user", "content": question}],
                task_type=TaskType.EXTRACTION,
            )
            output_text = getattr(response, "output_text", "").strip()
            return output_text or heuristic_sql(question)
        except Exception:
            return heuristic_sql(question)


def heuristic_sql(question: str) -> str:
    """Return simple read-only SQL when no model client is available."""

    normalized = question.lower()
    requested_limit = _requested_limit(normalized)
    if "delayed" in normalized or "delay" in normalized:
        return f"""
        SELECT shipment_number, carrier, origin, destination, status, delay_days, sku, quantity
        FROM shipments
        WHERE delay_days > 0
        ORDER BY delay_days DESC
        LIMIT {requested_limit}
        """
    if "low" in normalized or "reorder" in normalized or "stock" in normalized:
        return f"""
        SELECT sku, product_name, warehouse, quantity_on_hand, reorder_point, unit_cost
        FROM inventory
        WHERE quantity_on_hand <= reorder_point
        ORDER BY quantity_on_hand ASC
        LIMIT {requested_limit}
        """
    if "inventory" in normalized or "inventories" in normalized:
        return f"""
        SELECT sku, product_name, warehouse, quantity_on_hand, reorder_point, unit_cost
        FROM inventory
        ORDER BY quantity_on_hand DESC
        LIMIT {requested_limit}
        """
    if "supplier" in normalized:
        return f"""
        SELECT name, region, reliability_score
        FROM suppliers
        ORDER BY reliability_score ASC
        LIMIT {requested_limit}
        """
    return (
        "SELECT sku, product_name, warehouse, quantity_on_hand, reorder_point "
        f"FROM inventory LIMIT {requested_limit}"
    )


def _requested_limit(question: str) -> int:
    """Extract phrases like 'top 3' while enforcing a small max result size."""

    match = re.search(r"\btop\s+(\d+)\b", question)
    if not match:
        return 25
    return max(1, min(int(match.group(1)), 25))


def validate_read_only_sql(sql: str) -> str:
    """Reject generated SQL that could modify data or run multiple statements."""

    cleaned = sql.strip().rstrip(";")
    statements = sqlparse.parse(cleaned)
    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    first_token = statements[0].token_first(skip_cm=True)
    if not first_token or first_token.normalized.upper() not in {"SELECT", "WITH"}:
        raise ValueError("Only SELECT or WITH queries are allowed.")

    if FORBIDDEN_SQL.search(cleaned):
        raise ValueError("SQL contains a forbidden write or DDL keyword.")

    if ";" in cleaned:
        raise ValueError("Semicolons are not allowed inside SQL.")

    return cleaned
