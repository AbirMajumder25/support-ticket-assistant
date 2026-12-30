import unittest

try:
    from fastapi.testclient import TestClient
    from app.main import app
except ImportError:  # fastapi / httpx not installed
    TestClient = None


@unittest.skipIf(TestClient is None, "fastapi and httpx are needed for the API tests")
class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

    def test_search(self):
        r = self.client.get("/search", params={"q": "printer prints blank pages", "k": 3})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()["results"]), 3)

    def test_ask_returns_sources(self):
        r = self.client.post("/ask", json={"question": "Outlook is not receiving emails"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["sources"])

    def test_short_question_rejected(self):
        self.assertEqual(self.client.post("/ask", json={"question": "hi"}).status_code, 422)

    def test_stats(self):
        self.assertIn("by_category", self.client.get("/stats").json())


if __name__ == "__main__":
    unittest.main()
