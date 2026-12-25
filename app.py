import hashlib
import io
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from analyst import ask
from database import load_csv
from rag import build_retriever, load_embeddings

load_dotenv()

MAX_QUESTIONS = 30  # per browser session, protects your Gemini quota
EXAMPLES = [  # shown only for the default dataset: change these to match your data
    "How many customers have churned?",
    "What is the churn rate for each contract type?",
    "What is the average monthly charge for each internet service?",
]

st.set_page_config(page_title="AI Data Analyst", page_icon="📊", layout="wide")
st.markdown(
    "<style>.block-container {max-width: 1100px; padding-top: 2rem;}</style>",
    unsafe_allow_html=True,
)


@st.cache_resource
def embeddings():
    return load_embeddings()


@st.cache_resource(show_spinner="Reading your data...")
def prepare(data):
    df, conn = load_csv(io.BytesIO(data))
    name = "cols_" + hashlib.md5(data).hexdigest()
    return df, conn, build_retriever(df, embeddings(), name)


def show(item, index):
    """Draw one answer: text, then the result in tabs."""
    st.write(item["answer"])
    result = item["result"]
    if result is None:
        return

    # A single number is shown big
    if result.shape == (1, 1):
        value = result.iloc[0, 0]
        text = f"{value:,.2f}" if isinstance(value, float) else f"{value:,}" if isinstance(value, int) else str(value)
        st.metric(str(result.columns[0]), text)
        with st.expander("SQL used"):
            st.code(item["sql"], language="sql")
        return

    can_chart = (result.shape[1] == 2 and 1 < len(result) <= 30
                 and result.iloc[:, 1].dtype.kind in "if")
    names = ["Table"] + (["Chart"] if can_chart else []) + ["SQL"]
    tabs = st.tabs(names)
    with tabs[0]:
        st.dataframe(result, hide_index=True, width="stretch")
        st.download_button("Download CSV", result.to_csv(index=False),
                           file_name="result.csv", key=f"download_{index}")
    if can_chart:
        with tabs[1]:
            st.bar_chart(result, x=result.columns[0], y=result.columns[1])
    with tabs[-1]:
        st.code(item["sql"], language="sql")


# ---------- Sidebar ----------
with st.sidebar:
    st.header("📊 AI Data Analyst")
    upload = st.file_uploader("Upload a CSV", type="csv")
    default = Path("data/customers.csv")
    if upload:
        data = upload.getvalue()
    elif default.exists():
        data = default.read_bytes()
        st.caption("Using the sample customer dataset.")
    else:
        st.info("Upload a CSV to start.")
        st.stop()

    df, conn, retriever = prepare(data)
    left, right = st.columns(2)
    left.metric("Rows", f"{len(df):,}")
    right.metric("Columns", len(df.columns))

    if "history" not in st.session_state:
        st.session_state.history = []
    used = len(st.session_state.history)
    st.progress(min(used / MAX_QUESTIONS, 1.0), text=f"{used}/{MAX_QUESTIONS} questions used")
    if st.button("Clear chat", width="stretch"):
        st.session_state.history = []
        st.rerun()

    with st.expander("How it works"):
        st.markdown(
            "1. Finds the columns relevant to your question (RAG)\n"
            "2. Gemini writes a SQL query\n"
            "3. The query runs on your data (read-only)\n"
            "4. Gemini explains the result"
        )

# ---------- Main page ----------
st.title("Ask your data anything")
st.caption("Type a question in plain English. Check the SQL tab for important numbers.")

question = st.chat_input("Ask a question about your data...")
question = question or st.session_state.pop("example", None)

if not st.session_state.history and not question:
    with st.expander("Preview the data", expanded=False):
        st.dataframe(df.head(10), width="stretch")
    if not upload:
        st.write("**Try one of these:**")
        for text in EXAMPLES:
            st.button(text, on_click=lambda t=text: st.session_state.update(example=t))

for i, item in enumerate(st.session_state.history):
    st.chat_message("user").write(item["question"])
    with st.chat_message("assistant"):
        show(item, i)

if question:
    if len(st.session_state.history) >= MAX_QUESTIONS:
        st.warning("You have used all questions for this session. Click 'Clear chat' to reset.")
        st.stop()
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                out = ask(question, retriever, conn)
        except Exception as error:
            st.error(f"Could not answer that. Try rewording it.\n\n{error}")
            st.stop()
        item = {"question": question, **out}
        show(item, len(st.session_state.history))
    st.session_state.history.append(item)
