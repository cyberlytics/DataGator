import json
import os
from typing import Annotated, Any, Dict, List, TypedDict

import uvicorn
from fastapi import FastAPI, HTTPException
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from .llm_handler import LLMHandler
from mcp import ClientSession
from mcp.client.sse import sse_client
from pydantic import BaseModel

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], # Svelte dev server
    allow_methods=["*"],
    allow_headers=["*"],
)
llm_service = LLMHandler()


class IncomingMessage(BaseModel):
    """
    Model representing an incoming message request.

    Attributes:
        sender (str): The sender of the message.
        text (str): The text content of the message.
        target (str): The requested target.
    """
    sender: str
    text: str
    target: str


DATA_PROC_BASE = os.getenv("DATA_PROC_URL", "http://localhost:8001").rstrip("/")
SQL_MCP_BASE = os.getenv("SQL_MCP_URL", "http://localhost:8002").rstrip("/")

MCP_SERVER = {
    "python-mcp": f"{DATA_PROC_BASE}/sse",
    "sql-mcp": f"{SQL_MCP_BASE}/sse",
}

DYNAMIC_TOOL_REGISTRY: Dict[str, str] = {}


class AgentState(TypedDict):
    """
    Represents the internal state of the LangGraph agent.

    Attributes:
        messages (Annotated[list, add_messages]): The accumulated list of chat messages.
    """
    messages: Annotated[list, add_messages]


# ------------------------- MCP Tools -------------------------


async def fetch_tools() -> List[Dict[str, Any]]:
    """
    Fetches tools from all MCP server.

    Returns:
        List[Dict[str, Any]]: A list of tools.
    """
    tools = []
    DYNAMIC_TOOL_REGISTRY.clear()

    for server_id, url in MCP_SERVER.items():
        try:
            async with sse_client(url) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    mcp_response = await session.list_tools()
                    for tool in mcp_response.tools:
                        DYNAMIC_TOOL_REGISTRY[tool.name] = url
                        tools.append(
                            {
                                "type": "function",
                                "function": {
                                    "name": tool.name,
                                    "description": tool.description,
                                    "parameters": tool.inputSchema,
                                },
                            }
                        )
        except Exception as exc:
            print(f"Failed to connect to MCP server '{server_id}' at {url}: {exc}")
            continue
    return tools


async def execute_mcp_tool(tool_name: str, arguments: dict) -> str:
    """
    Executes a specific tool on the target MCP server.

    Args:
        tool_name (str): The name of the tool to execute.
        arguments (dict): The arguments to pass to the tool.

    Returns:
        str: The text response from the executed tool.
    """
    url = DYNAMIC_TOOL_REGISTRY.get(tool_name)
    if not url:
        return f"Error: No active server found for tool '{tool_name}'"

    try:
        async with sse_client(url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                mcp_result = await session.call_tool(tool_name, arguments=arguments)
                text_response = "".join(
                    [
                        content.text
                        for content in mcp_result.content
                        if hasattr(content, "text")
                    ]
                )

                return text_response

    except Exception as e:
        return f"Error executing tool '{tool_name}' via MCP: {str(e)}"


# ------------------------- LangGraph -------------------------


async def llm_node(state: AgentState):
    """
    LangGraph node that passes the current conversation state to the LLM.

    Fetches available MCP tools and provides them to the LLM.

    Args:
        state (AgentState): The current state of the agent workflow.

    Returns:
        Dict[str, List[Any]]: Dictionary containing the LLM response message to update the state.
    """
    raw_tools = await fetch_tools()
    response = llm_service.generate_response(
        messages=state["messages"], tools=raw_tools if raw_tools else None
    )
    return {"messages": [response]}


async def tool_execution_node(state: AgentState):
    """
    LangGraph node that processes and executes requested tool calls from the last LLM response.

    Args:
        state (AgentState): The current state of the agent workflow.

    Returns:
        Dict[str, List[Dict[str, Any]]]: Dictionary containing the list of tool execution results.
    """
    last_message = state["messages"][-1]
    tool_responses = []

    tool_calls = []
    if isinstance(last_message, dict):
        tool_calls = last_message.get("tool_calls", []) or []
    elif hasattr(last_message, "tool_calls"):
        tool_calls = last_message.tool_calls or []

    for tool_call in tool_calls:
        if isinstance(tool_call, dict):
            tool_name = tool_call["name"]
            arguments = tool_call["args"]
            tool_call_id = tool_call.get("id")
        else:
            tool_name = tool_call.name
            arguments = tool_call.args
            tool_call_id = tool_call.id

        mcp_result = await execute_mcp_tool(tool_name, arguments)

        tool_responses.append(
            {
                "role": "tool",
                "name": tool_name,
                "content": mcp_result,
                "tool_call_id": tool_call_id,
            }
        )
    return {"messages": tool_responses}


# ------------------------- Graph creation -------------------------


def route_decision(state: AgentState):
    """
    Determins the next step in the workflow graph.

    Args:
        state (AgentState): The current state of the agent workflow.

    Returns:
        str: 'execute_tools' if the LLM requested tool executions, otherwise 'END'.
    """
    last_message = state["messages"][-1]
    tool_calls = None
    if isinstance(last_message, dict):
        tool_calls = last_message.get("tool_calls")
    elif hasattr(last_message, "tool_calls"):
        tool_calls = last_message.tool_calls

    if tool_calls:
        return "execute_tools"

    return END


def build_graph():
    """
    Builds the LangGraph state workflow.

    Returns:
        CompiledGraph: The executable compiled representation of the state graph.
    """
    workflow = StateGraph(AgentState)
    workflow.add_node("llm", llm_node)
    workflow.add_node("execute_tools", tool_execution_node)
    workflow.add_edge(START, "llm")

    workflow.add_conditional_edges(
        "llm", route_decision, {"execute_tools": "execute_tools", END: END}
    )

    workflow.add_edge("execute_tools", "llm")
    return workflow.compile()


compiled_graph = build_graph()

# ------------------------- FastAPI -------------------------


@app.post("/route")
async def route_message(message: IncomingMessage):
    """
    API endpoint that receives user requests and processes them via the LangGraph agent.

    Args:
        message (IncomingMessage): The incoming user message.

    Returns:
        Dict[str, str]: The final orchestrated response targeted back to the user.

    Raises:
        HTTPException: If an error occurs during graph execution (500 status code).
    """
    initial_messages = [
        {
            "role": "system",
            "content": "Use the tools provided to answer the user questions.",
        },
        {"role": "user", "content": message.text},
    ]

    try:
        final_state = await compiled_graph.ainvoke({"messages": initial_messages})
        last_message = final_state["messages"][-1]

        if isinstance(last_message, dict):
            response_text = last_message.get("content", "")
        else:
            response_text = getattr(last_message, "content", "")

        return {"sender": "orchestrator", "text": response_text, "target": "user"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/route_test")
async def route_message_test(message: IncomingMessage) -> Dict[str, str]:
    """
    Test method, which returns the MCP tools.

    Args:
        message (IncomingMessage): The incoming user message.

    Returns:
        Dict[str, str]: A dictionary matching the standard router response format,
                        containing all available tools as a JSON string.
    """
    try:
        available_tools = await fetch_tools()
        tools_json_string = json.dumps(available_tools, indent=2, ensure_ascii=False)
        
        return {
            "sender": "orchestrator-test", 
            "text": tools_json_string, 
            "target": "user"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test Endpoint Error: {str(e)}")

# ------------------------- Main -------------------------

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
