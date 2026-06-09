# (1)
FROM python:3.14-slim

# (2)
COPY --from=ghcr.io/astral-sh/uv:0.6.6 /uv /uvx /bin/

# (3)
ADD backend /app
WORKDIR /app

# (4)
RUN rm -rf .venv && uv sync --package sql_server

# (5)
WORKDIR /app/modules/sql_server

# (6)
EXPOSE 8002

# (7)
CMD ["uv", "run", "--", "python", "-m", "uvicorn", "sql_server:app", "--host", "0.0.0.0", "--port", "8002"]