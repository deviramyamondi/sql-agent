import re
import sqlite3
import time
from typing import Any

from safety import is_safe_select_query

def analyze_query_tips(sql: str) -> list[str]:
    """Provide lightweight static optimization tips for a SQL query."""
    tips = []
    upper = sql.upper()
    if re.search(r"SELECT\s+\*", upper):
        tips.append("Avoid SELECT * — specify only the columns you need.")
    if "LIMIT" not in upper and "COUNT(" not in upper and "SUM(" not in upper:
        tips.append("Consider adding a LIMIT clause for large result sets.")
    if "JOIN" in upper and "ON" not in upper:
        tips.append("Ensure JOIN clauses specify an explicit ON condition to avoid Cartesian products.")
    return tips

def execute_with_metrics(db_path: str, sql: str) -> dict[str, Any]:
    """Validate, explain, time, and execute a read-only SQLite query."""
    safe, reason = is_safe_select_query(sql)
    if not safe:
        raise ValueError(f"Blocked unsafe SQL: {reason}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        plan_rows = cursor.execute(f"EXPLAIN QUERY PLAN {sql}").fetchall()
        query_plan = [row[-1] for row in plan_rows]

        start = time.perf_counter()
        cursor.execute(sql)
        rows = cursor.fetchall()
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        columns = [desc[0] for desc in cursor.description] if cursor.description else []

        return {
            "columns": columns,
            "rows": rows,
            "execution_time_ms": round(elapsed_ms, 3),
            "query_plan": query_plan,
            "tips": analyze_query_tips(sql),
        }
    finally:
        conn.close()
