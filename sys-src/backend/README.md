## Initial Setup:

Python Package Manager = "uv", installieren (https://docs.astral.sh/uv/)

# macOS/Linux
curl -Ls https://astral.sh/uv/install.sh | bash

# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex

Linter und Formatter = "ruff", wird durch uv installiert + läuft automatisch vor jedem Commit
(https://docs.astral.sh/ruff/)

Test Framework = "pytest", durch uv installiert [docs.pytest.org](https://docs.pytest.org)

Danach im backend folder:

1. uv sync

2. uv run pre-commit install

## Standard Befehle nach Setup

# Dependencies updaten
uv sync

# Dependencies hinzufügen
uv add
uv add --dev für lokale Entwicklung

# Befehle ausführen
uv run ...

# Tests ausführen
uv run pytest

# Linter fehler checken
uv run ruff check .

# Linter fehler auto fix
uv run ruff check . --fix

# Code formatieren
uv run ruff format .

# Logger = Loguru 
https://loguru.readthedocs.io/en/stable/overview.html
In jede Datei einmal :
"from logger import logger"
Zum anpassen in logger_config.py