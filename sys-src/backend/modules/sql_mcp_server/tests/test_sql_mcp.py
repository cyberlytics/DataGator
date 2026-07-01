import json
import pytest
from unittest.mock import patch, MagicMock
from modules.sql_mcp_server.sql_mcp_server import exec_query, get_schema

EXPECTED_TABLES = {
    "users", "drivers", "riders", "locations",
    "trips", "payments", "reviews", "cancellations"
}

@pytest.fixture
def cursor():
    with patch("modules.sql_mcp_server.sql_mcp_server.get_connection") as mock:
        c = MagicMock()
        mock.return_value.cursor.return_value = c
        yield c


def test_exec_query_returns_result(cursor):
    cursor.fetchmany.return_value = [{"id": 1, "city": "Boston"}]
    from modules.sql_mcp_server.sql_mcp_server import exec_query
    result = json.loads(exec_query("SELECT 1"))
    
    assert result["query_result"][0]["city"] == "Boston"
    assert result["query_result"][0]["id"] == 1
    assert len(result["query_result"]) == 1
    assert len(result["query_result_id"]) == 8


def test_exec_query_db_error(cursor):
    cursor.execute.side_effect = Exception("relation does not exist")
    from modules.sql_mcp_server.sql_mcp_server import exec_query
    result = exec_query("SELECT 1")
    assert "relation does not exist" in result
    assert "query_result" not in result


def test_get_schema(cursor):
    cursor.fetchall.return_value = [
        {"table_name": "trips", "column_name": "id", "data_type": "integer", "is_nullable": "NO"},
        {"table_name": "trips", "column_name": "city", "data_type": "text", "is_nullable": "YES"},
    ]
    with patch("builtins.open", MagicMock(return_value=MagicMock(
        __enter__=MagicMock(return_value=MagicMock(read=MagicMock(return_value="SELECT 1"))),
        __exit__=MagicMock(return_value=False)
    ))):
        from modules.sql_mcp_server.sql_mcp_server import get_schema
        result = json.loads(get_schema())

    assert len(result["trips"]) == 2
    assert result["trips"][0]["column"] == "id"
    assert result["trips"][0]["type"] == "integer"
    assert result["trips"][1]["column"] == "city"

#Testet die wirkliche Tablle
def test_db_has_all_tables():
    schema = json.loads(get_schema())
    missing = EXPECTED_TABLES - set(schema.keys())
    assert not missing, f"Missing tables: {missing}"


def test_db_tables_have_data():
    schema = json.loads(get_schema())
    for table in schema.keys():
        result = json.loads(exec_query(f"SELECT COUNT(*) as count FROM {table};"))
        count = int(result["query_result"][0]["count"])
        assert count > 0, f"Tabel '{table}' is empty!"