"""Test set for the language model that handles signs without a template (Goal 2).

tests/lm_cases.jsonl has one case per line:
    signs   the signs in order, all from the 134-word vocabulary
    kind    time, place, request, problem, people, two (two thoughts), not (negation), unclear, example; in "counter" the place:
            desk, health, shop, travel, talk
    split   "example" cases may be shown to a model in its prompt; "test" cases are scored;
            "counter" cases are a second set, written by situation after the templates
    good    acceptable sentences (not the only ones); none for "unclear", where the right answer is "?"
    must    patterns that all have to be in the sentence (the meaning that may not be lost)
    wrong   fluent sentences that change the meaning; the check has to refuse them

check() is a first filter, not a judge: it finds lost words and lost or invented negation, but a sentence that
passes can still be odd or add something. The sentences a model passes with still need to be read by a person.

    python tools/lm_cases.py            checks the test set itself and counts the cases
"""
import collections
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
from sentence_builder import sentence_for  # noqa: E402

NEGATION = re.compile(r"\b(not|no|never|none|nothing|cannot|without)\b|n['\u2019]t\b", re.I)
NOT_SIGNS = {"not", "no", "dontknow"}


def load(split="test"):
    lines = (REPO / "tests" / "lm_cases.jsonl").read_text("utf-8").splitlines()
    return [c for c in map(json.loads, lines) if split in (None, c["split"])]


def check(case, sentence):
    """What is wrong with the sentence, as a list; empty = nothing found."""
    text = sentence.strip().replace("\u2019", "'")
    if case["kind"] == "unclear":
        return [] if text == "?" else ["invented a meaning"]
    if text in ("", "?"):
        return ["no answer"]
    found = [f"lost: {p}" for p in case["must"] if not re.search(rf"(?<!\w)(?:{p})(?!\w)", text, re.I)]
    negated = bool(NEGATION.search(text))
    if negated != bool(NOT_SIGNS & set(case["signs"])):
        found.append("invented a not" if negated else "lost the not")
    return found


def main():
    cases = load(None)
    kinds = collections.Counter((c["split"], c["kind"]) for c in cases)
    for (split, kind), n in sorted(kinds.items()):
        print(f"{split:8} {kind:8} {n}")
    covered = [c for c in cases if sentence_for(c["signs"])[1] == "template"]
    print(f"{len(load())} test, {len(load('counter'))} counter and {len(load('example'))} example cases; "
          f"{len(covered)} now have a template" + "; without one:" + "".join(
              f"\n    {' '.join(c['signs'])}" for c in cases if c not in covered and c["kind"] != "unclear"))
    for name in ("blind_sequences.txt", "blind_sequences_2.txt", "blind_sequences_3.txt"):
        lines = (REPO / "tests" / name).read_text("utf-8").splitlines()
        blind = [x.split(" | ")[0].split() for x in lines if x[0] != "#"]
        print(f"{name}: {sum(sentence_for(w)[1] == 'template' for w in blind)} of {len(blind)} have a template")


if __name__ == "__main__":
    main()
