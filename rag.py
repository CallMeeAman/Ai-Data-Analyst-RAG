#RAG part: find the columns that matter for a question.
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings


def load_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def column_documents(df):
    """One short description per column."""
    docs = []
    for col in df.columns:
        values = df[col].dropna().unique()
        if df[col].dtype.kind in "if":
            info = f"number from {df[col].min()} to {df[col].max()}"
        elif len(values) <= 10:
            info = "text, possible values: " + ", ".join(map(str, values))
        else:
            info = "text, examples: " + ", ".join(map(str, values[:3]))
        docs.append(Document(page_content=f'Column "{col}": {info}'))
    return docs


def build_retriever(df, embeddings, name):
    store = Chroma.from_documents(column_documents(df), embeddings, collection_name=name)
    return store.as_retriever(search_kwargs={"k": 8})
