"""python -m unittest discover tests"""
import http.client
import json
import sys
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from confirm_screen import DEMO, Session, Stale, demo_sign, handler, read_new  # noqa: E402

WHERE, WATER = DEMO[0], DEMO[1]  # all sure / water unsure


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.s = Session(self.folder / "out" / "confirmed.jsonl")

    def confirmed(self):
        return [json.loads(x) for x in self.s.out.read_text("utf-8").splitlines()] if self.s.out.exists() else []

    def act(self, action, **data):
        self.s.act(action, self.s.version, **data)


class Screen(Base):
    def test_confirm_writes_sentence_and_language(self):
        self.s.add(WHERE)
        self.act("language", language="tr")
        self.assertEqual(self.confirmed(), [])
        self.act("confirm")
        done = self.confirmed()
        self.assertEqual([(d["sentence"], d["language"]) for d in done], [("Where is the bathroom?", "tr")])
        self.assertIsNone(self.s.state()["proposal"])
        with self.assertRaises(ValueError):  # nothing left to confirm
            self.act("confirm")
        self.assertEqual(len(self.confirmed()), 1)

    def test_unsure_sign_blocks_confirm(self):
        self.s.add(WATER)
        with self.assertRaises(ValueError):
            self.act("confirm")
        self.assertEqual(self.confirmed(), [])
        self.act("choose", index=1, word="coffee")
        self.act("confirm")
        self.assertEqual(self.confirmed()[0]["sentence"], "I would like a coffee, please.")

    def test_choose_only_from_candidates(self):
        self.s.add(WATER)
        for data in ({"index": 1, "word": "bus"}, {"index": -1, "word": "please"}, {"index": True, "word": "water"}):
            with self.assertRaises(ValueError):
                self.act("choose", **data)

    def test_old_tap_does_nothing(self):
        self.s.add(WHERE)
        seen = self.s.version
        self.act("again")
        self.s.add(WATER)
        for action in ("confirm", "again"):
            with self.assertRaises(Stale):
                self.s.act(action, seen)
        self.assertEqual(self.confirmed(), [])

    def test_new_signing_waits(self):
        self.s.add(WHERE)
        self.s.add([demo_sign("yes")])
        self.s.add([demo_sign("help")])
        self.assertEqual(self.s.state()["proposal"]["sentence"], "Where is the bathroom?")
        self.assertTrue(self.s.state()["waiting"])
        self.act("confirm")
        self.assertEqual(self.s.state()["proposal"]["sentence"], "Can you help me?")
        self.assertFalse(self.s.state()["waiting"])

    def test_alternative_and_remove(self):
        self.s.add(DEMO[2])
        self.act("alternative", index=0)
        self.assertEqual(self.s.state()["proposal"]["sentence"], "Thank you.")
        with self.assertRaises(ValueError):
            self.act("remove", index=0)
        self.act("again")
        self.s.add(WATER)
        self.act("remove", index=2)
        self.assertEqual(self.s.state()["proposal"]["words"], ["want", "water"])

    def test_alternative_without_an_extra_sign(self):
        for i in range(3):  # wherever the extra sign is, the right one goes
            self.s.add([demo_sign("bathroom"), demo_sign("where")][:i] + [demo_sign("week", 0.6)]
                       + [demo_sign("bathroom"), demo_sign("where")][i:])
            self.assertEqual(self.s.state()["proposal"]["source"], "words")
            self.act("alternative", index=0)
            self.assertEqual([s["sign"] for s in self.s.state()["signs"]], ["bathroom", "where"])
            self.act("confirm")
            self.assertEqual(self.confirmed()[-1]["sentence"], "Where is the bathroom?")

    def test_failed_save_keeps_sentence(self):
        self.s.out = self.folder  # a folder cannot be written to
        self.s.add(WHERE)
        with self.assertRaises(OSError):
            self.act("confirm")
        self.assertEqual(self.s.state()["proposal"]["sentence"], "Where is the bathroom?")


class Follow(Base):
    def test_reads_only_complete_new_lines(self):
        f = self.folder / "in.jsonl"
        self.assertEqual(read_new(f, 0), ([], 0))
        line = json.dumps({"signs": WHERE}).encode() + b"\n"
        f.write_bytes(line + line[:20])
        found, pos = read_new(f, 0)
        self.assertEqual((found, pos), ([WHERE], len(line)))
        f.write_bytes(line * 2)
        self.assertEqual(read_new(f, pos), ([WHERE], 2 * len(line)))
        f.write_bytes(line)  # started again
        self.assertEqual(read_new(f, 2 * len(line)), ([WHERE], len(line)))

    def test_skips_damaged_lines(self):
        f = self.folder / "in.jsonl"
        f.write_bytes(b'nonsense\n{"signs": [{}]}\n[]\n' + json.dumps({"signs": WHERE}).encode() + b"\n")
        self.assertEqual(read_new(f, 0)[0], [WHERE])


class Server(Base):
    def setUp(self):
        super().setUp()
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler(self.s))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_address[1]

    def ask(self, method, path, data=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        body = json.dumps(data) if data is not None else None
        c.request(method, path, body, {"Content-Type": "application/json", **headers})
        r = c.getresponse()
        out = r.status, r.read()
        c.close()
        return out

    def test_page_and_actions(self):
        self.assertIn(b"<!DOCTYPE html>", self.ask("GET", "/")[1])
        self.s.add(WHERE)
        version = json.loads(self.ask("GET", "/state")[1])["version"]
        self.assertEqual(self.ask("POST", "/act", {"action": "confirm", "version": version - 1})[0], 409)
        self.assertEqual(self.ask("POST", "/act", {"action": "nope", "version": version})[0], 400)
        self.assertEqual(self.ask("POST", "/act", [1])[0], 400)
        self.assertEqual(self.ask("POST", "/act", {"action": "confirm", "version": version})[0], 200)
        self.assertEqual(len(self.confirmed()), 1)

    def test_other_websites_are_refused(self):
        self.s.add(WHERE)
        order = {"action": "confirm", "version": self.s.version}
        self.assertEqual(self.ask("POST", "/act", order, **{"Content-Type": "text/plain"})[0], 400)
        self.assertEqual(self.ask("POST", "/act", order, Host="evil.example:80")[0], 403)
        self.assertEqual(self.confirmed(), [])


if __name__ == "__main__":
    unittest.main()
