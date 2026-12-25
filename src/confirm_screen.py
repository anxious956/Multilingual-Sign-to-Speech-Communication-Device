"""Confirmation screen (Goal 2, step 2): the user checks the English sentence before anything is spoken.

Follows the file that live_demo.py --jsonl writes, builds a sentence from every new stretch of signing
(sentence_builder.py) and shows it in the browser, sized for the device's 7-inch touchscreen (1024 x 600).
The user picks unsure signs, corrects or removes a sign, chooses the output language and confirms, or signs
again. Confirmed sentences are appended to a file, which is what translation and speech read:
    {"sentence": "Where is the bathroom?", "language": "tr", "words": ["where", "bathroom"], "time": 1766500000.0}

Only a confirmation writes that file, and only when no sign is left unsure and the sentence confirmed is the
one on the screen. Signing that arrives while a sentence is waiting for an answer does not replace it; the
newest is kept and shown next. The page is served to this computer only (127.0.0.1) and works offline.

Usage:
    python src/confirm_screen.py --demo                      (made-up signs, no camera or model)
    python src/confirm_screen.py --jsonl results.jsonl       (next to: live_demo.py ... --jsonl results.jsonl)
"""
import argparse
import json
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from sentence_builder import build

PAGE = Path(__file__).with_name("confirm_screen.html")
LANGUAGES = ("en", "tr", "es")


def demo_sign(word, prob=0.9, others=(), abstain=False):
    top = [[word, prob]] + [[w, round((1 - prob) / (i + 2), 2)] for i, w in enumerate(others)]
    return {"sign": word, "prob": prob, "top": top, "abstain": abstain}


DEMO = [
    [demo_sign("where", 0.91, ["what", "which"]), demo_sign("bathroom", 0.88, ["toilet", "ticket"])],
    [demo_sign("want", 0.86, ["need", "have"]),
     demo_sign("water", 0.41, ["coffee", "medicine", "ticket", "food"], abstain=True), demo_sign("please", 0.93)],
    [demo_sign("good", 0.71, ["thankyou", "nice"])],
    [demo_sign("have", 0.8, ["need"]), demo_sign("appointment", 0.48, ["address", "interpreter"], abstain=True),
     demo_sign("today", 0.52, ["now", "day"], abstain=True)],
    [demo_sign("doctor", 0.78, ["nurse"]), demo_sign("week", 0.7, ["minute"])],
    [demo_sign("where", 0.92, ["what"]), demo_sign("bathroom", 0.9, ["ticket"]), demo_sign("wait", 0.65, ["finish"])],
]


class Stale(Exception):
    """The request is about a sentence that is no longer the one on the screen."""


class Session:
    """What is on the screen. Every change gets a new version, and every action must name the version it saw."""

    def __init__(self, out, language="en"):
        self.out, self.language = Path(out), language
        self.version, self.signs, self.proposal, self.waiting, self.last = 0, None, None, None, None
        self.lock = threading.RLock()

    def _show(self, signs):
        self.signs = signs or None
        self.proposal = build(signs) if signs else None
        self.version += 1

    def add(self, signs):
        """A new stretch of signing from Goal 1."""
        if not signs:
            return
        with self.lock:
            if self.signs:
                self.waiting = signs
                self.version += 1
            else:
                self._show(signs)

    def _next(self):
        signs, self.waiting = self.waiting, None
        self._show(signs)

    def state(self):
        with self.lock:
            signs = [{"sign": s["sign"], "unsure": bool(s.get("abstain")),
                      "options": [c[0] for c in s.get("top", [])] or [s["sign"]]} for s in self.signs or []]
            return {"version": self.version, "proposal": self.proposal, "signs": signs, "last": self.last,
                    "waiting": self.waiting is not None, "language": self.language}

    def act(self, action, version, **data):
        with self.lock:
            if version != self.version:
                raise Stale
            if action == "language":
                if data["language"] not in LANGUAGES:
                    raise ValueError("unknown language")
                self.language = data["language"]
                self.version += 1
                return
            if not self.signs:
                raise ValueError("nothing on the screen")
            if action == "again":
                self.last = None
                self._next()
            elif action == "confirm":
                self._confirm()
            elif action == "choose":  # the user names one sign: it is sure from now on
                i, word = data["index"], data["word"]
                sign = self._sign(i)
                if word not in [c[0] for c in sign.get("top", [])] + [sign["sign"]]:
                    raise ValueError("not one of the candidates")
                self._show(self.signs[:i] + [{**sign, "sign": word, "prob": 1.0, "abstain": False}] + self.signs[i + 1:])
            elif action == "remove":
                i = data["index"]
                self._sign(i)
                if len(self.signs) == 1:
                    raise ValueError("the last sign cannot be removed; sign again instead")
                self._show(self.signs[:i] + self.signs[i + 1:])
            elif action == "alternative":  # a whole other sentence from the list
                chosen = self.proposal["alternatives"][self._index(data["index"])]
                signs = [s for i, s in enumerate(self.signs) if i != chosen.get("left_out")]
                self._show([{**s, "sign": w, "prob": 1.0, "abstain": False} for s, w in zip(signs, chosen["words"])])
            else:
                raise ValueError("unknown action")

    @staticmethod
    def _index(i):
        if type(i) is not int or i < 0:
            raise ValueError("bad index")
        return i

    def _sign(self, i):
        return self.signs[self._index(i)]

    def _confirm(self):
        if self.proposal["status"] != "confirm":
            raise ValueError("a sign is still unsure")
        done = {"sentence": self.proposal["sentence"], "language": self.language, "words": self.proposal["words"],
                "time": round(time.time(), 3)}
        self.out.parent.mkdir(parents=True, exist_ok=True)
        with open(self.out, "a", encoding="utf-8") as f:  # if this fails the sentence stays on the screen
            f.write(json.dumps(done) + "\n")
        self.last = done
        self._next()


def read_new(path, position):
    """Complete lines added to the file since position -> (list of sign lists, new position)."""
    try:
        size = path.stat().st_size
        if size < position:  # the file was started again
            position = 0
        if size == position:
            return [], position
        with open(path, "rb") as f:
            f.seek(position)
            data = f.read()
    except FileNotFoundError:
        return [], 0
    complete = data[:data.rfind(b"\n") + 1]  # a line still being written waits for the next look
    found = []
    for line in complete.splitlines():
        if not line.strip():
            continue
        try:
            signs = json.loads(line)["signs"]
            build(signs)  # a damaged line must not reach the screen
            found.append(signs)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
            print(f"skipped a line that is not in the hand-off format: {e!r}")
    return found, position + len(complete)


def follow(path, session, position, every=0.15):
    while True:
        found, position = read_new(path, position)
        for signs in found:
            session.add(signs)
        time.sleep(every)


def play_demo(session):
    """Shows the next example whenever the screen is free."""
    i = 0
    while True:
        if session.state()["proposal"] is None:
            time.sleep(1.5)
            session.add(DEMO[i % len(DEMO)])
            i += 1
        time.sleep(0.2)


def handler(session):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body, kind="application/json"):
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def local(self):
            """Refuse other websites open in the same browser."""
            host = self.headers.get("Host", "").rsplit(":", 1)[0]
            if host in ("127.0.0.1", "localhost"):
                return True
            self.reply(403, {"error": "local use only"})
            return False

        def do_GET(self):
            if not self.local():
                return
            if self.path == "/":
                self.reply(200, PAGE.read_bytes(), "text/html")
            elif self.path == "/state":
                self.reply(200, session.state())
            else:
                self.reply(404, {"error": "not found"})

        def do_POST(self):
            if not self.local():
                return
            if self.path != "/act" or self.headers.get("Content-Type") != "application/json":
                return self.reply(400, {"error": "bad request"})
            try:
                data = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 10000)))
                session.act(data.pop("action"), data.pop("version"), **data)
                code = 200
            except Stale:
                code = 409  # the page shows the current sentence; nothing was done
            except (ValueError, KeyError, TypeError, IndexError, AttributeError) as e:
                return self.reply(400, {"error": str(e)})
            except OSError as e:
                print(f"could not save the confirmed sentence: {e}")
                return self.reply(500, {"error": "could not save"})
            self.reply(code, session.state())

        def log_message(self, *args):
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--jsonl", help="the file live_demo.py --jsonl writes; new lines are shown as they arrive")
    source.add_argument("--demo", action="store_true", help="made-up signs, to try the screen")
    parser.add_argument("--from-start", action="store_true", help="also use what is already in the --jsonl file")
    parser.add_argument("--out", default="data/confirmed.jsonl", help="confirmed sentences (default: %(default)s)")
    parser.add_argument("--language", choices=LANGUAGES, default="en", help="output language at the start")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    args = parser.parse_args()

    session = Session(args.out, args.language)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler(session))
    if args.demo:
        job = (play_demo, (session,))
    else:
        path = Path(args.jsonl)
        start = path.stat().st_size if path.exists() and not args.from_start else 0
        job = (follow, (path, session, start))
    threading.Thread(target=job[0], args=job[1], daemon=True).start()
    url = f"http://127.0.0.1:{args.port}/"
    print(f"confirmation screen: {url}  (Ctrl+C stops it)\nconfirmed sentences go to {args.out}", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
