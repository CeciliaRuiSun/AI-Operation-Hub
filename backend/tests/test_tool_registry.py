from app.tools.registry import ToolRegistry


def test_tool_registry_for_session_registers_expected_tools() -> None:
    registry = ToolRegistry.for_session(session=None)  # type: ignore[arg-type]

    assert registry.names() == ["sql_query", "document_search", "python_analysis"]
