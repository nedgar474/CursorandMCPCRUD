# CodeSpaceDemo
Repo to show automatic CI/CD level features

## Minimal MCP server for SQLite

This repo now includes a tiny MCP server that exposes read-only tools for the SQLite database `employees.db` in the project root.

### Install

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: . .venv/Scripts/Activate.ps1
pip install -r requirements.txt
```

### Run the MCP server

The server communicates over stdio and auto-loads `employees.db` from the current working directory.

```bash
python -m mcp_server.server | cat
```

### Tools

- `list_tables`: List all user tables.
- `table_info(table: str)`: Get columns/types for a table.
- `select_query(sql: str, limit: int = 100)`: Run SELECT-only queries with optional row limit.

All tools are read-only and will reject non-SELECT statements.

## Minimal Employees CRUD app (API + UI)

### Install & run

```bash
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
uvicorn crud_api:app --reload --port 8000
```

- Open API docs: http://127.0.0.1:8000/docs
- Open minimal UI: http://127.0.0.1:8000/

The API reads/writes the existing `employees.db` located in the project root.
