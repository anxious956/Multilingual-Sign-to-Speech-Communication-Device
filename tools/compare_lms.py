"""Compare small language models on the signs that have no template (docs/LANGUAGE_MODEL.md).

Needs a running Ollama with the models pulled. Every model gets the same prompt and no randomness. The
processor is used unless --gpu is given, and models run one after the other so that the times are fair.

    python tools/compare_lms.py granite=hf.co/ibm-granite/granite-4.0-350m-GGUF:Q8_0 --out data/lm
Writes <out>_<name>.jsonl with every answer (read them: check() is only a first filter) and prints a summary.
"""
import argparse
import collections
import json
import statistics
import time
import urllib.request
from pathlib import Path

from lm_cases import check, load

URL = "http://127.0.0.1:11434/api/"
SYSTEM = ("You turn American Sign Language glosses into one short, natural English request or statement that the "
          "signer says to a clerk at a service counter. Use every gloss. Do not add facts. Keep every 'not'. "
          "Without another person named, the signer talks about themselves. If the glosses do not make a clear "
          "sentence, answer only ?. Answer with the sentence only.")


def ask(path, data):
    r = urllib.request.Request(URL + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=120))


def messages(signs):
    out = [{"role": "system", "content": SYSTEM}]
    for c in load("example"):  # only the example cases, never the scored ones
        out += [{"role": "user", "content": " ".join(c["signs"]).upper()},
                {"role": "assistant", "content": (c["good"] or ["?"])[0]}]
    return out + [{"role": "user", "content": " ".join(signs).upper()}]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("models", nargs="+", help="name=ollama model")
    parser.add_argument("--out", default="data/lm")
    parser.add_argument("--gpu", action="store_true")
    parser.add_argument("--threads", type=int, default=4, help="processor threads (default: 4)")
    args = parser.parse_args()
    options = {"temperature": 0, "seed": 0, "num_predict": 60, "num_ctx": 1024, "num_thread": args.threads}
    if not args.gpu:
        options["num_gpu"] = 0

    cases = load()
    kinds = list(dict.fromkeys(c["kind"] for c in cases))
    for item in args.models:
        name, model = item.split("=", 1)
        thinks = "thinking" in ask("show", {"model": model}).get("capabilities", [])
        request = {"model": model, "stream": False, "options": options, **({"think": False} if thinks else {})}
        ask("chat", {**request, "messages": messages(["hello"])})  # load it before timing
        passed, times, rows = collections.Counter(), [], []
        for c in cases:
            t = time.perf_counter()
            answer = ask("chat", {**request, "messages": messages(c["signs"])})["message"]["content"].strip()
            times.append(time.perf_counter() - t)
            found = check(c, answer)
            passed[c["kind"]] += not found
            rows.append({"kind": c["kind"], "signs": " ".join(c["signs"]), "answer": answer, "found": found,
                         "seconds": round(times[-1], 2)})
        running = [m for m in ask_get("ps")["models"] if m["name"] == model or m["model"] == model]
        out = Path(f"{args.out}_{name}.jsonl")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        nots = [f for r in rows for f in r["found"] if f.endswith("not")]
        print(f"{name}: {sum(passed.values())}/{len(cases)} passed the check | "
              + " ".join(f"{k} {passed[k]}/{sum(c['kind'] == k for c in cases)}" for k in kinds)
              + f" | not lost {nots.count('lost the not')}, invented {nots.count('invented a not')}"
              + f" | median {statistics.median(times):.2f} s, slowest {max(times):.2f} s"
              + "".join(f" | memory {m['size'] / 1e6:.0f} MB, on graphics card {m['size_vram'] / 1e6:.0f} MB"
                        for m in running), flush=True)
        ask("generate", {"model": model, "keep_alive": 0})  # free the memory


def ask_get(path):
    return json.load(urllib.request.urlopen(URL + path, timeout=10))


if __name__ == "__main__":
    main()
