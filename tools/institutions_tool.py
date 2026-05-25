import re
import sqlite3
from pathlib import Path
from langchain_core.tools import tool

from .llm_singleton import llm

DB_PATH = str(Path(__file__).parent.parent / "db" / "institutions.db")

SCHEMA = (
    "Table: institutions\n"
    "Columns: name (TEXT), type (TEXT), division (TEXT), district (TEXT), "
    "established_year (INTEGER), student_capacity (INTEGER), "
    "programs_offered (INTEGER), is_government (TEXT), contact_number (TEXT)"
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
def InstitutionsDBTool(query: str) -> str:
    """
    Query the Bangladesh institutions database (universities, colleges, government
    institutions, schools, madrasas, technical institutes).

    Use this tool for questions like:
    - "List universities in Dhaka"
    - "How many government institutions are in Rajshahi?"
    - "Which medical colleges offer more than 10 programs?"
    - "Count institutions by division"
    - "Which institutions were established before 1970?"
    """
    prompt = PROMPT_TEMPLATE.format(schema=SCHEMA, question=query)
    sql = re.sub(r"```(?:sql)?|```", "", llm.invoke(prompt).content.strip()).strip()
    try:
        rows = _run_query(sql)
        if not rows:
            return "No results found in the institutions database."
        lines = [f"Found {len(rows)} result(s):\n"]
        for i, row in enumerate(rows[:20], 1):
            lines.append(f"{i}. " + " | ".join(f"{k}: {v}" for k, v in row.items()))
        return "\n".join(lines)
    except Exception as e:
        return f"Database query failed: {e}\nGenerated SQL: {sql}"
