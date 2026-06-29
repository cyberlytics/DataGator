from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.messages import AIMessage, HumanMessage

import pytest
from fastapi.testclient import TestClient

from modules.orchestrator.main import app, llm_service, filter_schema
from modules.orchestrator.llm_handler import LLMHandler

client = TestClient(app)


@patch("modules.orchestrator.main.compiled_graph")
def test_route_direct_llm_response(mock_graph):
    mock_graph.ainvoke = AsyncMock(
        return_value={
            "messages": [
                AIMessage(content="Hello! I am the central orchestrator. How can I help you today?")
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
        AIMessage(
            content="",
            tool_calls=[
                {
                    "id": "call_sql_01",
                    "name": "run_query",
                    "args": {"query": "SELECT revenue FROM sales WHERE year=2024"},
                }
            ],
        ),
        AIMessage(
            content="According to the database, the revenue for 2024 was €50,000."
        )
    ]

    inputs = {
        "iteration": 0,
        "system_prompt": "You are a helpful assistant.",
        "user_question": "What was the revenue for 2024?",
        "messages": [],
        "plotly_json": None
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
        AIMessage(
            content="",
            tool_calls=[
                {
                    "id": "c1",
                    "name": "run_query",
                    "args": {"query": "SELECT * FROM sales"},
                }
            ],
        ),
        AIMessage(
            content="",
            tool_calls=[
                {"id": "c2", "name": "create_chart", "args": {"data": "[...]"}}
            ],
        ),
        AIMessage(
            content="I have loaded the data and generated the bar chart for you: http://localhost/chart.png"
        ),
    ]

    inputs = {
        "iteration": 0,
        "system_prompt": "You are a helpful assistant.",
        "user_question": "Create a chart from the revenues.",
        "messages": [],
        "plotly_json": None
    }
    final_state = await compiled_graph.ainvoke(inputs)

    assert llm_service.generate_response.call_count == 3
    assert mock_execute_mcp.call_count == 2

    called_tools = [call.args[0] for call in mock_execute_mcp.call_args_list]
    assert "run_query" in called_tools
    assert "create_chart" in called_tools

    last_msg = final_state["messages"][-1]
    assert "chart.png" in last_msg.content

@patch("modules.orchestrator.llm_handler.ChatOllama")
def test_generate_respone(mock_ollama_class):
    mock_model = MagicMock()
    mock_ollama_class.return_value = mock_model

    mock_response = AIMessage(content="Response")
    mock_model.invoke.return_value = mock_response
    
    handler = LLMHandler(model_name="test-model", temperature=0.5)

    messages = [HumanMessage(content="Hello!")]
    result = handler.generate_response(messages)

    assert result.content == "Response"
    mock_model.invoke.assert_called_once()

@patch("modules.orchestrator.llm_handler.ChatOllama")
def test_generate_respone_with_tools(mock_ollama_class):
    mock_model = MagicMock()
    mock_ollama_class.return_value = mock_model

    mock_model_with_tools = MagicMock()
    mock_model.bind_tools.return_value = mock_model_with_tools

    mock_response = AIMessage(
        content="",
        tool_calls=[{"id": "call_1", "name": "run_query", "args": {"query": "SELECT *"}}]
    )
    mock_model_with_tools.invoke.return_value = mock_response

    handler = LLMHandler(model_name="test-model", temperature=0.5)

    tools = [{"type": "function", "function": {"name": "run_query", "description": "Execute SQL"}}]
    messages = [HumanMessage(content="Give me EVERYTHING please :)")]

    result = handler.generate_response(messages, tools=tools)

    mock_model.bind_tools.assert_called_once_with(tools)
    mock_model_with_tools.invoke.assert_called_once()
    assert len(result.tool_calls) == 1
    assert result.tool_calls[0]["name"] == "run_query"

@patch("modules.orchestrator.llm_handler.ChatOllama")
def test_generate_response_error_case(mock_ollama_class):
    mock_model = MagicMock()
    mock_ollama_class.return_value = mock_model

    mock_model.invoke.side_effect = RuntimeError("Ollama connection failed")

    handler = LLMHandler(model_name="test-model", temperature=0.5)
    messages = [HumanMessage(content="Test")]

    with pytest.raises(RuntimeError, match="Ollama connection failed"):
        handler.generate_response(messages)


def test_filter_schema_matches_relevant_tables():
    schema = {
        "users": [
            {"column": "user_id", "type": "INTEGER"},
            {"column": "name", "type": "VARCHAR"},
            {"column": "email", "type": "VARCHAR"},
            {"column": "city", "type": "VARCHAR"},
        ],
        "drivers": [
            {"column": "driver_id", "type": "INTEGER"},
            {"column": "user_id", "type": "INTEGER"},
            {"column": "vehicle_make", "type": "VARCHAR"},
            {"column": "rating", "type": "REAL"},
        ],
        "riders": [
            {"column": "rider_id", "type": "INTEGER"},
            {"column": "user_id", "type": "INTEGER"},
            {"column": "total_trips", "type": "INTEGER"},
        ],
        "trips": [
            {"column": "trip_id", "type": "INTEGER"},
            {"column": "driver_id", "type": "INTEGER"},
            {"column": "rider_id", "type": "INTEGER"},
            {"column": "distance_km", "type": "REAL"},
            {"column": "total_fare", "type": "REAL"},
        ],
        "locations": [
            {"column": "location_id", "type": "INTEGER"},
            {"column": "zone_name", "type": "VARCHAR"},
        ],
        "payments": [
            {"column": "payment_id", "type": "INTEGER"},
            {"column": "trip_id", "type": "INTEGER"},
            {"column": "amount", "type": "REAL"},
        ],
    }
    
    user_question = "Show me the top-rated drivers and their vehicles"
    
    result = filter_schema(schema, user_question)
    
    assert "drivers" in result
    assert "users" in result # included because user_id is a foreign key in drivers
    assert "riders" not in result
    assert "payments" not in result
    assert "trips" not in result