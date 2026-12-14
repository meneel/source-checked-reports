#!/usr/bin/env python3
"""Offline proof: check a staged report draft against fictional source documents."""
import argparse
import json
import math
from pathlib import Path
from time import perf_counter_ns

FIXTURES = Path(__file__).with_name("fixtures")
SPLITS = ("development", "held-out", "challenge")


def load(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


def baseline(row, _documents):
    return row["citations"][0] if row["citations"] else None


def checked(row, documents):
    # shortcut: one exact excerpt for one subject; paraphrases and multiple sources need a different verifier.
    if len(row["citations"]) != 1:
        return None
    reference = row["citations"][0]
    source = documents.get(reference)
    if source and source["subject"] == row["id"] and source["excerpt"] == row["claim"]:
        return reference
    return None


def score(rows, documents, method):
    emitted = correct = should_answer = abstained = should_abstain = 0
    for row in rows:
        choice = method(row, documents)
        if row["expected"] == "answer":
            should_answer += 1
            # Gold cases carry exactly one fixture-author-approved source reference.
            correct += choice is not None and row["citations"] == [choice]
        else:
            should_abstain += 1
            abstained += choice is None
        emitted += choice is not None
    return correct, emitted, correct, should_answer, abstained, should_abstain


def evidence_line(row, documents, method):
    citation = method(row, documents)
    return f'{row["claim"]} [{citation}]' if citation else "Abstain: no single supporting citation."


def replay(documents):
    wrong = next(row for row in load("challenge") if row["category"] == "wrong_subject")
    missing = next(row for row in load("held-out") if row["category"] == "missing")
    recovered = dict(missing, citations=[f'DOC-{missing["id"]}-1'])
    return {
        "wrong_source_baseline": evidence_line(wrong, documents, baseline),
        "wrong_source_checked": evidence_line(wrong, documents, checked),
        "initial": evidence_line(missing, documents, checked),
        "after_replay": evidence_line(recovered, documents, checked),
    }


def benchmark(rows, documents, method):
    # One duration per full in-memory evaluation run, excluding file I/O and console output.
    def run():
        for row in rows:
            method(row, documents)

    for _ in range(100):
        run()
    samples = []
    for _ in range(2000):
        start = perf_counter_ns()
        run()
        samples.append(perf_counter_ns() - start)
    samples.sort()
    return samples[math.ceil(.95 * len(samples)) - 1] / 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="all", choices=(*SPLITS, "all"))
    parser.add_argument("--replay", action="store_true", help="show the wrong-source and staged retry examples")
    args = parser.parse_args()
    documents = load("documents")
    if args.replay:
        for label, output in replay(documents).items():
            print(f"{label}: {output}")
        return
    for split in SPLITS if args.split == "all" else (args.split,):
        rows = load(split)
        print(f"{split.upper()} ({len(rows)} claims)")
        for method in (baseline, checked):
            a, b, c, d, e, f = score(rows, documents, method)
            print(f"  {method.__name__:8} correct citations: {a}/{b} emitted; supported claims accepted: {c}/{d}; correct abstentions: {e}/{f}")
            print(f"  {method.__name__:8} local p95: {benchmark(rows, documents, method):.2f} µs / {len(rows)}-claim batch")
    print("Provider cost: $0/run offline (no provider calls); model cost not measured.")


if __name__ == "__main__":
    main()
