# Data for 2026-002

| Folder or file | What it is |
|---|---|
| `pilot/` | Experiment 1: spec, reference (`oracle.py`), three versions, tests, and the reader quiz with all answers |
| `evolution/` | Experiment 2: change requests and reference (`tools/`), per-change log (`tools/log.csv`), every version after every change (`snapshots/`, A = tuned, B = tangled), agents' final reports |
| `big/` | Experiment 3: generator, questions, answer keys, readers' answers and viewing logs, scores (`results/stage2.json`) |
| `retime.py`, `.c`, `.csv`, `.json` | The timings in the paper, with every run |
| `factors.py`, `.csv`, `.json` | Speed with one kind of unusual line added at a time |
| `sweep.py`, `.csv`, `.json` | Speed on the original generator's mixed faults. Malformed share = `bad` / `lines` in each summary |
| `retime_run1*` | The earlier, noisier attempt |

- Large generated files are not included. `pilot/lab.py` rebuilds the speed test input, `evolution/tools/prep.py` the hidden tests, and `big/build.py` the generated programs (`13 45` is small, `3 8800` is large).
- `evolution/tools/speed.csv` and the older write-up used the median of each launch's *best* time. The paper uses the new timings instead.
- File paths were edited for publication, and the edited copies of `step.py` and `final.py` have not been rerun.
- Full agent transcripts are withheld for privacy. Final answers and reports from Experiments 1 and 2 are included, with file paths replaced.
