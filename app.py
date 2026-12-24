import hashlib
import io
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from analyst import ask
from database import load_csv
from rag import build_retriever, load_embeddings

load_dotenv()
st.set_page_config(page_title="AI Data Analyst", layout="wide")


@st.cache_resource
def embeddings():
    return load_embeddings()


@st.cache_resource(show_spinner="Reading your data...")
def prepare(data):
    df, conn = load_csv(io.BytesIO(data))
    name = "cols_" + hashlib.md5(data).hexdigest()
    return df, conn, build_retriever(df, embeddings(), name)


st.title("AI Data Analyst")
st.write("Ask a question about your data in plain English.")

upload = st.sidebar.file_uploader("Upload a CSV", type="csv")
default = Path("data/customers.csv")
if upload:
    data = upload.getvalue()
elif default.exists():
    data = default.read_bytes()
else:
    st.info("Upload a CSV in the sidebar to start.")
    st.stop()

df, conn, retriever = prepare(data)
st.sidebar.write(f"{len(df):,} rows, {len(df.columns)} columns")

with st.expander("Preview data"):
    st.dataframe(df.head(10))

question = st.chat_input("e.g. How many rows are there?")
if question:
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Working..."):
                out = ask(question, retriever, conn)
        except Exception as error:
            st.error(f"Could not answer that. Try rewording it.\n\n{error}")
            st.stop()

        st.write(out["answer"])
        result = out["result"]
        if result is not None:
            st.dataframe(result, hide_index=True)
            # Chart when the result is "category, number"
            if (result.shape[1] == 2 and 1 < len(result) <= 30
                    and result.iloc[:, 1].dtype.kind in "if"):
                st.bar_chart(result, x=result.columns[0], y=result.columns[1])
            with st.expander("SQL used"):
                st.code(out["sql"], language="sql")
