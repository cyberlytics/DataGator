# (1)
FROM python:3.14-slim

# (2)
COPY --from=ghcr.io/astral-sh/uv:0.6.6 /uv /uvx /bin/

# (3)
WORKDIR /app

# (4)
COPY backend/pyproject.toml backend/uv.lock ./
COPY backend/logger_config.py ./
COPY backend/modules/sql_mcp_server ./modules/sql_mcp_server

# (5)
RUN rm -rf .venv && uv sync --package sql-mcp-server

# (6)
EXPOSE 8002

# (7)
CMD ["uv", "run", "--", "python", "-m", "uvicorn", "modules.sql_mcp_server.sql_mcp_server:app", "--host", "0.0.0.0", "--port", "8002"]