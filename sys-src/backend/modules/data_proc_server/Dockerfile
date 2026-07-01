# (1)
FROM python:3.14-slim

# (2)
COPY --from=ghcr.io/astral-sh/uv:0.6.6 /uv /uvx /bin/

# (3)
WORKDIR /app

# (4)
COPY backend/pyproject.toml backend/uv.lock ./
COPY backend/logger_config.py ./
COPY backend/modules/data_proc_server ./modules/data_proc_server

# (5)
RUN rm -rf .venv && uv sync --package data_proc_server

# (6)
EXPOSE 8001

# (7)
CMD ["uv", "run", "--", "python", "-m", "uvicorn", "modules.data_proc_server.data_proc_server:app", "--host", "0.0.0.0", "--port", "8001"]