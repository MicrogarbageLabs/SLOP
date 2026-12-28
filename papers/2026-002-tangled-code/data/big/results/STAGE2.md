# Stage 2: can a reader answer questions about a tangle twice its context window?
Run 2026-12-28. 12 readers, 12 questions each, view and search only, 150 K reading budget.
Raw data: stage2.json, assignment.json, deskNN/. Frozen design: design_frozen.md.

| Size, form | Correct | Source viewed | Output tokens | Tool calls | API value per reader |
|---|---|---|---|---|---|
| S organized | 36/36 | 39 K | 6 K | 11 | $0.78 |
| S tangled | 36/36 | 10 K | 17 K | 6 | $0.87 |
| L organized (6.87 M tokens) | 36/36 | 54 K | 12 K | 22 | $1.33 |
| L tangled (2.04 M tokens) | 33/36 | 74 K | 33 K | 44 | $2.97 |

At L the tangle took about 7.1 minutes per reader against 2.9.

## Against the frozen thresholds
- Accuracy gap at L: 8.3 points. That is inside the "supports" limit of 10. The other half of that
  condition, silent breakage in changes, is untested until stage 4.
- Confident wrong answers (90+): 1 tangled, 0 organized. By the letter this trips "twice the organized
  rate", but any single error would, because the baseline is zero. The rule was badly written. Treat as open.
- Prediction 1 (organized holds from S to L): held. Prediction 2 (tangle falls sharply at L): wrong.

## The three errors
All came from one reader (desk11), all in predictions: one at distance 3, both at distance 6. All 18
tracing answers at L tangled were exact, and every reader viewed the whole slice. Swapping the two arms of
one "pick A or B" expression in each question reproduces each wrong answer. Swapping them all does not, so
if that is the cause it was an occasional slip. So the misses fit misreading, not failing to find the code.

## Limits
- The generated tangle is regular and searchable (stage 1), so this does not cover AI-written tangle.
- The program was too big to hold, but the slices were not: 1 to 13 channels per question, about 19 K
  tokens for all 12. The design's real worry, a slice too big to hold, was NOT tested.
- Readers were not blind. The app copied the user's earlier messages to every agent, so they knew the
  topic. They were not shown answers, thresholds or this design in that text.
- One program per size, three readers per cell, one model. 33/36 against 36/36 may be chance.

## Audit
No reader compiled or ran the program, opened the zip, or used a tool other than Bash. Minor slips: most
piped a viewer listing through head, one each used grep -v or cut on viewer output, and desk11 used shell
arithmetic to compute table line numbers. None of these reveals answers. The budget was still charged.

Cost of all 14 agents: about $19 at API prices (25.7 M tokens logged, 23.5 M of them cache re-reads).
