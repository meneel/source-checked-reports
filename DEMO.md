# Two-minute walkthrough

- **0:00–0:18 — The decision.** An audit draft is only useful if a reader can check its source. This demo deals with the pre-publication decision, not report generation itself. The data is fictional and offline.
- **0:18–0:40 — Failure.** Run `python3 evaluate.py --replay`. The first line cites a source that says “The box contains 8 units,” but the source is about another box.
- **0:40–1:03 — Fix.** Open `evaluate.py` and show `checked`. It resolves the reference in a separate corpus and checks both the subject and exact excerpt. Missing, ambiguous and mismatched evidence abstains. This deliberately does not judge paraphrases.
- **1:03–1:28 — Before and after.** Run `python3 evaluate.py` and read the held-out numbers: 4/12 → 4/4 correct among emitted citations; 4/12 → 12/12 correct abstentions; 4/4 supported claims accepted in both. The splits use artificial data, and the held-out labels were not blind for this revision.
- **1:28–1:45 — Replay.** In the replay output, the missing citation abstains at first. After the existing synthetic source enters the replay input, the check allows the line with that citation.
- **1:45–2:00 — Operational checks.** Run `python3 -m unittest -v`. All four tests are wired into the GitHub workflow. The measured p95 is local in-memory batch time only; provider spend is $0 with no model called.
