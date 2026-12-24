#LLM part: question -> SQL -> result -> plain English
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from database import run_sql

SQL_PROMPT = ChatPromptTemplate.from_template(
    """Write one SQLite SELECT query that answers the question.
The only table is "customers". Use only the columns listed below.
If they cannot answer the question, reply with exactly: NO_ANSWER
Return only the SQL.

Columns:
{columns}

Question: {question}"""
)

ANSWER_PROMPT = ChatPromptTemplate.from_template(
    """Answer the question in one or two simple sentences, using only this result.

Question: {question}
SQL: {sql}
Result (first 20 of {rows} rows):
{result}"""
)


def ask(question, retriever, conn):
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    columns = "\n".join(d.page_content for d in retriever.invoke(question))

    reply = (SQL_PROMPT | llm | StrOutputParser()).invoke(
        {"columns": columns, "question": question}
    )
    sql = re.sub(r"^```(sql|sqlite)?|```$", "", reply.strip()).strip()
    if "NO_ANSWER" in sql:
        return {"answer": "The data does not have what this question needs.",
                "sql": None, "result": None}

    result = run_sql(conn, sql)
    answer = (ANSWER_PROMPT | llm | StrOutputParser()).invoke(
        {"question": question, "sql": sql, "rows": len(result),
         "result": result.head(20).to_string(index=False)}
    )
    return {"answer": answer, "sql": sql, "result": result}
