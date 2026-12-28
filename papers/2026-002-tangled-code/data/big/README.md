# Big test tools
- `build.py SEED CHANNELS` emits all forms into out/, compiles them and fuzzes them against the reference.
- `questions.py SEED CHANNELS` writes QUESTIONS.md and the private key.json.
- `pack.py SEED CHANNELS FORM READER` makes readers/READER with the viewer, zipped source and questions.
- `score.py SEED CHANNELS FORM READER_DIR` grades answers.txt and reports the slice actually read.
- `fair.py` checks how much source the questions need. `mutate.py` measures fuzz sensitivity (needs s1_n30 built).
- `graph.py` is the rule web and reference; `emit_org.py` and `emit_tan.py` write the C; `view.py` is the reader's viewer.
Programs in use: S = 13 45, M = 2 450, L = 3 8800.
