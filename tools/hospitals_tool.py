import re
import sqlite3
from pathlib import Path
from langchain_core.tools import tool

from .llm_singleton import llm

DB_PATH = str(Path(__file__).parent.parent / "db" / "hospitals.db")

SCHEMA = (
    "Table: hospitals\n"
    "Columns: name (TEXT), division (TEXT), district (TEXT), type (TEXT), "
    "specialization (TEXT), bed_capacity (INTEGER), doctors_count (INTEGER), "
    "nurses_count (INTEGER), icu_beds (INTEGER), emergency_service (TEXT), "
    "established_year (INTEGER), contact_number (TEXT)"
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
def HospitalsDBTool(query: str) -> str:
    """
    Query the Bangladesh hospitals database.
    Use for questions about hospitals, bed capacity, doctors, ICU beds,
    emergency services, and medical facilities.

    Use this tool for questions like:
    - "List top 10 hospitals in Dhaka with bed capacity"
    - "How many hospitals are in Chattogram?"
    - "Which hospitals have ICU beds and emergency service?"
    - "Find government hospitals in Rajshahi"
    """
    prompt = PROMPT_TEMPLATE.format(schema=SCHEMA, question=query)
    sql = re.sub(r"```(?:sql)?|```", "", llm.invoke(prompt).content.strip()).strip()
    try:
        rows = _run_query(sql)
        if not rows:
            return "No results found in the hospitals database."
        lines = [f"Found {len(rows)} result(s):\n"]
        for i, row in enumerate(rows[:20], 1):
            lines.append(f"{i}. " + " | ".join(f"{k}: {v}" for k, v in row.items()))
        return "\n".join(lines)
    except Exception as e:
        return f"Database query failed: {e}\nGenerated SQL: {sql}"
