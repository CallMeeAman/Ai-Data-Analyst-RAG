#Load a CSV into SQLite and run read-only queries.
import sqlite3

import pandas as pd


def load_csv(source):
    df = pd.read_csv(source)
    df.columns = [c.strip().replace(" ", "_") for c in df.columns]

    # Turn text columns that really hold numbers (with a few blanks) into numbers
    for col in df.select_dtypes(exclude=["number", "bool"]).columns:
        text = df[col].astype("string").str.strip().replace("", pd.NA)
        numbers = pd.to_numeric(text, errors="coerce")
        if text.notna().any() and numbers.notna().sum() == text.notna().sum():
            df[col] = numbers

    conn = sqlite3.connect(":memory:", check_same_thread=False)
    df.to_sql("customers", conn, index=False)
    conn.execute("PRAGMA query_only = ON")  # nothing can change the data
    return df, conn


def run_sql(conn, sql):
    if not sql.lower().startswith(("select", "with")):
        raise ValueError("Only SELECT queries are allowed.")
    return pd.read_sql(sql, conn)
