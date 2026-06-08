import json
import os

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
from loguru import logger
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("SqlMcpServer")
mcp.mount_http()

load_dotenv("../../.env")

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_MAX_ROWS = os.getenv("DB_MAX_ROWS")


def get_connection():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
        )
        return conn
    except Exception as e:
        raise ConnectionError(f"Database connection failed: {e}")


@mcp.tool()
def exec_query(sql: str) -> str:
    """
    Executes the given query in the database.

    Args:
        sql: the query in sql which should be executed in the database with correct table and row names

    Returns:
        str: json_dict which includes the query result row by row
    """
    temp_conn = get_connection()
    curs = temp_conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        curs.execute(sql)
        result = curs.fetchmany(DB_MAX_ROWS)
        curs.close()
        temp_conn.close()
        return json.dumps([dict(row) for row in result], default=str)
    except (Exception, psycopg2.DatabaseError) as e:
        logger.error(e)


if __name__ == "__main__":
    mcp.run(transport="sse")
