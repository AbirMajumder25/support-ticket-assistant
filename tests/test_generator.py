import unittest

from app import generator


class GeneratorTests(unittest.TestCase):
    def test_extractive_answer_uses_most_common_resolution(self):
        tickets = [{"resolution": "A"}, {"resolution": "B"}, {"resolution": "A"}]
        self.assertTrue(generator.extractive_answer(tickets).startswith("A"))

    def test_no_tickets_gives_fallback(self):
        self.assertIn("No similar", generator.answer("anything", [])["answer"])


if __name__ == "__main__":
    unittest.main()
