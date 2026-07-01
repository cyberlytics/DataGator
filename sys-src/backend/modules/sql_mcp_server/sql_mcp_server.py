import json
import os
import uuid
import redis

import psycopg2
import psycopg2.extras
import uvicorn
from dotenv import load_dotenv
from logger_config import configure_logging
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

logger = configure_logging("sql-mcp-server")

mcp = FastMCP(
    "SqlMcpServer",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["sql-mcp-server:*", "localhost:*", "127.0.0.1:*"],
    ),
)
app = mcp.sse_app()

load_dotenv("sys-src/.env")

DB_HOST = os.getenv("DB_HOST")
DB_PORT = 5432
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_MAX_ROWS = 100

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    password=REDIS_PASSWORD,
    decode_responses=True
)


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


# @mcp.tool()
# def get_test_data(query: str) -> str:
#     """
#     Loads raw data from the SQL database using a query string.

#     Args:
#         query (str): The SQL query to execute against the database.

#     Returns:
#         str: A JSON string containing the resulting database rows.
#     """
#     dummy_data = [
#         {"year": "2023", "revenue": 15000},
#         {"year": "2024", "revenue": 22000},
#         {"year": "2025", "revenue": 31000},
#     ]

#     return json.dumps(dummy_data)


@mcp.tool()
def exec_query(sql: str) -> str:
    """
    Executes the given query in the database.

    Args:
        sql: the query in sql which should be executed in the database with correct table and row names

    Returns:
        str: json_dict which includes the query result row by row
    """
    logger.info(f"exec_query called with sql: {repr(sql)}")
    logger.info(f"sql type: {type(sql)}")
    temp_conn = get_connection()
    curs = temp_conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        curs.execute(sql)
        result = curs.fetchmany(DB_MAX_ROWS)
        curs.close()
        temp_conn.close()
        row_count = len(result)
        # store full result in cache
        query_result_id = uuid.uuid4().hex[:8]
        try:
            redis_client.set(
                name=f"query_result:{query_result_id}",
                value=json.dumps([dict(row) for row in result], default=str),
                ex=300
            )
        except Exception as e:
            logger.error(f"Error occurred while storing query result in Redis: {e}")

        if row_count < 11:
            logger.info(f"Query returned {row_count} rows")
            response = {
                "query_result_id": query_result_id,
                "query_result": [dict(row) for row in result],
            }
            return json.dumps(response, default=str)
        else:
            logger.info(f"Query result too long, only a summary is returned.")
            numeric_summary = {}
            object_summary = {}
            columns = list(result[0].keys())
            columns_typed = {col: type(result[0][col]).__name__ for col in columns}
            for col in columns:
                numeric_values = [row[col] for row in result if isinstance(row[col], (int, float))]
                object_values = [row[col] for row in result if isinstance(row[col], str)]
                if numeric_values:
                    numeric_summary[col] = {
                        "total": sum(numeric_values),
                        "min": round(min(numeric_values), 2),
                        "max": round(max(numeric_values), 2),
                        "avg": round(sum(numeric_values) / len(numeric_values), 2),
                    }
                elif object_values:
                    object_summary[col] = {
                        "unique_values": len(set(object_values))
                    }
                    if len(set(object_values)) < 10:
                        object_summary[col]["unique_values"] = set(object_values)
            response = {
                "info": f"Query result too long. Only a summary is returned",
                "query_result_id": query_result_id,
                "data_summary": {
                    "columns": columns_typed,
                    "row_count": row_count,
                    "numeric_summary": numeric_summary,
                    "object_summary": object_summary,
                    "sample_rows": [result[:3]],
                }
            }
            return json.dumps(response, default=str)
    except (Exception, psycopg2.DatabaseError) as e:
        logger.error(e)
        return str(e)


@mcp.tool()
def get_schema() -> str:
    """
    Executes a pre defined query in the database to get the schema

    Returns:
        str: json_dict which includes the tables and ther col names
    """
    with open(
        "/app/modules/sql_mcp_server/get_schema.sql",
        "r",
    ) as f:
        query = f.read()

    temp_conn = get_connection()
    curs = temp_conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        curs.execute(query)
        rows = curs.fetchall()
        schema = {}
        for row in rows:
            table = row["table_name"]
            if table not in schema:
                schema[table] = []
            schema[table].append(
                {
                    "column": row["column_name"],
                    "type": row["data_type"],
                    "nullable": row["is_nullable"],
                }
            )
        return json.dumps(schema, indent=2)
    except Exception as e:
        logger.error(e)
        return json.dumps({"error": str(e)})
    finally:
        curs.close()
        temp_conn.close()


if __name__ == "__main__":
    uvicorn.run(mcp.sse_app(), host="0.0.0.0", port=8002)
    # mcp.run(transport="sse")
