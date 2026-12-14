# Source-checked reports

A small offline proof of how an audit report can refuse to publish a claim when its citation does not support it. Everything is fictional. There are no customer documents, identifiers, screenshots, secrets, or production code.

## Run it

Python 3.10+; no dependencies or API keys.

```sh
python3 evaluate.py --split development
python3 evaluate.py
python3 evaluate.py --replay
python3 -m unittest -v
```

Open [demo.html](demo.html) in a browser for a two-minute walkthrough. Press **Start** to play, **Pause** to inspect, or **Next** to skip ahead. Alternatively, follow [the timed terminal walkthrough](DEMO.md).

## What it demonstrates

The input is a staged draft report line. The baseline accepts the first listed citation. The checked path resolves the reference in a separate fictional document corpus and requires one citation whose subject and exact excerpt match the draft claim. Otherwise it abstains instead of publishing the line. Exact matching rejects paraphrases; it does not establish truth or perform semantic verification.

One case gives the baseline a real reference with identical text about a different synthetic record. The baseline prints a plausible but wrongly cited line. The checked path rejects it. The replay demonstrates another failure: a draft with no citation abstains. After its existing synthetic source enters the replay input, the checked path emits the line with that citation. The demo does not simulate an actual retrieval service.

## Results

| Synthetic split | Claims | Correct among emitted: baseline → checked | Correct abstentions: baseline → checked | Supported acceptance: baseline → checked |
| --- | ---: | ---: | ---: | ---: |
| Development | 24 | 6/18 → 6/6 | 6/18 → 18/18 | 6/6 → 6/6 |
| Original held-out | 16 | 4/12 → 4/4 | 4/12 → 12/12 | 4/4 → 4/4 |
| Challenge | 8 | 4/6 → 4/4 | 2/4 → 4/4 | 4/4 → 4/4 |

The labels and original development/held-out split are carried forward from the first synthetic proof. The development and held-out sets share templates. The upgraded checker was verified against known fixture labels: the old held-out set is not a blind or independent evaluation of this revision. The small challenge set includes different layouts plus an explicit wrong-subject reference. Nothing here estimates accuracy on real documents.

Each timing measures a whole in-memory evaluation batch, excluding I/O and console output. On one Mac run, after 100 warmups and 2,000 timed batches per split, held-out p95 was **1.25 μs baseline and 2.46 μs checked for 16 claims**. Rerunning reports local measurements; these figures are not application or model latency. **Provider cost: $0 per run** because no provider is called; compute and model costs were not measured.

[The GitHub workflow](.github/workflows/evidence.yml) runs the same regression tests, evaluation and replay on push and pull request once hosted. The commands were verified locally; no hosted CI run has been claimed.
