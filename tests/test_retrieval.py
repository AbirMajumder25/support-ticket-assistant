import unittest

from app import db
from app.retriever import BM25Retriever, TicketIndex, tokenize


def sample_conn():
    conn = db.connect(":memory:")
    db.load_csv(conn)
    return conn


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tickets = db.all_tickets(sample_conn())

    def test_tokenize_drops_stopwords(self):
        self.assertEqual(tokenize("The VPN is not working!"), ["vpn", "working"])

    def test_bm25_prefers_matching_document(self):
        bm25 = BM25Retriever().fit(["printer jam", "vpn error", "vpn client crash"])
        scores = bm25.scores("vpn error")
        self.assertEqual(int(scores.argmax()), 1)

    def test_every_retriever_finds_vpn_tickets(self):
        for name in ["tfidf-word", "tfidf-char", "bm25"]:
            results = TicketIndex(self.tickets, retriever=name).search("vpn will not connect", k=3)
            self.assertTrue(results, name)
            self.assertTrue(all(r["issue_type"] == "vpn_connect" for r in results), name)

    def test_unknown_words_return_nothing(self):
        self.assertEqual(TicketIndex(self.tickets).search("zzzz qqqq", k=5), [])


if __name__ == "__main__":
    unittest.main()
