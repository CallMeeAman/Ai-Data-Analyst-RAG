# AI Data Analyst with RAG

Ask questions about a CSV file in plain English. The app finds the relevant columns (RAG),
Gemini writes a SQL query, SQLite runs it, and Gemini explains the result. You also get the
result table, a chart (when it fits) and the SQL that was used.

## How it works

1. **Load:** the CSV is loaded into an in-memory SQLite table (text columns that hold numbers are converted).
2. **Retrieve (RAG):** each column is described in one line and stored in ChromaDB using
   HuggingFace `all-MiniLM-L6-v2` embeddings. For each question, the 8 most relevant columns are retrieved.
3. **Generate SQL:** Gemini (`gemini-3.5-flash-lite`) writes one SQLite `SELECT` query using only those columns.
   If the data cannot answer the question, it replies that it cannot.
4. **Run safely:** only `SELECT` queries are allowed, and the database is set to read-only.
5. **Explain:** Gemini turns the query result into a short plain-English answer.

## Tech stack

Python, Streamlit, LangChain, ChromaDB, HuggingFace Sentence Transformers, Google Gemini, SQLite, pandas

## Evaluation

Tested on the IBM Telco Customer Churn dataset (7,043 rows). Each test question has a known-correct
SQL query. The app's result is compared with the correct result (not the SQL text).

| Test set | Questions | Result |
|---|---|---|
| Dev (counts, averages, group by, percentages) | 30 | 30/30 (100%) |
| Holdout (kept aside, run once at the end) | 10 | 10/10 (100%) |
| Hard (vague wording, multi-step, missing values) | 20 | 19/20 (95%) |
| Unanswerable (columns that do not exist) | 6 | 6/6 correctly refused |

Run the tests yourself:

    python evaluate.py            # dev set
    python evaluate.py holdout    # holdout set
    python evaluate.py hard       # hard set + unanswerable questions

## Run it

    python -m venv venv
    venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env         (Mac/Linux: cp), then add your Gemini API key
    streamlit run app.py

Put your CSV in `data/customers.csv`, or upload one in the app.
Python 3.12, 64-bit, is recommended.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface |
| `analyst.py` | Question to SQL to answer, using Gemini |
| `rag.py` | Column descriptions, embeddings and retrieval |
| `database.py` | Loads the CSV into SQLite and runs read-only queries |
| `evaluate.py` | Accuracy tests |
| `test_questions.py`, `hard_questions.py` | Test questions with correct SQL |

## Limitations

- Works on one table at a time.
- Each question is answered on its own (no chat memory).
- The SQL can still be wrong on unusual questions, so check the SQL shown for important numbers.
