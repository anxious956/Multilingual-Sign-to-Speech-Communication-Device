"""python -m unittest discover tests"""
import itertools
import random
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "src"), str(REPO / "tools")]
from lm_cases import NEGATION, NOT_SIGNS, check, load  # noqa: E402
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
    "want change appointment": "I would like to change my appointment.",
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
    # the first blind set, after its short gaps were covered
    "hello my name write here": "Hello, do I write my name here?",
    "appointment finish me go now": "My appointment is finished. I am going now.",
    "you help my mother please": "Can you help my mother, please?",
    "interpreter not come why": "Why is the interpreter not coming?",
    "me deaf my friend hearing help": "I am deaf. My friend is hearing. Can you help me?",
    "which office me go": "Which office do I go to?",
    "door close": "Can you close the door?",
    "my pain more now": "The pain is worse now.",
    "need medicine same": "I need the same medicine.",
    "my mother medicine where": "Where is my mother's medicine?",
    "father hospital yesterday": "My father was at the hospital yesterday.",
    "nurse nice thankyou": "The nurse is nice. Thank you.",
    "cheap bag where": "Where can I find a cheap bag?",
    "price different why": "Why is the price different?",
    "money more need": "I need more money.",
    "me pay yesterday": "I paid yesterday.",
    "not want bag thankyou": "I do not want a bag. Thank you.",
    "creditcard problem pay money ok": "I have a problem with my credit card. Can I pay in cash?",
    "open now": "Are you open now?",
    "shop near here where": "Where is the nearest store?",
    "me buy ticket finish": "I have already bought a ticket.",
    "bus not come": "The bus is not coming.",
    "train slow today": "The train is slow today.",
    "where bus go": "Where does this bus go?",
    "car problem need phone call": "I have a problem with my car. I need to make a phone call.",
    "ticket change where": "Where can I change my ticket?",
    "bus stop near hospital": "Is the bus stop near the hospital?",
    "me go left": "Do I go left?",
    "hospital up left": "The hospital is upstairs on the left.",
    "how me go train": "How can I go to the train?",
    "friend come car": "My friend is coming by car.",
    "you deaf": "Are you deaf?",
    "you hearing know sign": "Are you hearing? Do you know sign language?",
    "nice name": "That is a nice name.",
    "your mother fine": "Is your mother fine?",
    "we meet tomorrow morning": "We will meet tomorrow morning.",
    "sorry again": "Sorry, can you say that again?",
    "me understand now thankyou": "I understand now. Thank you.",
    "bye meet tomorrow": "Bye, see you tomorrow.",
    "door open please": "Can you open the door?",
    "no problem": "No problem.",
    "not today": "Not today.",
    "who he": "Who is he?",
    "pain here": "It hurts here.",
    "pain not stop": "The pain has not stopped.",
    "when pay": "When can I pay?",
    "bus not come yesterday": "The bus did not come yesterday.",
    "meet tomorrow": "See you tomorrow.",
    "nice nurse": "The nurse is nice.",
    "finish not": "I am not finished.",
    "my ticket here": "My ticket is here.",
    "ok why": "OK, why?",
    "you come tomorrow": "Are you coming tomorrow?",
    "how far hospital": "How far is the hospital?",
    # 40 sequences written before the templates for regular patterns, to see whether those generalise
    "nurse ready when": "When will the nurse be ready?",
    "train ticket buy where": "Where can I buy a train ticket?",
    "bus come when": "When does the bus come?",
    "shop close when": "What time does the store close?",
    "hospital open now": "Is the hospital open now?",
    "medicine how take": "How should I take the medicine?",
    "my friend sick need medicine": "My friend is sick. They need some medicine.",
    "me hungry want eat": "I am hungry. I would like to eat.",
    "me deaf you sign": "I am deaf. Do you know sign language?",
    "he hearing me deaf": "He is hearing. I am deaf.",
    "phone change want": "I would like to change a phone.",
    "bag find where": "Where can I find the bag?",
    "my phone not here": "My phone is not here.",
    "train stop here": "Does the train stop here?",
    "which train go hospital": "Which train goes to the hospital?",
    "office near hospital": "Is the office near the hospital?",
    "door left right": "Is the door on the left or on the right?",
    "wait doctor": "I am waiting for the doctor.",
    "doctor name what": "What is the doctor's name?",
    "email write please": "Can you write down the email address, please?",
    "your email what": "What is your email address?",
    "water more please": "Can I have more water, please?",
    "me come tomorrow": "I will come tomorrow.",
    "my mother wait here": "My mother is waiting here.",
    "pay money ok": "Can I pay in cash?",
    "leave now ok": "Can I leave now?",
    "tomorrow not today": "Tomorrow, not today.",
    "not my phone": "That is not my phone.",
    "shop not open": "The store is not open.",
    "appointment today not tomorrow": "My appointment is today, not tomorrow.",
    "interpreter come tomorrow": "Is the interpreter coming tomorrow?",
    "you have coffee": "Do you have a coffee?",
    "sell medicine": "Do you sell medicine?",
    "coffee cost how": "How much does the coffee cost?",
    "bag problem help": "I have a problem with my bag. Can you help me?",
    "my friend come soon": "My friend is coming soon.",
    "meet nurse when": "When can I meet the nurse?",
    "me not understand write please": "I do not understand. Can you write it down, please?",
    "change ticket tomorrow ok": "Can I change my ticket tomorrow?",
    "car stop here ok": "Can I stop the car here?",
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

    def test_owner_after_the_noun(self):
        for signs, expected in {
                "friend my deaf": "My friend is deaf.",
                "appointment my when": "When is my appointment?",
                "bag my where": "Where is my bag?",
                "name your what": "What is your name?",
                "phone numbers my change": "I would like to change my phone number.",
                "mother my sick need doctor": "My mother is sick. She needs a doctor.",
                "not bag my": "That is not my bag.",
                "my bag my where": "Where is my bag?",
                "he doctor my": "He is my doctor.",
                "problem my time": "I have a problem with my time."}.items():
            with self.subTest(signs):
                self.assertEqual(sentence_for(signs.split()), (expected, "template"))
        # MY already has a noun of its own: not moved, and the words stay in the signed order
        for signs in ("doctor my mother sick", "coffee my small bag", "friend my name what"):
            self.assertEqual(sentence_for(signs.split()), (signs.capitalize() + ".", "words"))

    def test_action_after_its_object(self):
        for signs, expected in {
                "ticket me buy yesterday": "I bought a ticket yesterday.",
                "ticket he buy yesterday": "He bought a ticket yesterday.",
                "ticket me not buy": "I do not want to buy a ticket.",
                "ticket me want buy": "I would like to buy a ticket.",
                "big bag me buy finish": "I have already bought a big bag.",
                "ticket buy how": "How can I buy a ticket?",
                "phone sell you": "Do you sell phones?",
                "door close you": "Can you close the door?",
                "hospital go yesterday": "I went to the hospital yesterday.",
                "office me go now": "I am going to the office now.",
                "father shop go": "My father is going to the store.",
                "creditcard me pay": "I would like to pay by credit card.",
                "doctor me call yesterday": "I called the doctor yesterday."}.items():
            with self.subTest(signs):
                self.assertEqual(sentence_for(signs.split()), (expected, "template"))
        # who does it is not clear, or it makes no sense: left as signs
        for signs in ("mother call", "father he buy ticket", "ticket drink"):
            self.assertEqual(sentence_for(signs.split())[1], "words", signs)

    def test_no_template_keeps_every_word(self):
        self.assertEqual(sentence_for("doctor week ticket".split()), ("Doctor week ticket.", "words"))

    def test_vocabulary(self):
        """All one- and two-sign inputs give a clean sentence, and a NOT is never lost."""
        self.assertEqual(len(VOCAB), 134)
        for w in itertools.chain(((a,) for a in VOCAB), itertools.product(VOCAB, repeat=2)):
            text, source = sentence_for(list(w))
            self.assertRegex(text, r"^[A-Z][A-Za-z', ]*[.?]( [A-Z][A-Za-z', ]*[.?])*$", w)
            self.assertNotIn("  ", text)
            if "not" in w:
                self.assertRegex(text, NEGATION, w)


    def test_cases_for_the_language_model(self):
        """Cases that have a template keep their meaning; unclear ones are left alone."""
        covered = 0
        for c in load():
            text, source = sentence_for(c["signs"])
            with self.subTest(" ".join(c["signs"])):
                if c["kind"] == "unclear":
                    self.assertEqual(source, "words")
                elif source == "template":
                    covered += 1
                    self.assertEqual(check(c, text), [])
        self.assertGreaterEqual(covered, 65)
        for c in load("counter"):
            text, source = sentence_for(c["signs"])
            with self.subTest(" ".join(c["signs"])):
                if source == "template":
                    self.assertEqual(check(c, text), [])

    def test_second_part_is_about_the_same_person(self):
        self.assertEqual(sentence_for("mother sick yesterday now fine".split())[0],
                         "My mother was sick yesterday. She is fine now.")
        for w in VOCAB:  # MY FATHER SICK + something: never "I" unless ME was signed
            for rest in ([w], [w, "now"], ["need", w], [w, "want"]):
                text, source = sentence_for(["my", "father", "sick"] + rest)
                if source == "template" and "me" not in rest:
                    self.assertNotRegex(text, r"\. I (?!cannot)", rest)

    def test_not_is_never_lost_or_invented(self):
        rng = random.Random(0)
        for n in (3, 3, 3, 4) * 4000:
            w = rng.sample(VOCAB, n)
            text, source = sentence_for(w)
            if source == "template":
                self.assertEqual(bool(NEGATION.search(text)), bool(NOT_SIGNS & set(w)), (w, text))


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

    def test_extra_sign_can_be_left_out(self):
        r = build([sign("where"), sign("bathroom"), sign("wait", 0.65)])
        self.assertEqual((r["source"], r["status"]), ("words", "confirm"))
        self.assertEqual(r["alternatives"][0],
                         {"sentence": "Where is the bathroom?", "words": ["where", "bathroom"], "left_out": 2})
        # a sentence that fits stays as it is, and a NOT is never offered to be left out
        self.assertFalse(any("left_out" in a for a in build([sign("where"), sign("bathroom")])["alternatives"]))
        rng = random.Random(1)
        for _ in range(3000):
            words = rng.sample(VOCAB, 3) + ["not"]
            rng.shuffle(words)
            for a in build([sign(w) for w in words])["alternatives"]:
                self.assertIn("not", a["words"])
                self.assertRegex(a["sentence"], NEGATION, words)

    def test_many_unsure_signs(self):
        top = [[w, 0.2] for w in ("want", "need", "have", "water", "coffee")]
        r = build([sign("want", 0.2, True, top)] * 8)
        self.assertEqual(len(r["unsure"]), 8)

    def test_empty(self):
        self.assertEqual(build([])["sentence"], "")


if __name__ == "__main__":
    unittest.main()
