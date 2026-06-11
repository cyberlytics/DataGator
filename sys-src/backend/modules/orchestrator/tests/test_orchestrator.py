from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from modules.orchestrator.main import app, llm_service

client = TestClient(app)


@patch("modules.orchestrator.main.compiled_graph")
def test_route_direct_llm_response(mock_graph):
    mock_graph.ainvoke = AsyncMock(
        return_value={
            "messages": [
                {
                    "role": "assistant",
                    "content": "Hello! I am the central orchestrator. How can I help you today?",
                }
            ]
        }
    )

    payload = {
        "sender": "user",
        "text": "Hello, who are you?",
        "target": "orchestrator",
    }

    response = client.post("/route", json=payload)

    assert response.status_code == 200
    json_data = response.json()
    assert json_data["sender"] == "orchestrator"
    assert json_data["target"] == "user"
    assert "central orchestrator" in json_data["text"]


@pytest.mark.asyncio
@patch("modules.orchestrator.main.fetch_tools", new_callable=AsyncMock)
@patch("modules.orchestrator.main.execute_mcp_tool", new_callable=AsyncMock)
async def test_route_sql_loop(mock_execute_mcp, mock_fetch_tools):
    from modules.orchestrator.main import compiled_graph

    mock_fetch_tools.return_value = [
        {"type": "function", "function": {"name": "run_query"}}
    ]
    mock_execute_mcp.return_value = "[{'year': 2024, 'revenue': 50000}]"

    llm_service.generate_response = MagicMock()
    llm_service.generate_response.side_effect = [
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "id": "call_sql_01",
                    "name": "run_query",
                    "args": {"query": "SELECT revenue FROM sales WHERE year=2024"},
                }
            ],
        },
        {
            "role": "assistant",
            "content": "According to the database, the revenue for 2024 was €50,000.",
            "tool_calls": None,
        },
    ]

    inputs = {
        "messages": [{"role": "user", "content": "What was the revenue for 2024?"}]
    }
    final_state = await compiled_graph.ainvoke(inputs)

    assert llm_service.generate_response.call_count == 2
    mock_execute_mcp.assert_called_once_with(
        "run_query", {"query": "SELECT revenue FROM sales WHERE year=2024"}
    )

    last_msg = final_state["messages"][-1]
    assert "50,000" in last_msg.content


@pytest.mark.asyncio
@patch("modules.orchestrator.main.fetch_tools", new_callable=AsyncMock)
@patch("modules.orchestrator.main.execute_mcp_tool", new_callable=AsyncMock)
async def test_route_sql_and_chart_chain(mock_execute_mcp, mock_fetch_tools):
    from modules.orchestrator.main import compiled_graph

    mock_fetch_tools.return_value = [
        {"type": "function", "function": {"name": "run_query"}},
        {"type": "function", "function": {"name": "create_chart"}},
    ]

    def mcp_side_effect(tool_name, arguments):
        if tool_name == "run_query":
            return "[{'month': 'Jan', 'value': 10}, {'month': 'Feb', 'value': 20}]"
        elif tool_name == "create_chart":
            return "{'status': 'success', 'chart_url': 'http://localhost/chart.png'}"
        return "Error"

    mock_execute_mcp.side_effect = mcp_side_effect

    llm_service.generate_response = MagicMock()
    llm_service.generate_response.side_effect = [
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "id": "c1",
                    "name": "run_query",
                    "args": {"query": "SELECT * FROM sales"},
                }
            ],
        },
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {"id": "c2", "name": "create_chart", "args": {"data": "[...]"}}
            ],
        },
        {
            "role": "assistant",
            "content": "I have loaded the data and generated the bar chart for you: http://localhost/chart.png",
            "tool_calls": None,
        },
    ]

    inputs = {
        "messages": [{"role": "user", "content": "Create a chart from the revenues."}]
    }
    final_state = await compiled_graph.ainvoke(inputs)

    assert llm_service.generate_response.call_count == 3
    assert mock_execute_mcp.call_count == 2

    called_tools = [call.args[0] for call in mock_execute_mcp.call_args_list]
    assert "run_query" in called_tools
    assert "create_chart" in called_tools

    last_msg = final_state["messages"][-1]
    assert "chart.png" in last_msg.content
