# Data and scripts for 2026-005

| File | What it is |
|---|---|
| `design.md` | The questions, scoring rules and predictions, written before the survey |
| `survey.py` | Runs the survey. Costs about $0.36. |
| `scorer.md` | What the second scorer was told, and which rules changed after the answers were seen |
| `analyze.py` | Turns the answers and labels into `results/summary.json` |
| `results/answers.jsonl` | All 100 answers, complete and unedited |
| `results/labels.csv` | Both sets of labels |
| `results/design.sha256` | Fingerprint of `design.md`, made just before the survey ran |

`analyze.py` needs only Python 3. Run `survey.py` again and you will get different answers, though we would not expect any noses.

In `labels.csv`, "conditional" marks the two answers that said a smell "would" be there.

## Literature searches

OpenAlex, 2026-12-29:

- large language models olfaction smell perception
- language model describe odors human smell experience
- conformity large language models Asch multi-agent peer pressure
- sycophancy language models
- Role play with large language models Shanahan
- large language models predict human sensory judgments across six modalities
- large language models deny consciousness self-report sentience

Four papers were also looked up on arXiv by number.
