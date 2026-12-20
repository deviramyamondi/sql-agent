import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from agent import ask_agent
from init_db import setup_database
from optimizer import execute_with_metrics

load_dotenv()

st.set_page_config(page_title="SQL Agent", page_icon="🗄️", layout="wide")
st.title("SQL Agent — Natural Language to Optimized SQL")

if not os.path.exists("store.db"):
    setup_database("store.db")

tab_chat, tab_inspector = st.tabs(["Ask the Agent", "SQL Safety & Optimizer"])

with tab_chat:
    st.write("Ask a question about the sample e-commerce database in plain English.")
    question = st.text_input(
        "Your question",
        placeholder="e.g., What is our best-selling product by total revenue?",
    )
    if st.button("Run Agent", type="primary") and question.strip():
        with st.spinner("Generating and running SQL..."):
            try:
                answer = ask_agent(question)
                st.subheader("Answer")
                st.write(answer)
            except Exception as e:
                st.error(f"Error: {e}")

with tab_inspector:
    st.write("Test a read-only SQL query to view its execution time, query plan, and optimization tips.")
    default_sql = (
        "SELECT p.name, SUM(o.total_amount) AS revenue\n"
        "FROM orders o\n"
        "JOIN products p ON o.product_id = p.product_id\n"
        "GROUP BY p.name\n"
        "ORDER BY revenue DESC\n"
        "LIMIT 5;"
    )
    sql_input = st.text_area("SQL Query", value=default_sql, height=150)
    if st.button("Analyze & Execute"):
        try:
            result = execute_with_metrics("store.db", sql_input)
            st.success(f"Executed in {result['execution_time_ms']} ms")
            if result["rows"]:
                df = pd.DataFrame(result["rows"], columns=result["columns"])
                st.dataframe(df, use_container_width=True)
            else:
                st.info("Query returned no rows.")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**EXPLAIN QUERY PLAN**")
                for step in result["query_plan"]:
                    st.code(step)
            with col2:
                st.markdown("**Optimization Tips**")
                if result["tips"]:
                    for tip in result["tips"]:
                        st.warning(tip)
                else:
                    st.info("No basic optimization issues detected.")
        except Exception as e:
            st.error(str(e))