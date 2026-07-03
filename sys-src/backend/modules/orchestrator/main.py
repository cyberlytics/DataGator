import json
from logger_config import configure_logging
import os
import string
from typing import Annotated, Any, Dict, List, TypedDict

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from mcp import ClientSession
from mcp.client.sse import sse_client
from pydantic import BaseModel
from rapidfuzz import process, fuzz
import nltk

from .llm_handler import LLMHandler

# ------------------------- Logging Setup -------------------------

logger = configure_logging("orchestrator")

# ------------------------- FastAPI Setup -------------------------

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], # Svelte dev server
    allow_methods=["*"],
    allow_headers=["*"],
)
llm_service = LLMHandler()

# ------------------------- Classes and constants -------------------------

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

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPT_PATH = os.path.join(CURRENT_DIR, "system-prompt.txt")
with open(PROMPT_PATH, "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()


class AgentState(TypedDict):
    """
    Represents the internal state of the LangGraph agent.

    Attributes:
        iteration (int): The current number of iterations the agent has gone through.
        system_prompt (str): The system prompt containing the DataGator persona.
        user_question (str): The question asked by the user.
        messages (Annotated[list, add_messages]): The accumulated list of chat messages.
    """
    iteration: int
    system_prompt: str
    user_question: str
    messages: Annotated[list, add_messages]
    plotly_json: dict | None = None  


# ------------------------- MCP Tools -------------------------


async def fetch_tools() -> List[Dict[str, Any]]:
    """
    Fetches tools from all MCP server.

    Returns:
        List[Dict[str, Any]]: A list of tools.
    """
    tools = []
    local_registry_update = {}

    for server_id, url in MCP_SERVER.items():
        try:
            logger.info(f"Fetching tools from MCP server '{server_id}' at {url}")
            async with sse_client(url) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    mcp_response = await session.list_tools()
                    logger.info(f"Available tools from '{server_id}': {[t.name for t in mcp_response.tools]}")
                    for tool in mcp_response.tools:
                        local_registry_update[tool.name] = url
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
            logger.info(f"Successfully registered tools from '{server_id}'")
        except Exception as exc:
            logger.error(f"Failed to connect to MCP server '{server_id}' at {url}: {exc}", exc_info=True)
            continue

    DYNAMIC_TOOL_REGISTRY.update(local_registry_update)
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
        error_msg = f"No active server found for tool '{tool_name}'"
        logger.error(error_msg)
        return f"Error: {error_msg}"

    try:
        logger.info(f"Executing tool '{tool_name}' via MCP server at {url} with args: {arguments}")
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
                logger.info(f"Successfully executed tool '{tool_name}'. Result: {text_response}")
                return text_response

    except Exception as e:
        error_context = f"Error executing tool '{tool_name}' via MCP: {str(e)}"
        logger.error(error_context, exc_info=True)
        return f"Error: {error_context}"


# ------------------------- LangGraph -------------------------

nltk_stop_words = set(nltk.corpus.stopwords.words('english'))
# add additional domain-specific stop words
additional_stop_words = {
    'show', 'me', 'return', 'list', 'analyze',
    'display', 'give', 'provide', 'fetch', 
    'retrieve', 'get', 'all', 'see', 'want', 'need',
    'last', 'line', 'bar', 'chart', 'plot', 'graph', 'table', 'data',
    'scatter', 'histogram', 'axis', 'xaxis', 'yaxis',
    'most', 'all', 'best', 'top', 'bottom', 'highest', 'lowest',
    'average', 'mean', 'median', 'sum', 'total', 'count',
}

stop_words = nltk_stop_words.union(additional_stop_words)


def _fuzzy_match(query_list: list[str], potential_matches: set[str]) -> bool:
    for query in query_list:
        result = process.extractOne(query, potential_matches, scorer=fuzz.WRatio)
        if result:
            best_match, score, _ = result
            if score >= 90:
                return True
    return False


def _match_table(table_name: str, columns: list[dict], question_words: set[str]) -> bool:
    column_names = {col["column"].lower() for col in columns}
    table_words = {table_name.lower()} | column_names
    if question_words.intersection(table_words):
        return True
    elif any(word[:-1] in table_words or word + 's' in table_words for word in question_words):
        return True
    else:
        return _fuzzy_match(list(question_words), table_words)
    

def filter_schema(schema: dict, user_question: str) -> dict:
    """
    Filters the database schema to only include tables relevant to the user question.
    
    Args:
        schema (dict): The full database schema.
        user_question (str): The user question.
    
    Returns:
        dict: The filtered schema containing only relevant tables.
    """
    # remove punctuation and convert to lowercase
    question_cleaned = user_question.lower().translate(str.maketrans('', '', string.punctuation)).strip()
    # split into words and remove stop words
    question_words = set(question_cleaned.split()) - stop_words
    # Also remove numbers
    question_words = {word for word in question_words if not word.isdigit()}
    # filter tables based on whether any of the question words appear in the table name or column names
    matching_table_names = [
        table for table in schema
        if _match_table(table, schema[table], question_words)
    ]

    logger.info(f"Table matches: {matching_table_names}")

    if not matching_table_names:
        return schema
    else:
        # include tables if their name or any column name matches id columns of matching tables
        id_roots = {
            col["column"].lower().replace("_id", "")
            for table in matching_table_names
            for col in schema[table]
            if "_id" in col["column"].lower()
        }
        # separate id roots by underscores (e.g. "dropoff_location" -> "dropoff", "location")
        id_roots = {
            root_split
            for root in id_roots
            for root_split in root.split("_")
        }
        remaining_tables = set(schema.keys()) - set(matching_table_names)
        # simply match id_roots to table names without fuzzy matching
        matching_id_table_names = [
            table for table in remaining_tables
            if any(root in table.lower() for root in id_roots)
            or any(
                root in col["column"].lower()
                for col in schema[table]
                for root in id_roots
            )
        ]
        logger.info(f"ID table matches: {matching_id_table_names}")
        filtered_schema = {table: schema[table] for table in matching_table_names + matching_id_table_names}
        return filtered_schema
    
async def llm_node(state: AgentState) -> Dict[str, List[AIMessage]]:
    """
    LangGraph node that passes the current conversation state to the LLM.

    Fetches available MCP tools and provides them to the LLM.

    Args:
        state (AgentState): The current state of the agent workflow.

    Returns:
        Dict[str, List[AIMessage]]: Dictionary containing the LLM response message to update the state.
    """
    current_iteration = state.get("iteration", 0)
    if current_iteration >= 5:
        raw_tools = None
        logger.warning("Approaching maximum number of iterations. Disabling tool calls and instructing LLM to conclude.")
        system_prompt = "WARNING: You have reached the maximum number of iterations and MUST come to a conclusion NOW. Use the available information to formulate a final answer."
    else:
        raw_tools = await fetch_tools()
        if not raw_tools:
           logger.warning("No tools available for the LLM in this turn.")
        system_prompt = state["system_prompt"]

    system_message = SystemMessage(content=system_prompt)
    user_question = HumanMessage(content=state["user_question"])
    refined_messages = []
    all_messages = state.get("messages", [])

    for i, msg in enumerate(all_messages):
        if isinstance(msg, ToolMessage) and i < len(all_messages) - 1:
                if len(msg.content) > 1000:
                    truncated_content = (
                        f"{msg.content[:500]}...\n [Truncated by System]"
                    )
                    refined_messages.append(ToolMessage(
                        content=truncated_content, 
                        tool_call_id=msg.tool_call_id,
                        name=msg.name,
                        id=msg.id
                    ))
                    continue
        refined_messages.append(msg)
    final_messages = [system_message, user_question] + refined_messages

    logger.info(f"LLM node received messages: {final_messages}")
    try:
        logger.info("Invoking LLM handler...")
        ai_message = llm_service.generate_response(
            messages=final_messages,
            tools=raw_tools if raw_tools else None
        )
        return {"messages": [ai_message]}
    except Exception as e:
        logger.error(f"Failed to generate response from LLM service: {e}", exc_info=True)
        raise RuntimeError(f"LLM service failure: {str(e)}")


async def tool_execution_node(state: AgentState):
    """
    LangGraph node that processes and executes requested tool calls from the last LLM response.

    Args:
        state (AgentState): The current state of the agent workflow.

    Returns:
        Dict[str, List[ToolMessage]]: Dictionary containing the list of tool execution results.
    """
    current_iteration = state.get("iteration", 0)
    next_iteration = current_iteration + 1
    user_question = state.get("user_question", "")

    last_message = state["messages"][-1]
    tool_responses = []
    state_updates = {}

    tool_calls = []
    if isinstance(last_message, dict):
        tool_calls = last_message.get("tool_calls", []) or []
    elif hasattr(last_message, "tool_calls"):
        tool_calls = last_message.tool_calls or []

    for tool_call in tool_calls:
        if isinstance(tool_call, dict):
            tool_name = tool_call.get("name")
            arguments = tool_call.get("args", {})
            tool_call_id = tool_call.get("id")
        else:
            tool_name = tool_call.name
            arguments = tool_call.args
            tool_call_id = tool_call.id

        if not tool_name:
            logger.error("Skipping tool execution: tool name is missing.")
            continue

        mcp_result = await execute_mcp_tool(tool_name, arguments)
        tool_message_content = mcp_result

        if tool_name == "get_schema":
            try:
                schema = json.loads(mcp_result)
                filtered_schema = filter_schema(schema, user_question)
                tool_message_content = json.dumps(filtered_schema, indent=2, ensure_ascii=False)
            except Exception as e:
                logger.error(f"Failed to filter schema: {e}", exc_info=True)
                tool_message_content = mcp_result

        elif tool_name == "create_chart":
            try:
                chart_json = json.loads(mcp_result)
                state_updates["plotly_json"] = chart_json
                tool_message_content = "Chart created successfully and displayed in the chart panel, return your final answer"
            except Exception as e:
                logger.error(f"Failed to parse chart JSON: {e}")
                tool_message_content = f"Error: Failed to parse chart JSON: {str(e)}"

        tool_responses.append(
            ToolMessage(
                content=tool_message_content,
                tool_call_id=tool_call_id,
                name=tool_name
            )
        )
    return {
        "iteration": next_iteration,
        "messages": tool_responses,
        "plotly_json": state_updates.get("plotly_json")
    }


# ------------------------- Graph creation -------------------------


def route_decision(state: AgentState):
    """
    Determines the next step in the workflow graph.

    Args:
        state (AgentState): The current state of the agent workflow.

    Returns:
        str: 'execute_tools' if the LLM requested tool executions, otherwise 'END'.
    """
    if state["iteration"] > 5:
        logger.info("Maximum iterations reached. Routing to END.")
        return END

    last_message = state["messages"][-1]
    tool_calls = None
    if isinstance(last_message, dict):
        tool_calls = last_message.get("tool_calls")
    elif hasattr(last_message, "tool_calls"):
        tool_calls = last_message.tool_calls

    if tool_calls:
        logger.info("Routing to 'execute_tools' node.")
        return "execute_tools"

    logger.info("No tool calls detected. Routing to END.")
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
    logger.info(f"Received routing request from sender: '{message.sender}'")
    
    initial_state = {
        "iteration": 0,
        "system_prompt": SYSTEM_PROMPT,
        "user_question": message.text,
        "messages": [],
        "plotly_json": None
    }

    try:
        final_state = await compiled_graph.ainvoke(initial_state)
        last_message = final_state["messages"][-1]
        response_text = getattr(last_message, "content", "")
        chart_data = final_state.get("plotly_json")

        logger.info("Graph execution finished successfully.")
        return {"sender": "orchestrator", "text": response_text, "target": "user", "chart": chart_data}

    except Exception as e:
        logger.exception("An unexpected error occurred during graph execution loop")
        raise HTTPException(status_code=500, detail="Internal agent orchestration error.")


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
    logger.info("Received request on test endpoint.")
    try:
        available_tools = await fetch_tools()
        tools_json_string = json.dumps(available_tools, indent=2, ensure_ascii=False)
        
        return {
            "sender": "orchestrator-test", 
            "text": tools_json_string, 
            "target": "user"
        }

    except Exception as e:
        logger.exception("Failed to fetch tools inside the test endpoint")
        raise HTTPException(status_code=500, detail="Failed to retrieve available tools.")


@app.get("/route_database")
async def route_fetch_database() -> Dict[str, List[Dict[str, Any]]]:
    """
    Endpoint that gets the database schema from the sql mcp server.
    Calls fetch_tools() to update DYNAMIC_TOOL_REGISTRY.

    Returns:
        Dict[str, List[Dict[str, Any]]]: A dictionary containing the table names as keys,
                              and a list of column dictionaries as values,
                              which contain the column name, type, and nullability.
    """
    logger.info("Received request to fetch database schema.")
    _ = await fetch_tools()
    try:
        result = await execute_mcp_tool("get_schema", {})
        database = json.loads(result)
        logger.info("Database schema successfully fetched.")
        return database
    except Exception as e:
        logger.exception("Failed to fetch database schema")
        raise HTTPException(status_code=500, detail="Failed to fetch database schema from sql mcp server.")


# ------------------------- Main -------------------------

if __name__ == "__main__":
    logger.info("Starting uvicorn server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)