import streamlit as st
import pandas as pd
import openai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")

# Azure OpenAI configuration
client = openai.AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("API_VERSION_LONG"),
    azure_endpoint=os.getenv("ENDPOINT_URL"),
)

deployment_name = os.getenv("DEPLOYMENT_NAME_LONG")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "csv_context" not in st.session_state:
    st.session_state.csv_context = ""

# App UI
st.title("🧠 CSV-Aware Chatbot (Azure OpenAI)")

uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    csv_text = df.to_csv(index=False)
    st.session_state.csv_context = f"You are a data analyst. Use the following CSV data to answer questions:\n\n{csv_text}"
    st.session_state.messages = []  # reset messages
    st.success("CSV uploaded and system context updated.")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
if prompt := st.chat_input("Ask a question about the CSV..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Build messages with updated system context
    messages = [{"role": "system", "content": st.session_state.csv_context}]
    messages += st.session_state.messages

    try:
        response = client.chat.completions.create(
            model=deployment_name,
            messages=messages,
            temperature=0.3,
            max_tokens=1000,
        )
        reply = response.choices[0].message.content
    except Exception as e:
        reply = f"❌ Error: {e}"

    st.chat_message("assistant").markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
