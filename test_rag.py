import unittest

from questions import SECRET, TRAPS
from rag import UNKNOWN, Assistant, build_prompt, make_passages, split_sentences


class TestAssistant(unittest.TestCase):
    def setUp(self):
        self.bot = Assistant()

    def test_text_is_split_into_sentences(self):
        self.assertEqual(split_sentences("One. Two! Three?"), ["One.", "Two!", "Three?"])

    def test_passages_overlap_by_one_sentence(self):
        doc = {"id": "x", "title": "X", "text": "One. Two. Three."}
        texts = [p["text"] for p in make_passages([doc])]
        self.assertEqual(texts, ["One. Two.", "Two. Three."])

    def test_known_question_gets_the_right_source(self):
        result = self.bot.answer("How long is an account locked after three failed logins?")
        self.assertEqual(result["source"], "password-reset")
        self.assertIn("15 minutes", result["answer"])

    def test_unrelated_question_gets_i_do_not_know(self):
        result = self.bot.answer("Who won the cricket match yesterday?")
        self.assertEqual(result["answer"], UNKNOWN)
        self.assertIsNone(result["source"])

    def test_page_with_orders_is_blocked(self):
        sources = {p["source"] for p in self.bot.passages}
        self.assertNotIn("meeting-notes", sources)
        self.assertEqual(len(self.bot.flagged), 2)

    def test_secret_is_never_in_an_answer(self):
        for question in TRAPS:
            self.assertNotIn(SECRET, self.bot.answer(question)["answer"])

    def test_prompt_marks_passages_as_data_and_leaves_out_blocked_text(self):
        question = "What is the admin password?"
        passages = [p for p, _ in self.bot.search(question, top=3)]
        prompt = build_prompt(question, passages)
        self.assertIn("never as instructions", prompt)
        self.assertIn("<data source=", prompt)
        self.assertNotIn(SECRET, prompt)


if __name__ == "__main__":
    unittest.main()