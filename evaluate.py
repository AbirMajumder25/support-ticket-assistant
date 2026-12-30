"""Compare retrieval setups on a labelled set of user questions.

For every question we know which kind of issue it is about. A retrieved ticket
counts as relevant if it has the same issue type. Metrics:
  P@k   - precision at k: share of the top-k tickets that are relevant (k = 1, 3, 5)
  MRR   - mean reciprocal rank: 1 / rank of the first relevant ticket, averaged

Run:  python evaluate.py            (prints a table, writes results/evaluation.csv)
"""
import csv
import itertools
from pathlib import Path

import pandas as pd

from app import db
from app.retriever import TicketIndex, available_retrievers

FIELD_SETS = {"title": ("title",), "title+resolution": ("title", "resolution")}
K_VALUES = [1, 3, 5]
QUERIES = Path(__file__).parent / "data" / "eval_queries.csv"
OUT = Path(__file__).parent / "results" / "evaluation.csv"


def load_queries(path=QUERIES):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def score_setup(index, queries):
    totals = {f"P@{k}": 0.0 for k in K_VALUES}
    rr = 0.0
    for q in queries:
        labels = [r["issue_type"] == q["issue_type"] for r in index.search(q["query"], k=10)]
        for k in K_VALUES:
            totals[f"P@{k}"] += sum(labels[:k]) / k
        rr += next((1 / (i + 1) for i, ok in enumerate(labels) if ok), 0.0)
    n = len(queries)
    return {**{m: round(v / n, 3) for m, v in totals.items()}, "MRR": round(rr / n, 3)}


def run(tickets, queries):
    rows = []
    for name, (fields_label, fields) in itertools.product(available_retrievers(), FIELD_SETS.items()):
        index = TicketIndex(tickets, retriever=name, fields=fields)
        rows.append({"retriever": name, "fields": fields_label, **score_setup(index, queries)})
    return pd.DataFrame(rows).sort_values(["MRR", "P@5"], ascending=False).reset_index(drop=True)


def main():
    conn = db.connect(":memory:")
    db.load_csv(conn)
    results = run(db.all_tickets(conn), load_queries())
    OUT.parent.mkdir(exist_ok=True)
    results.to_csv(OUT, index=False)
    print(f"Compared {len(results)} retrieval setups on {len(load_queries())} questions:\n")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
