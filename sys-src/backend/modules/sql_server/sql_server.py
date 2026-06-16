import json

import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

mcp = FastMCP(
    "SQLDatabaseServer",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["sql-server:*", "localhost:*", "127.0.0.1:*"]
    )
)
app = mcp.sse_app()


@mcp.tool()
def run_query(query: str) -> str:
    """
    Loads raw data from the SQL database using a query string.

    Args:
        query (str): The SQL query to execute against the database.

    Returns:
        str: A JSON string containing the resulting database rows.
    """
    dummy_data = [
        {"year": "2023", "revenue": 15000},
        {"year": "2024", "revenue": 22000},
        {"year": "2025", "revenue": 31000},
    ]

    return json.dumps(dummy_data)


if __name__ == "__main__":
    uvicorn.run(mcp.sse_app(), host="0.0.0.0", port=8002)
