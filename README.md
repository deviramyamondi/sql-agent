# SQL Agent (Natural Language to Optimized SQL)

An AI-powered **SQL Agent** built with **Python**, **LangChain**, and **SQLite** that converts natural-language questions into safe, optimized SQL queries, runs them against a database, and presents the results with execution plans and timing metrics.

## Features
- **Natural Language to SQL:** Ask questions in plain English and get accurate SQL queries and conversational answers.
- **Read-Only Safety Guardrails:** Blocks destructive SQL statements (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `TRUNCATE`, etc.).
- **Query Plan & Optimization Check:** Uses `EXPLAIN QUERY PLAN` to flag inefficient patterns (such as `SELECT *`, missing `LIMIT`, or full table scans) and measure execution time in milliseconds.
- **Streamlit Web UI:** Interactive chat interface displaying the generated SQL, execution time, query plan, and result tables.

## Project Structure
```text
sql-agent/
├── init_db.py        # Creates and seeds the sample SQLite database (store.db)
├── safety.py         # Read-only SQL validation middleware
├── optimizer.py      # Query plan analyzer & timing utility
├── agent.py          # Core LangChain SQL Agent (CLI + reusable function)
├── app.py            # Streamlit web interface
├── requirements.txt  # Python dependencies
├── .env.example      # Example environment variables
└── .gitignore        # Git ignore rules
```

## Quick Start

1. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure your API key**
   Copy `.env.example` to `.env` and add your OpenAI API key:
   ```bash
   cp .env.example .env
   ```

3. **Initialize the sample database**
   ```bash
   python init_db.py
   ```

4. **Run the CLI agent**
   ```bash
   python agent.py
   ```

5. **Run the Streamlit web UI**
   ```bash
   streamlit run app.py
   ```

## Example Questions
- *"What is our best-selling product by total revenue?"*
- *"Who bought goods in New York, and how much did they spend in total?"*
- *"List the top 3 customers by number of orders."*
- *"Show monthly revenue trends for 2025."*
