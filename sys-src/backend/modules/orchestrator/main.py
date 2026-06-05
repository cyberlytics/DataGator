import os
from typing import Any, Dict, List

import httpx
from fastapi import FastAPI, HTTPException
from mcp import ClientSession
from mcp.client.sse import sse_client
from pydantic import BaseModel

app = FastAPI()


class IncomingMessage(BaseModel):
    sender: str
    text: str
    target: str


DATA_PROC_BASE = os.getenv("DATA_PROC_URL", "http://localhost:8001").rstrip("/")
SQL_MCP_BASE = os.getenv("SQL_MCP_URL", "http://localhost:8002").rstrip("/")

MCP_SERVER = {
    "python-mcp": f"{DATA_PROC_BASE}/sse",
    "sql-mcp": f"{SQL_MCP_BASE}/sse",
}

TARGET_URLS = {
    "python-mcp": f"{DATA_PROC_BASE}/messages/",
    "sql-mcp": f"{SQL_MCP_BASE}/messages/",
}


async def fetch_tools() -> List[Dict[str, Any]]:
    tools = []
    for server_id, url in MCP_SERVER.items():
        try:
            async with sse_client(url) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    mcp_response = await session.list_tools()
                    for tool in mcp_response.tools:
                        tools.append(
                            {
                                "name": tool.name,
                                "description": tool.description,
                                "parameters": tool.inputSchema,
                            }
                        )
        except Exception as exc:
            print(f"Failed to connect to MCP server '{server_id}' at {url}: {exc}")
            continue
    return tools


@app.post("/route")
async def route_message(message: IncomingMessage):
    tools = await fetch_tools()
    print("ERFOLGREICH GELADENE TOOLS:", tools)

    target_url = TARGET_URLS.get(message.target)

    if not target_url:
        raise HTTPException(
            status_code=404, detail=f"Destination '{message.target}' not found!"
        )

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(target_url, json=message.model_dump())
            return response.json()
        except httpx.ConnectError:
            raise HTTPException(
                status_code=502, detail=f"Destination '{message.target}' not reachable!"
            )
