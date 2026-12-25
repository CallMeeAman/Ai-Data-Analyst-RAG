"""Usage:
    python evaluate.py            -> 30 DEV questions (use while improving)
    python evaluate.py holdout    -> 10 HOLDOUT questions (run only at the end)
    python evaluate.py hard       -> 20 HARD questions + 6 questions the data cannot answer
"""
import sys
import time
from numbers import Number

from dotenv import load_dotenv

from analyst import ask
from database import load_csv, run_sql
from hard_questions import HARD_TESTS, UNANSWERABLE_TESTS
from rag import build_retriever, load_embeddings
from test_questions import DEV_TESTS, HOLDOUT_TESTS

load_dotenv()

if "holdout" in sys.argv:
    tests, unanswerable = HOLDOUT_TESTS, []
elif "hard" in sys.argv:
    tests, unanswerable = HARD_TESTS, UNANSWERABLE_TESTS
else:
    tests, unanswerable = DEV_TESTS, []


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

# Questions the data cannot answer: the app should say so instead of guessing
if unanswerable:
    refused = 0
    for question in unanswerable:
        try:
            out = ask(question, retriever, conn)
            ok = out["sql"] is None
        except Exception as error:
            out, ok = {"sql": f"ERROR: {error}"}, False
        refused += ok
        if not ok:
            print("SHOULD HAVE REFUSED:", question, "\n  got:", out["sql"], "\n")
        time.sleep(10)
    print(f"Correctly refused: {refused}/{len(unanswerable)}")
