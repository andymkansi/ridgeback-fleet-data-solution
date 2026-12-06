
import sqlite3
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import os

# Load environment variables
load_dotenv()

# Connect to OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

# Database location
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_DIR / "data" / "ridgeback.db"

# Page configuration
st.set_page_config(
    page_title="Ridgeback Fleet Dashboard",
    page_icon="🚛",
    layout="wide"
)

st.title("🚛 Ridgeback Logistics")
st.subheader("Fleet Performance Dashboard")

# Connect to database
connection = sqlite3.connect(DATABASE_PATH)

# Retrieve dashboard metrics
total_machines = connection.execute(
    "SELECT COUNT(*) FROM machines"
).fetchone()[0]

total_records = connection.execute(
    "SELECT COUNT(*) FROM telemetry"
).fetchone()[0]

total_branches = connection.execute(
    'SELECT COUNT(DISTINCT "BranchName") FROM machines'
).fetchone()[0]

total_rejected = connection.execute(
    "SELECT COUNT(*) FROM rejected_records"
).fetchone()[0]

connection.close()

# Display KPI cards
st.markdown("### Fleet Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Machines", total_machines)
col2.metric("Telemetry Records", f"{total_records:,}")
col3.metric("Total Branches", total_branches)
col4.metric("Rejected Records", total_rejected)


# Branch Performance
st.markdown("---")
st.subheader("Machines per Branch")

connection = sqlite3.connect(DATABASE_PATH)

branch_data = connection.execute("""
    SELECT
        "BranchName",
        COUNT(*) AS total_machines
    FROM machines
    GROUP BY "BranchName"
    ORDER BY total_machines DESC
""").fetchall()

connection.close()

# Convert results into a DataFrame
import pandas as pd

branch_df = pd.DataFrame(
    branch_data,
    columns=["Branch", "Total Machines"]
)

# Display chart
st.bar_chart(
    branch_df,
    x="Branch",
    y="Total Machines"
)


def get_fleet_data():
    connection = sqlite3.connect(DATABASE_PATH)

    total_machines = connection.execute(
        "SELECT COUNT(*) FROM machines"
    ).fetchone()[0]

    branch_data = connection.execute("""
        SELECT
            m."BranchName",
            COUNT(DISTINCT t."RefNo.") AS machines_with_telemetry,
            COUNT(t.id) AS total_records
        FROM machines m
        LEFT JOIN telemetry t
            ON m."RefNo." = t."RefNo."
        GROUP BY m."BranchName"
    """).fetchall()

    connection.close()

    return {
        "total_machines": total_machines,
        "branch_data": branch_data
    }


# AI Chat
st.markdown("---")
st.subheader("💬 Ask the Fleet Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Chat input
user_question = st.chat_input("Ask a question about the fleet...")

if user_question:
    st.session_state.messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.write(user_question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": f"""
                        You are a fleet management assistant.
                        Answer questions using this fleet data:

                        {get_fleet_data()}

                        If the data does not contain the answer,
                        say that the information is not available.
                        """
                    },
                    *st.session_state.messages
                ]
            )

            answer = response.choices[0].message.content
            st.write(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })



