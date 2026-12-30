import unittest

from app import db
from evaluate import load_queries, run


def sample_conn():
    conn = db.connect(":memory:")
    db.load_csv(conn)
    return conn


class EvaluationTests(unittest.TestCase):
    def test_best_setup_beats_title_only(self):
        results = run(db.all_tickets(sample_conn()), load_queries())
        best = results.iloc[0]
        self.assertEqual(best["fields"], "title+resolution")
        self.assertGreaterEqual(best["MRR"], 0.9)


if __name__ == "__main__":
    unittest.main()
