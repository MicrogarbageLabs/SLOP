# Big test: a tangle too large to read

Status: stage 0 built and checked 2026-12-28 (tools in big/). No readers have run. Predictions and thresholds
below are to be frozen before the first reader starts.

## Question
When no reader can hold the whole program, can an AI still (a) say what it does and (b) change it safely?
Is the obstacle the size, the missing names, or the entanglement?

## Core idea
A reader does not need the whole program, only the part that affects the question: its *slice*.
In organized code the slice should stay small as the program grows. In a tangle it may approach the
whole program. If so, the lens fails when the slice, not the program, exceeds what the reader can hold.

## The program
A seeded generator makes a random rule graph: an event processor with numbered channels, thresholds,
latches, counters, timers, resets and rules that act on other rules. Because it is random, a reader
cannot guess behaviour from domain knowledge. A small Python interpreter runs the graph and is the
reference for all answers and tests.

Two back ends emit C from the same graph:
- **Organized**: one module per subsystem, descriptive names, comments, explicit state.
- **Tangled**: the tricks seen in the AI-written tangle, applied mechanically: state packed into spare
  bits and unused fields, flags encoded as thresholds or offsets, dummy records in place of branches,
  fused and duplicated paths, related constants stored in different places, no names or comments.

A third form, **names stripped**, is the organized program with opaque names and no comments. It
separates loss of names from loss of structure.

Input and output use numbers only, identical in all forms, so labels cannot leak meaning.

## Sizes (as built)
| Size | Seed, channels | Tangled | Names stripped | Organized |
|---|---|---|---|---|
| S | 13, 45 | 10 K tokens | 17 K | 36 K |
| M | 2, 450 | 100 K | 172 K | 354 K |
| L | 3, 8800 | 2.04 M | 3.38 M | 6.87 M |

Tokens are estimated at 2.5 characters each. The reader model (Opus 5.6) has a documented 1 M token window,
so every form of L is at least twice that. All forms of one size are the same program, so the organized
form is the larger text. At M the whole tangle fits the reading budget and the organized form does not.

## Reading budget
Source is served only through a viewer script with search, line ranges and a log. Every reader gets the
same budget of 150 K tokens of source, so at size L reading everything is impossible by construction.
Readers told to use only the viewer are audited against its log.

Two reader modes:
- **Static**: view and search only.
- **Probing**: may also run the program on inputs it invents. This tests whether experiments can replace
  reading, as with a biological system.

## Tasks
1. **Questions**, 12 per program, answers computed by the reference:
   - 6 predictions: the exact line printed after a list of events, two each at dependency distance 1, 3
     and 6, with unrelated channels mixed in as distractors.
   - 3 upstream traces: every channel that can affect a given one, at distance 1, 3 and 5.
   - 3 direct downstream links: every channel that reads or is cleared by a given one.
   Traces were added because a prediction names the relevant channels among its events, so it does not
   test finding them. Each needs a confidence from 0 to 100.
2. **Changes**, 6 per program at size L, each by a fresh agent, starting from the same original source.
   Half touch one rule, half alter something that several rules share. Agents see weak public tests
   that miss about half of the affected behaviour. Hidden tests measure what slips through.

## Stage 0 results
- Organized, stripped and tangled forms match the reference on 1000 fuzz cases at S and M and 2934 at L.
  At L, 8786 of 8800 channels were exercised.
- Sensitivity: 49 of 60 single-number faults planted in a 30-channel tangle were caught. Most survivors
  were off-by-one limits or unreachable bounds; not every one was explained. So a rare difference
  between forms remains possible. Predicted answers were also checked in all three compiled forms.
- The first generator produced dead logic (about a fifth of all units). It is now removed.
- Budget fairness at L: the lines holding the needed channels come to 19 K tokens tangled, 21 K stripped
  and 43 K organized; with every distractor 39 K, 41 K and 87 K. All are under 150 K.
- Viewer, budget refusal and scorer pass a self-test (perfect sheet 12/12, wrong sheet 0/12).
- Not built yet: public and hidden tests for the change tasks (stage 4).

## A choice that affects the outcome
The tangle uses literal state indices, so searching for `a[1234]` finds every use of a cell. If indices
were relative to a base that differs per function, search would fail and the static reader would almost
certainly lose, making the result true by construction. Literal indices give the lens a fair chance.
The harder version is a possible later arm.

## Measures
- Answers correct, by size, form and dependency distance.
- Calibration: how often answers given with 90+ confidence are wrong.
- Source tokens viewed, and the share of the true slice that was viewed.
- Changes: hidden failures, split into "new behaviour wrong" and "something else silently broken".

## Predictions
1. Organized: accuracy barely falls from S to L.
2. Tangled, static: accuracy falls sharply at L, mostly at distances 3 and 6.
3. Names stripped lands nearer to organized than to tangled.
4. Probing recovers part of the loss on questions, much less on changes.
5. The tangle's worst failure is silent breakage, not failed builds.

**What would support the lens idea:** at L, tangled is within 10 percentage points of organized on
questions, and has no more than one extra silently broken change out of 6.
**What would count against it:** a gap of 30 points or more, or confident wrong answers at twice the
organized rate. Anything between is inconclusive with this few runs.

## Stages, with a stop after each
| Stage | Work | Agent runs |
|---|---|---|
| 0 | Generator, reference, viewer. All forms must match the reference on 1000 fuzz inputs. | 0 |
| 1 | Realism check: 2 readers compare a size S generated tangle with the AI-written one. | 2 |
| 2 | Questions at S and L, organized and tangled, static, 3 readers each | 12 |
| 3 | Names stripped at L (3), probing at L for organized and tangled (6), size M (6) | 15 |
| 4 | Changes at L, organized and tangled, 6 each | 12 |

Rough cost: earlier agents reported about 80-90 K tokens each on a small program. With a 150 K reading
budget, expect about 100-250 K each, so about 1.5-3 M for stage 2 and 4-10 M for all stages.

## Known weaknesses
- **A generated tangle is not an evolved one.** It may be more regular, so a reader could learn its
  patterns. Stage 1 checks this only roughly. The follow-up is a tangle grown by agents over many changes.
- Three readers per cell shows large effects only. Readers share one program per cell, so the finding
  may be about that program. A second seed is the first thing to add.
- All readers are one model family.
- Speed is not measured. Mechanical tangling is not optimization.

## Later
- **Cached lens**: one agent spends a large budget writing a map of the tangle, and later readers get the
  map plus the small budget. If that restores accuracy, the map becomes the real source code.
