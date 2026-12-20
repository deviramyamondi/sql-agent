import os
import re
import sqlite3
import tempfile
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from agent import ask_agent_with_sql
from viz import render_auto_visuals

load_dotenv()

st.set_page_config(page_title="SQL Agent", layout="wide")
st.title("SQL Agent — Natural Language to Optimized SQL")

DEFAULT_SQL = (
    "SELECT name, sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL;"
)

st.session_state.setdefault("last_answer", "")
st.session_state.setdefault("last_sql_queries", [])
st.session_state.setdefault("sql_query_box", DEFAULT_SQL)
st.session_state.setdefault("sql_editor_version", 0)
st.session_state.setdefault("last_result_df", None)

# ---------- Sidebar: Data Source ----------
st.sidebar.header("1. Choose Data Source")
uploaded_file = st.sidebar.file_uploader(
    "Upload your own CSV, Excel, or SQLite (.db) file",
    type=["csv", "xlsx", "db", "sqlite"],
    help="Upload sales, students, or any dataset. Leave empty to use the sample e-commerce database.",
)

DEFAULT_DB_URI = os.getenv("DATABASE_URI", "sqlite:///store.db")
active_db_uri = DEFAULT_DB_URI
active_label = "Sample E-commerce Database (store.db)"

if uploaded_file is not None:
    file_ext = os.path.splitext(uploaded_file.name)[1].lower()
    temp_dir = tempfile.gettempdir()

    if file_ext in [".db", ".sqlite"]:
        temp_db_path = os.path.join(temp_dir, "uploaded_user.db")
        with open(temp_db_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        active_db_uri = f"sqlite:///{temp_db_path}"
        active_label = f"Uploaded Database: {uploaded_file.name}"
        st.sidebar.success(f"Connected to {uploaded_file.name}")

    elif file_ext in [".csv", ".xlsx"]:
        try:
            df = pd.read_csv(uploaded_file) if file_ext == ".csv" else pd.read_excel(uploaded_file)
            table_name = re.sub(r"[^a-zA-Z0-9_]", "_", os.path.splitext(uploaded_file.name)[0]).lower()
            if not table_name or table_name[0].isdigit():
                table_name = f"table_{table_name}"
            df.columns = [re.sub(r"[^a-zA-Z0-9_]", "_", str(c).strip()).lower() for c in df.columns]

            temp_db_path = os.path.join(temp_dir, "uploaded_user.db")
            conn = sqlite3.connect(temp_db_path)
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            conn.close()

            active_db_uri = f"sqlite:///{temp_db_path}"
            active_label = f"Uploaded File: {uploaded_file.name} (table: {table_name})"
            st.sidebar.success(f"Loaded table `{table_name}` ({len(df)} rows)")
            with st.sidebar.expander("Preview uploaded data"):
                st.dataframe(df.head(5), use_container_width=True)
        except Exception as e:
            st.sidebar.error(f"Could not read file: {e}")

st.caption(f"Active Database: **{active_label}**")

tab1, tab2 = st.tabs(["Ask the Agent", "SQL Safety & Optimizer"])

with tab1:
    question = st.text_input(
        "Your question",
        placeholder="e.g., What is our best-selling product by total revenue?",
    )

    if st.button("Run Agent", type="primary"):
        if not question.strip():
            st.warning("Please enter a question first.")
        else:
            with st.spinner("Thinking and querying the database..."):
                try:
                    result = ask_agent_with_sql(question, db_uri=active_db_uri)
                    queries = result.get("sql_queries") or []
                    st.session_state.last_answer = result.get("output", "")
                    st.session_state.last_sql_queries = queries
                    if queries:
                        st.session_state.sql_query_box = queries[-1]
                        st.session_state.sql_editor_version += 1
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.session_state.last_answer:
        st.success("Answer:")
        st.write(st.session_state.last_answer)

    if st.session_state.last_sql_queries:
        st.subheader("Generated SQL Query")
        for q in st.session_state.last_sql_queries:
            st.code(q, language="sql")

with tab2:
    sql_query = st.text_area(
        "SQL Query",
        value=st.session_state.sql_query_box,
        height=160,
        key=f"sql_query_editor_{st.session_state.sql_editor_version}",
    )

    if st.button("Analyze & Execute"):
        forbidden = ["drop", "delete", "update", "insert", "alter", "truncate"]
        q_lower = sql_query.lower()
        if any(f"{word} " in q_lower or f"{word}\n" in q_lower for word in forbidden):
            st.error("Blocked: Only read-only SELECT queries are allowed.")
        else:
            try:
                db_path = active_db_uri.replace("sqlite:///", "", 1)
                conn = sqlite3.connect(db_path)
                result_df = pd.read_sql_query(sql_query, conn)
                conn.close()
                st.session_state.last_result_df = result_df
            except Exception as e:
                st.error(f"SQL Error: {e}")

    if st.session_state.last_result_df is not None:
        result_df = st.session_state.last_result_df
        st.dataframe(result_df, use_container_width=True)
        render_auto_visuals(result_df, key_prefix="inspector")