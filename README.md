# AI Data Analyst with RAG

Ask questions about a CSV in plain English. The app retrieves the relevant column
descriptions (RAG), Gemini writes SQL, SQLite runs it, and Gemini explains the result.

## Run
    python -m venv venv
    venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env         (Mac/Linux: cp), then add your Gemini key
    streamlit run app.py

## Read the code in this order
1. database.py  2. rag.py  3. analyst.py  4. app.py

## Limits
Each question is independent (no chat memory). Check the SQL for important numbers.
