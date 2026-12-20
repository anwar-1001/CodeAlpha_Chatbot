import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chatbot import Chatbot  # noqa: E402


class TestChatbot(unittest.TestCase):
    def setUp(self):
        self.bot = Chatbot()

    def test_greeting(self):
        self.assertEqual(self.bot.predict("hello")[0], "greeting")

    def test_cloud_question(self):
        tag, conf = self.bot.predict("what is cloud computing?")
        self.assertEqual(tag, "cloud")
        self.assertGreaterEqual(conf, 0.34)

    def test_devops_partial_match(self):
        self.assertEqual(self.bot.predict("explain devops please")[0], "devops")

    def test_fallback_for_unknown(self):
        self.assertEqual(self.bot.predict("quantum banana spaceship recipe")[0], "fallback")
        self.assertTrue(self.bot.reply("quantum banana spaceship recipe"))

    def test_empty_message(self):
        self.assertIn("type a message", self.bot.reply("  "))


if __name__ == "__main__":
    unittest.main()
