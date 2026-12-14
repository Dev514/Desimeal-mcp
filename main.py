from fastmcp import FastMCP
import psycopg

DATABASE_URL = "postgresql://Desimeal_agent:Desi@meal26@db.srabbxigajtmimmnuxfk.supabase.co:5432/postgres"

mcp = FastMCP("Desimeal analytics service")

conn = None

def init_db():
    global conn
    if not conn:
        conn = psycopg.connect(DATABASE_URL)

    with conn.cursor() as cur:
        cur.execute("SELECT * FROM customers LIMIT 10")
        print(cur.fetchall())

@mcp.tool
def query_db(query=None):
    """Query the database as per the user analytics demand"""
    pass

@mcp.resource("info://schema")
def schema_info() -> str:
    """Get information about the database schema"""


if __name__ == "__main__":
    init_db()
    # mcp.run()