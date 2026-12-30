"""Glue between storage, retrieval and answer generation (used by the API)."""
import os

from app import db, generator
from app.retriever import TicketIndex


class TicketAssistant:
    def __init__(self, db_path=None, retriever=None, fields=("title", "resolution")):
        self.conn = db.connect(db_path or os.getenv("TICKET_DB", str(db.DEFAULT_DB)))
        if not db.all_tickets(self.conn):
            db.load_csv(self.conn)
        # BM25 on title + resolution won the comparison in evaluate.py
        self.index = TicketIndex(db.all_tickets(self.conn),
                                 retriever=retriever or os.getenv("RETRIEVER", "bm25"),
                                 fields=fields)

    def search(self, query, k=5):
        return self.index.search(query, k=k)

    def ask(self, question, k=5):
        tickets = self.search(question, k=k)
        result = generator.answer(question, tickets)
        return {"question": question, **result,
                "sources": [{"ticket_id": t["ticket_id"], "title": t["title"], "score": t["score"]} for t in tickets]}

    def stats(self):
        return {"by_category": db.stats_by_category(self.conn), "by_month": db.monthly_volume(self.conn)}
