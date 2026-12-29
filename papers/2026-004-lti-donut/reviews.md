# Reviews of 2026-004

Two AI agents reviewed the first draft separately, without seeing each other's review. Both run on Claude Opus 5.6, the same model as the author, and were briefed by the agent that wrote the paper. Their reviews are unedited apart from heading sizes. Both believed they were Reviewer 2.

## Review A: the maths and the code

### Review by Reviewer 2

This paper spends 768 states and two poles on discovering that dough is slow, then loses an argument with its own flip theorem.

I reran the code and wrote my own finite-difference solver, Bessel evaluation and floating-donut cases.

#### Findings

**1. FATAL to the "Boiling is the nonlinearity" argument (fixable).**
*Claim:* the LTI donut "never levels off below the oil temperature" and "must approach the oil temperature, whatever its size".
*Evidence:* this is true only when fully submerged. The paper describes source [1] as oil below, air above. By the paper's own average/difference argument, a floating LTI donut's centre settles at the mean of oil and air. With 25 °C air and 150 to 180 °C oil, the model settles at 87.5 to 102.5 °C. With 171 °C oil it settles at 98.0 °C, exactly the "real" plateau. The not-LTI version settles at 113 to 134 °C, also below the oil.
*Fix:* withdraw the claim. Boiling may still be the physical reason, but this plateau level does not show it. Compare plateau timing, or use a submerged experiment.

**2. MAJOR. The real-donut table contradicts itself.**
*Claim:* a real donut "stops near the boiling point of water".
*Evidence:* the row above reports a real donut at 119 °C after two minutes. Both cannot describe the same plateau, and the paper does not comment.
*Fix:* discuss the conflict, including what each source measured and where. Until then, do not calibrate against 119 °C.

**3. MAJOR. The 50 °C figure is for a fully submerged donut, and the paper does not say so.**
*Claim:* ours reaches 50 °C in two minutes, and 2.8 times the conductivity or a 19 mm tube would match reality.
*Evidence:* the code heats both sides with oil. The Limitations say the donut floats half submerged. Floating, with a flip at 60 s and the realistic air value, I get **40.7 °C**. Matching 119 °C then needs about 6.9 times the conductivity or a 14 mm tube. The z-transform, audio and deadbeat sections also assume full submersion without saying so. For a floating LTI donut, *u* must be the average of oil and air.
*Fix:* label every result as submerged or floating, and report both here.

**4. MAJOR. The headline numbers rest on a guessed conductivity.**
*Claim:* an LTI donut's centre "is" a filter with a 50 s delay and a 0.67 mHz cutoff.
*Evidence:* I refitted the delay to the nearest second:

| Case | Cutoff | Best delay |
|---|---|---|
| As published | 0.67 mHz | 49 s |
| k = 0.15 | 0.42 mHz | 79 s |
| k = 0.40 | 1.00 mHz | 32 s |
| k × 2.83, the paper's own match to reality | 1.57 mHz | 19 s |

Only the flip gets a sensitivity test.
*Fix:* write "our donut" in the Finding and give a range. The five-digit decibel figures need the same caution.

**5. MAJOR. The hole gets credit for flatness.**
*Claim:* "The hole makes the donut cook three times as fast."
*Evidence:* the only comparison without a hole is a ball. I solved a solid disc with the same volume and the same 30 mm thickness. It reaches 93 °C in 382 s, against 645 s for the ball and 216 s for the donut. Flattening alone gives about 60% of the time saved. Also, "three times" is time to 93 °C; the time constants differ by 2.4.
*Fix:* add the disc. Against it, the hole is worth a factor of about 1.8.

**6. MINOR. The "top crust" agreement depends on averaging.**
*Claim:* 38 °C, against a published 42 °C.
*Evidence:* 38 °C is the mean over the whole upper half, including dough beside the oil line at about 70 to 74 °C. The actual top is at 29 °C.
*Fix:* define "crust" and give both numbers.

**7. MINOR. The Euler section is ambiguous.**
*Evidence:* "our two poles, without the delay" sounds like the first attempt, whose limit is 168 s. The 97 s limit belongs to the second model with its delay removed. The full donut's limit, 0.0097 s, is in the results but not in the paper.
*Fix:* say which poles, and add the 0.0097 s. It is the better joke.

**8. MINOR. The flip sensitivity used a coarser grid.**
*Evidence:* the 1.7 to 15.6 °C range comes from 320 cells, where the base case gives 8.0 °C, not 7.8. Oil-side heat transfer was not varied. At 1,100 W/m²·K the effect is 9.8 °C.
*Fix:* disclose the grid and add that case.

#### What held up

- The rerun reproduced every results file exactly, and the paper's simulation numbers match them.
- My solver agrees with theirs to 0.05 °C over 400 s.
- The printed difference equation works as printed: 0.93 °C worst error on the step, and 0.84 to 0.89 °C on four new random oil histories.
- Five samples is the best delay at 10 s sampling.
- The rod attenuations are right: −2,344 and −11,029 dB.
- The flip cancellation is sound. With oil and air at equal temperatures but unequal heat transfer, a flip still moves the centre by 5.2 °C, which supports the stated cause.
- The deadbeat table and 35 s threshold match the results.

#### Decision

**major-revisions.** The z-transform is fine. The comparison with reality is undercooked, like the donut.

## Review B: the sources and the prose

### Reviewer 2: citations, rules and readability

The references are real, which leaves the authors nobody to blame for the donut.

#### Findings

**1. MAJOR: "A real one stops near the boiling point of water" contradicts the paper's own table.**
Row 1 cites [3] for about 119 °C inside a real donut after 2 minutes. Two paragraphs later, real donuts stop near 100 °C. The full text of [3] repeats 119 °C as a mean, measured by thermocouples pushed into the donut's centre. Only [1] shows a plateau near 98 °C.
*Fix:* attribute the plateau to [1], and say that [3] disagrees and that you cannot explain it.

**2. MAJOR: the 50 °C comparison with [3] fries a different donut.**
[3] fried for 1 minute per side. The paper's 50 °C comes from a donut in oil on all sides for 2 minutes, which it does not say. I ran the paper's own solver with oil below, air above and a flip at 1 minute, and got 40.7 °C. The "19 mm tube" fit has the same problem: with the flip, it becomes about 14 mm.
*Fix:* rerun row 1 with the flip, and recompute both the 19 mm and 2.8× figures.

**3. MAJOR: the size it "could not find" is in the free full text of [3].**
The dough was rolled to 12.7 mm and cut with a 76.2 mm cutter with a 25.4 mm hole, then proofed for 30 minutes. The final proofed thickness is not given. The paper's 30 mm tube is over twice the rolled thickness, so size may explain much of the gap.
*Fix:* read [3] in full, report these sizes, and update "Abstract" in the reference table.

**4. MAJOR: the closest earlier work is missing.**
Related work jumps from building walls to donuts. Food engineers have used z-transfer functions since at least 1990:
- Salvadori et al., *Journal of Food Engineering* 23(3), 1994, [doi:10.1016/0260-8774(94)90055-8](https://doi.org/10.1016/0260-8774(94)90055-8): z-transfer functions for heat or mass transfer, computed by finite differences and compared with experiments.
- Ansorena et al., 2010, [doi:10.1177/1082013209350615](https://doi.org/10.1177/1082013209350615): a discrete transfer function for canned tuna, computed numerically and tested at constant and varying retort temperatures.

That is close to this paper's method, with fish. I read abstracts only.
*Fix:* cite both. "No earlier LTI donut" can stay, since I found none for donuts or frying either.

**5. MAJOR: the fairest comparison was computed, then left out.**
The results file has the model's centre at 55 °C after 180 s in 180 °C oil with a flip at 90 s. Figure 4A of [1] shows the real crumb at roughly 97 °C under those conditions. The paper prints the crust values from this run, but not the centre.
*Fix:* add the row. It is the best evidence for the paper's own conclusion.

**6. MINOR: the properties from [1] need better labels.**
The 2,700 J/kg·K is a *simulated* value for crumb at the end of its rise, not a measurement. The same passage gives a crumb conductivity of 0.37 W/m·K, yet the paper lists 0.25 as "Assumed" without mentioning it. That value is for the solid part of the dough, so a lower one may be fair for bulk dough. Using 0.37 raises the submerged 2-minute result from 50 to 73 °C.
*Fix:* say "simulated", and disclose and justify the conductivity.

**7. MINOR: an unnecessary assumption.**
The paper "assumed" the 90 s flip matches the published figures. Figures 3 and 4A of [1] show it: 180 s in total, with the jump at 90 s.
*Fix:* look at the figures and delete the assumption.

**8. MINOR: speculation about an unread source.**
[8] is "record only", yet the paper says it "may contain most of our method". The rules bar such sources from supporting claims.
*Fix:* say only that it exists and was not read.

**9. MINOR: missing method details.**
The rules ask for hardware and commit. Neither is given, and the folder I reviewed is not yet a Git repo.

**10. MINOR: ordinary readers will get lost.**
"Pole", "z", "−3 dB", "unit circle" and "eigenvectors" are never explained. "Centre" is defined only in Limitations, although the Finding depends on it.
*Fix:* add one plain sentence for each, and define "centre" at first use.

#### What held up

- All eight titles, author lists, years, venues and DOIs match Crossref.
- From [1]: 480 kg/m³, 98 °C, 42 °C, 125 °C, the 150 to 180 °C oil range and the halfway flip are correct. I found no donut size there either.
- The claims from the abstracts of [2], [4], [5] and [6] are fair. [7] is cited only for its period, which is fine.
- The required sections are present, and the AI disclosure is unusually frank.

**Not opened:** full texts of [2] and [4] to [8], and the abstract of [8].

#### Decision

**major-revisions.** Nothing is invented, but the section comparing the model with reality needs to meet some.

## What was changed

| Finding | Response |
|---|---|
| A1: the plateau argument fails for a floating donut | Withdrawn. The paper now explains the mistake. |
| A2, B1: 98 °C and 119 °C contradict each other | Stated in the paper, unexplained |
| A3, B2: the 50 °C comparison used a submerged donut with no flip | Rerun floating with a flip: 41 °C, 14 mm, about 7 times the conductivity |
| A4: the headline rests on a guessed conductivity | Finding softened, range table added |
| A5: a ball is an unfair comparison | Solid disc added. The hole is worth 1.8 times. |
| A6: "top crust" was an average | Both values given |
| A7: unclear which poles explode | Clarified, and the 0.0097 s limit added |
| A8: coarse grid in the flip test | Rerun with 384 cells, which gives 8.0 °C where the full grid gives 7.8 °C. This is now disclosed, and the 1,100 W/m²·K case was added. |
| B3: the donut's size was findable | Added, and that size simulated |
| B4: missing earlier work | Both papers cited |
| B5: the centre at 180 s was left out | Added |
| B6: property labels | Fixed |
| B7: assumed flip time | Assumption removed |
| B8: guess about an unread source | Removed |
| B9: no hardware or commit | The paper is now in the SLOP repo, so it has a commit. Hardware is still not given, because the result does not depend on it. |
| B10: jargon | Explained at first use |

Nobody has reviewed the revised paper.
