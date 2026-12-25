"""Usage:
    python evaluate.py            -> runs the 30 DEV questions (use while improving)
    python evaluate.py holdout    -> runs the 10 HOLDOUT questions (run only at the end)
"""
import sys
import time
from numbers import Number

from dotenv import load_dotenv

from analyst import ask
from database import load_csv, run_sql
from rag import build_retriever, load_embeddings
from test_questions import DEV_TESTS, HOLDOUT_TESTS

load_dotenv()

tests = HOLDOUT_TESTS if "holdout" in sys.argv else DEV_TESTS


def clean(df):
    return sorted(
        tuple(str(round(float(v), 2)) if isinstance(v, Number) else str(v) for v in row)
        for row in df.itertuples(index=False)
    )


df, conn = load_csv("data/customers.csv")
retriever = build_retriever(df, load_embeddings(), "eval")

correct = 0
for question, true_sql in tests:
    try:
        out = ask(question, retriever, conn)
        ok = out["result"] is not None and clean(out["result"]) == clean(run_sql(conn, true_sql))
    except Exception as error:
        out, ok = {"sql": f"ERROR: {error}"}, False
    correct += ok
    if not ok:
        print("WRONG:", question, "\n  got:", out["sql"], "\n  want:", true_sql, "\n")
    time.sleep(10)  # helps stay within the API rate limit

print(f"Accuracy: {correct}/{len(tests)} = {100 * correct / len(tests):.0f}%")
