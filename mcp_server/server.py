import asyncio
import os
import sqlite3
from typing import Any, Dict, List, Tuple

from mcp.server import Server
from mcp.server.stdio import stdio_server


SERVER_NAME = "sqlite-mcp"
DEFAULT_DB_FILENAME = "employees.db"


server = Server(SERVER_NAME)


def _get_db_path() -> str:
    cwd = os.getcwd()
    db_path = os.path.join(cwd, DEFAULT_DB_FILENAME)
    return db_path


def _connect() -> sqlite3.Connection:
    db_path = _get_db_path()
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"SQLite database not found at {db_path}")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


@server.tool(
    name="list_tables",
    description="List all user tables in the SQLite database in the current folder.",
)
async def list_tables() -> List[str]:
    with _connect() as conn:
        cursor = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        )
        return [row[0] for row in cursor.fetchall()]


@server.tool(
    name="table_info",
    description="Return PRAGMA table_info for a given table (columns, types, nullability, defaults).",
    schema={
        "type": "object",
        "properties": {
            "table": {
                "type": "string",
                "description": "Table name to inspect",
            }
        },
        "required": ["table"],
    },
)
async def table_info(table: str) -> List[Dict[str, Any]]:
    if not table or any(ch in table for ch in " ;'\"\n\t\r"):
        raise ValueError("Invalid table name")
    with _connect() as conn:
        cursor = conn.execute(f"PRAGMA table_info('{table}')")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


@server.tool(
    name="select_query",
    description=(
        "Run a read-only SELECT query against the SQLite database. Supports optional row limit."
    ),
    schema={
        "type": "object",
        "properties": {
            "sql": {
                "type": "string",
                "description": "A SELECT-only SQL statement",
            },
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 10000,
                "description": "Maximum rows to return (default 100)",
            },
        },
        "required": ["sql"],
    },
)
async def select_query(sql: str, limit: int = 100) -> List[Dict[str, Any]]:
    if not sql:
        raise ValueError("SQL is required")
    normalized = sql.strip().lower()
    if not normalized.startswith("select"):
        raise ValueError("Only SELECT statements are allowed")
    # Simple safeguard against multiple statements
    if ";" in normalized.strip().rstrip(";"):
        raise ValueError("Multiple statements are not allowed")

    with _connect() as conn:
        cursor = conn.execute(sql)
        rows: List[sqlite3.Row] = cursor.fetchmany(limit)
        return [dict(row) for row in rows]


async def main() -> None:
    async with stdio_server() as (read, write):
        await server.run(read, write)


if __name__ == "__main__":
    asyncio.run(main())


