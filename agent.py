import os
import sqlite3
from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_groq import ChatGroq

load_dotenv()


def _db_path_from_uri(db_uri: str) -> str:
    return db_uri.replace("sqlite:///", "", 1)


def _get_schema_text(db_uri: str) -> str:
    conn = sqlite3.connect(_db_path_from_uri(db_uri))
    try:
        rows = conn.execute(
            "SELECT name, sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL;"
        ).fetchall()
        return "\n\n".join(sql for _, sql in rows)
    finally:
        conn.close()


def build_agent(db_uri: str | None = None):
    if not db_uri:
        db_uri = os.getenv("DATABASE_URI", "sqlite:///store.db")

    model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    api_key = os.getenv("GROQ_API_KEY")

    db = SQLDatabase.from_uri(db_uri)
    llm = ChatGroq(
        model=model_name,
        api_key=api_key,
        temperature=0,
    )

    return create_sql_agent(
        llm=llm,
        db=db,
        agent_type="tool-calling",
        verbose=True,
        agent_executor_kwargs={"return_intermediate_steps": True},
    )


def _generate_sql_fallback(question: str, db_uri: str) -> str:
    model_name = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    api_key = os.getenv("GROQ_API_KEY")
    schema = _get_schema_text(db_uri)
    llm = ChatGroq(model=model_name, api_key=api_key, temperature=0)
    prompt = (
        "Write a single read-only SQLite SELECT query for this question.\n"
        "Return ONLY the SQL query with no markdown fences or explanation.\n\n"
        f"Schema:\n{schema}\n\n"
        f"Question: {question}"
    )
    msg = llm.invoke(prompt)
    content = msg.content if isinstance(msg.content, str) else str(msg.content)
    return content.strip().strip("`")


def ask_agent_with_sql(question: str, db_uri: str | None = None) -> dict:
    resolved_uri = db_uri or os.getenv("DATABASE_URI", "sqlite:///store.db")
    agent_executor = build_agent(db_uri=resolved_uri)
    response = agent_executor.invoke({"input": question})

    sql_queries = []
    for step in response.get("intermediate_steps", []):
        action = step[0]
        tool_name = getattr(action, "tool", "")
        tool_input = getattr(action, "tool_input", "")
        if "sql" in tool_name.lower():
            query = tool_input.get("query", "") if isinstance(tool_input, dict) else str(tool_input)
            query = query.strip()
            if query and query not in sql_queries:
                sql_queries.append(query)

    if not sql_queries:
        sql_queries.append(_generate_sql_fallback(question, resolved_uri))

    return {
        "output": response.get("output", ""),
        "sql_queries": sql_queries,
    }


def ask_agent(question: str, db_uri: str | None = None) -> str:
    return ask_agent_with_sql(question, db_uri=db_uri)["output"]