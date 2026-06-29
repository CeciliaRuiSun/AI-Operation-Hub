import json

from app.agents.react_agent import _fallback_summary, _heuristic_tool


def test_sql_fallback_answers_delayed_shipments_question() -> None:
    content = json.dumps(
        {
            "sql": "SELECT shipment_number, delay_days FROM shipments",
            "rows": [
                {
                    "shipment_number": "SHP-1004",
                    "delay_days": 6,
                    "origin": "Newark",
                    "destination": "Dallas",
                    "carrier": "Harbor Freight",
                    "sku": "SKU-AX100",
                    "quantity": 40,
                },
                {
                    "shipment_number": "SHP-1001",
                    "delay_days": 4,
                    "origin": "Reno",
                    "destination": "Dallas",
                    "carrier": "FreightWave",
                    "sku": "SKU-BT220",
                    "quantity": 180,
                },
            ],
        }
    )

    answer = _fallback_summary("sql_query", "What are the top delayed shipments?", content)

    assert "SHP-1004: 6 days delayed" in answer
    assert "SHP-1001: 4 days delayed" in answer
    assert "```sql" not in answer


def test_sql_fallback_handles_empty_results() -> None:
    content = json.dumps({"sql": "SELECT * FROM shipments", "rows": []})

    answer = _fallback_summary("sql_query", "Show shipments", content)

    assert answer == "No matching records were found."


def test_inventories_word_selects_sql_tool() -> None:
    assert _heuristic_tool("Which are the top 3 inventories?") == "sql_query"


def test_sql_fallback_formats_inventory_results() -> None:
    content = json.dumps(
        {
            "sql": "SELECT * FROM inventory ORDER BY quantity_on_hand DESC LIMIT 3",
            "rows": [
                {
                    "sku": "SKU-BT220",
                    "product_name": "Battery Module",
                    "warehouse": "Reno",
                    "quantity_on_hand": 420,
                }
            ],
        }
    )

    answer = _fallback_summary("sql_query", "Which are the top 3 inventories?", content)

    assert "Battery Module (SKU-BT220): 420 units at Reno" in answer
