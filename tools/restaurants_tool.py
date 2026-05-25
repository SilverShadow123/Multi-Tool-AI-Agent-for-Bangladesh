import re
import sqlite3
from pathlib import Path
from langchain_core.tools import tool

from .llm_singleton import llm

DB_PATH = str(Path(__file__).parent.parent / "db" / "restaurants.db")

SCHEMA = (
    "Table: restaurants\n"
    "Columns: name (TEXT), division (TEXT), district (TEXT), area (TEXT), "
    "cuisine_type (TEXT), price_range (TEXT), rating (REAL), "
    "seating_capacity (INTEGER), delivery_available (TEXT), "
    "open_hours (TEXT), contact_number (TEXT)"
)

PROMPT_TEMPLATE = """You are a SQLite expert. Convert the question to a valid SQLite SELECT query.
Schema:
{schema}

Rules:
- Return ONLY the SQL query, no explanation, no markdown, no backticks.
- Use LOWER() for case-insensitive text comparisons.
- LIMIT to 20 rows unless the question asks for counts or aggregates.
- Never use INSERT/UPDATE/DELETE.

Question: {question}
SQL:"""


def _run_query(sql: str) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(sql).fetchall()]
    finally:
        conn.close()


@tool
def RestaurantsDBTool(query: str) -> str:
    """
    Query the Bangladesh restaurants database.
    Use for questions about restaurants, cuisine types, ratings, price ranges,
    delivery options, and locations.

    Use this tool for questions like:
    - "Find restaurants in Chattogram serving biryani"
    - "Top-rated restaurants in Dhaka"
    - "Budget Chinese restaurants in Rajshahi with delivery"
    - "How many restaurants offer delivery in Sylhet?"
    """
    prompt = PROMPT_TEMPLATE.format(schema=SCHEMA, question=query)
    sql = re.sub(r"```(?:sql)?|```", "", llm.invoke(prompt).content.strip()).strip()
    try:
        rows = _run_query(sql)
        if not rows:
            return "No results found in the restaurants database."
        lines = [f"Found {len(rows)} result(s):\n"]
        for i, row in enumerate(rows[:20], 1):
            lines.append(f"{i}. " + " | ".join(f"{k}: {v}" for k, v in row.items()))
        return "\n".join(lines)
    except Exception as e:
        return f"Database query failed: {e}\nGenerated SQL: {sql}"
