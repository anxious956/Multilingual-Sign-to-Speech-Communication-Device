"""python -m unittest discover tests"""
import itertools
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from sentence_builder import build, sentence_for  # noqa: E402

VOCAB = sorted({re.sub(r"\d+$", "", g).lower() for g in (REPO / "tools/vocab_glosses_v0.txt").read_text().split()})

PHRASES = {
    "where bathroom": "Where is the bathroom?",
    "bathroom where": "Where is the bathroom?",
    "excuse where toilet please": "Excuse me, where is the bathroom, please?",
    "hello want coffee please": "Hello, I would like a coffee, please.",
    "want big coffee please": "I would like a big coffee, please.",
    "coffee big me want": "I would like a big coffee.",
    "want coffee me": "I would like a coffee.",
    "want coffee water": "I would like a coffee and some water.",
    "me want buy ticket": "I would like to buy a ticket.",
    "want pay creditcard": "I would like to pay by credit card.",
    "want change appointment": "I would like to change an appointment.",
    "need interpreter": "I need an interpreter.",
    "need go bathroom": "I need to go to the bathroom.",
    "he need doctor": "He needs a doctor.",
    "my mother need medicine": "My mother needs some medicine.",
    "my bag where": "Where is my bag?",
    "ticket how cost": "How much does the ticket cost?",
    "have appointment tomorrow morning": "I have an appointment tomorrow morning.",
    "appointment tomorrow": "My appointment is tomorrow.",
    "you have interpreter": "Do you have an interpreter?",
    "you open tomorrow": "Are you open tomorrow?",
    "when close today": "When do you close today?",
    "sorry me not understand": "Sorry, I do not understand.",
    "he not understand": "He does not understand.",
    "me not have money": "I do not have any money.",
    "not want coffee": "I do not want a coffee.",
    "me not need bag thankyou": "I do not need a bag. Thank you.",
    "no thankyou": "No, thank you.",
    "yes please": "Yes, please.",
    "finish pay": "I have already paid.",
    "pay finish": "I have already paid.",
    "yesterday me buy bag": "I bought a bag yesterday.",
    "yesterday not pay": "I did not pay yesterday.",
    "write please": "Can you write it down, please?",
    "give me water please": "Can you give me some water, please?",
    "where pay": "Where can I pay?",
    "your name what": "What is your name?",
    "nice meet you": "Nice to meet you.",
    "good morning": "Good morning.",
    "drink water please": "I would like some water, please.",
    "thankyou finish": "Thank you, I am finished.",
    "need more time": "I need more time.",
    "bus when": "When is the bus?",
    "me hurt": "I am in pain.",
}


def sign(word, prob=0.9, abstain=False, top=None):
    return {"sign": word, "prob": prob, "abstain": abstain, "top": top or [[word, prob]]}


class Phrases(unittest.TestCase):
    def test_phrases(self):
        for signs, expected in PHRASES.items():
            with self.subTest(signs):
                self.assertEqual(sentence_for(signs.split()), (expected, "template"))

    def test_repeated_sign(self):
        self.assertEqual(sentence_for(["where", "where", "bathroom"])[0], "Where is the bathroom?")

    def test_no_template_keeps_every_word(self):
        self.assertEqual(sentence_for("doctor week ticket".split()), ("Doctor week ticket.", "words"))

    def test_vocabulary(self):
        """All one- and two-sign inputs give a clean sentence, and a NOT is never lost."""
        self.assertEqual(len(VOCAB), 134)
        for w in itertools.chain(((a,) for a in VOCAB), itertools.product(VOCAB, repeat=2)):
            text, source = sentence_for(list(w))
            self.assertRegex(text, r"^[A-Z][A-Za-z', ]*(\. [A-Z][a-z ]*)?[.?]$|^[A-Z][A-Za-z', ]*\? [A-Z][a-z ]*\.$", w)
            self.assertNotIn("  ", text)
            if "not" in w:
                self.assertRegex(text.lower(), r"\bnot\b", w)


class Proposals(unittest.TestCase):
    def test_accepted(self):
        r = build([sign("where"), sign("bathroom")])
        self.assertEqual((r["status"], r["unsure"], r["alternatives"]), ("confirm", [], []))

    def test_unsure_sign_must_be_chosen(self):
        r = build([sign("want"), sign("water", 0.4, True, [["water", 0.4], ["coffee", 0.3], ["who", 0.1]])])
        self.assertEqual(r["status"], "choose")
        self.assertEqual(r["unsure"], [{"index": 1, "sign": "water", "options": ["water", "coffee", "who"]}])
        self.assertEqual(r["alternatives"], [{"sentence": "I would like a coffee.", "words": ["want", "coffee"]}])

    def test_confused_pair_is_offered(self):
        r = build([sign("good")])
        self.assertEqual(r["status"], "confirm")
        self.assertIn("Thank you.", [a["sentence"] for a in r["alternatives"]])
        r = build([sign("you"), sign("open"), sign("now")])
        self.assertEqual(r["sentence"], "Are you open now?")
        self.assertEqual(r["alternatives"][0]["sentence"], "Are you open today?")

    def test_many_unsure_signs(self):
        top = [[w, 0.2] for w in ("want", "need", "have", "water", "coffee")]
        r = build([sign("want", 0.2, True, top)] * 8)
        self.assertEqual(len(r["unsure"]), 8)

    def test_empty(self):
        self.assertEqual(build([])["sentence"], "")


if __name__ == "__main__":
    unittest.main()
