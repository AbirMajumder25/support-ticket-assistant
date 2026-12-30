import unittest

from app import db


def sample_conn():
    conn = db.connect(":memory:")
    db.load_csv(conn)
    return conn


class DatabaseTests(unittest.TestCase):
    def test_loads_all_tickets(self):
        conn = sample_conn()
        self.assertEqual(len(db.all_tickets(conn)), 600)

    def test_reload_does_not_duplicate(self):
        conn = sample_conn()
        db.load_csv(conn)
        self.assertEqual(len(db.all_tickets(conn)), 600)

    def test_stats_add_up(self):
        conn = sample_conn()
        self.assertEqual(sum(r["tickets"] for r in db.stats_by_category(conn)), 600)
        self.assertEqual(sum(r["tickets"] for r in db.monthly_volume(conn)), 600)

    def test_get_tickets_keeps_order(self):
        conn = sample_conn()
        rows = db.get_tickets(conn, ["T-00003", "T-00001"])
        self.assertEqual([r["ticket_id"] for r in rows], ["T-00003", "T-00001"])


if __name__ == "__main__":
    unittest.main()
