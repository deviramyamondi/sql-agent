import os
from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_groq import ChatGroq

load_dotenv()


def build_agent():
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
    )


def ask_agent(question: str) -> str:
    agent_executor = build_agent()
    response = agent_executor.invoke({"input": question})
    return response["output"]


if __name__ == "__main__":
    sample_questions = [
        "What is our best-selling product by total revenue?",
        "Who bought goods in New York, and how much did they spend in total?",
    ]
    for q in sample_questions:
        print(f"\nUser Question: {q}")
        print("-" * 50)
        print("Answer:")
        print(ask_agent(q))