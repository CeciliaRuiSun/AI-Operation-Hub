import pytest

from app.tools.sql_tool import heuristic_sql, validate_read_only_sql


def test_validate_allows_select() -> None:
    sql = validate_read_only_sql("SELECT * FROM shipments LIMIT 10;")
    assert sql == "SELECT * FROM shipments LIMIT 10"


def test_validate_blocks_delete() -> None:
    with pytest.raises(ValueError):
        validate_read_only_sql("DELETE FROM shipments")


def test_validate_blocks_multiple_statements() -> None:
    with pytest.raises(ValueError):
        validate_read_only_sql("SELECT * FROM shipments; DROP TABLE shipments")


def test_heuristic_sql_respects_top_inventory_limit() -> None:
    sql = heuristic_sql("Which are the top 3 inventories?")

    assert "ORDER BY quantity_on_hand DESC" in sql
    assert "LIMIT 3" in sql
