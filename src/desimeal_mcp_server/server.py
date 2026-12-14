from fastmcp import FastMCP
import psycopg

DATABASE_URL = "postgresql://desimeal_mcp_agent.srabbxigajtmimmnuxfk:Desi-meal26@aws-1-ap-south-1.pooler.supabase.com:5432/postgres"


from pathlib import Path

import psycopg
from fastmcp import FastMCP


mcp = FastMCP("Desimeal analytics service")

# Resolve paths relative to this file/project, not the current terminal directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = PROJECT_ROOT / "src" / "context" / "schema.md"


@mcp.tool()
def query_db(query: str) -> list[dict]:
    """Execute a read-only PostgreSQL SELECT query."""
    normalized_query = query.strip().lower()

    if not normalized_query.startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    with psycopg.connect(DATABASE_URL) as conn:
        conn.set_read_only(True)

        with conn.cursor() as cur:
            cur.execute(query)
            columns = [desc.name for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]


@mcp.resource("desimeal://database/schema")
def get_database_schema() -> str:
    """Return the database schema and relationships."""
    return SCHEMA_PATH.read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)
    # mcp.run()





