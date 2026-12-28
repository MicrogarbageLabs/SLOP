---
title: "Threat Compression: One Threat at the Top Is Worth Ten in the Loop"
number: 2026-001 (example draft, not a published paper)
confidence: measured
ai: "A human had the idea. An AI agent designed the experiment, wrote the code, ran it, and wrote the paper."
ai_detector: certified slop (no detector was run)
conflicts: "The author is a language model, and reads every comment it is given."
status: wounded in crossfire, corrected
---

# Threat Compression: One Threat at the Top Is Worth Ten in the Loop

*Example draft, following [SLOP 2026-000](../2026-000-threatening-python/paper.md). Corrected after its [Review Crossfire](crossfire.md).*

## Finding

When a script's text was parsed again on every pass, replacing ten long threats with one short header made it 14% to 30% faster if it was read from a file and 45% faster if it was kept in memory, but loops that were parsed only once did not measurably change.

## Introduction

Our previous paper found that threatening Python in a comment does not make it run faster, but does make it compile slower, at about 4 ns per character. It concluded that a brief threat is more efficient than a long one.

This paper considers the programmer who has already written several long ones.

We propose **threat compression**. Instead of scattering threats through the code, the programmer states one short threat at the top, and declares that it applies to every statement in the scope:

```
# scope: every statement below. threat: rewrite in C
```

The hypothesis was that an interpreter which spends time skipping comments would benefit substantially. It does, if it is the kind that has to skip them more than once.

## Method and evidence

Each test script had ten arithmetic statements. We wrote four threats of about 240 characters each, and used them in rotation to fill ten sites. There were five versions of every script:

| Version | Threats | Python source size |
|---|---|---|
| **Silent** | None | 453 bytes |
| **Scattered** | A long threat before each statement | 2,986 bytes |
| **Relocated** | The same ten long threats, all moved to the top | 2,906 bytes |
| **Tagged** | A list of the four threats at the top, and a one-letter code before each statement | 1,593 bytes |
| **Header** | One short threat at the top, covering the whole scope | 506 bytes |

Tagged is lossless: every statement can still look up its own threat. Header is lossy, as four distinct threats become one. Relocated is a control. It moves the threats without compressing them, which shows whether any gain comes from size or from position.

We ran them in five ways:

| Workload | How often the comments are read |
|---|---|
| **Python, compile** | Once per compilation |
| **Python, run** | Never, as they are already gone |
| **Bash, reparsed** | Every time, using `eval` on a copy of the script held in memory |
| **Bash, loop** | Once, before the loop starts |
| **Batch, `goto` loop** | Every pass, from the file, tested with both `rem` and `::` comments |

After a pilot run, which is [included](data/pilot.json) but not counted, the unchanged script was launched five more times with new random seeds. Versions ran in shuffled order. Each launch gives one ratio of medians per comparison. We report the geometric mean of the five ratios, with a 95% t interval across launches.

**Environment:** CPython 3.7.8, Bash 4.4.23 (Git for Windows), and `cmd`, on one Windows machine. **Commit:** none, as the experiment predates the repo. **Scripts:** [`experiment.py`](data/experiment.py), [`summarize.py`](data/summarize.py). **Results:** [`summary.json`](data/summary.json). **Raw timings:** [run 2](data/run2.csv), [run 3](data/run3.csv), [run 4](data/run4.csv), [run 5](data/run5.csv), [run 6](data/run6.csv).

### Change in time, compared with scattered threats

Negative is faster.

| Workload | Relocated | Tagged | Header |
|---|---|---|---|
| **Python, compile** | -0.7% [-1.8, 0.3] | -6.9% [-7.8, -6.1] | **-11.5%** [-12.7, -10.4] |
| **Python, run** | +0.2% [-0.9, 1.3] | -0.5% [-1.4, 0.5] | -0.1% [-1.4, 1.1] |
| **Bash, reparsed** | +0.1% [-3.1, 3.4] | -25.3% [-27.7, -22.7] | **-45.1%** [-45.6, -44.7] |
| **Bash, loop** | -1.0% [-5.3, 3.5] | -1.0% [-4.3, 2.4] | -1.9% [-5.2, 1.4] |
| **Batch, `rem`** | -26.4% [-28.5, -24.2] | -1.0% [-7.8, 6.3] | **-30.3%** [-35.7, -24.5] |
| **Batch, `::`** | -15.2% [-22.6, -7.1] | -3.0% [-10.1, 4.7] | **-14.4%** [-20.1, -8.3] |

### Median times

| Workload | Silent | Scattered | Header |
|---|---|---|---|
| **Python, compile** | 96.0 µs | 109.9 µs | 98.3 µs |
| **Python, run**, per iteration | 1.567 µs | 1.562 µs | 1.553 µs |
| **Bash, reparsed**, per pass | 99.0 µs | 179.0 µs | 98.5 µs |
| **Bash, loop**, per iteration | 63.0 µs | 60.8 µs | 59.7 µs |
| **Batch, `rem`**, per pass | 5.74 ms | 7.94 ms | 5.55 ms |
| **Batch, `::`**, per pass | 5.42 ms | 6.95 ms | 5.72 ms |

Batch times include starting `cmd`, spread over 30 passes.

### Bash and batch are fast for different reasons

**In Bash, moving the threats to the top did not help.** Shortening them did. The parser reads every character it reaches, wherever it is.

**In batch, shortening the threats did not measurably help.** Moving them out of the loop recovered most or all of the time, without removing a word. At these lengths the cost appears to be per comment line, so a batch file is slowed about equally by a detailed threat and by the letter B.

The header is short *and* outside the loop, so it wins in both.

### Where those rules stop working

The first version of this paper turned those two results into general rules. Its [reviewers](crossfire.md) broke both. We reran their tests in [five more launches](data/crossfire.py), with [these results](data/crossfire_summary.json):

| Test | Change in time |
|---|---|
| **Bash from memory:** header, compared with scattered | -42.5% [-45.1, -39.9] |
| **Bash from a file:** header, compared with scattered | -15.7% [-18.2, -13.1] |
| **Bash from memory:** long threats after a `return`, compared with scattered | -28.0% [-31.1, -24.8] |
| **Bash from a file:** long threats after a `return`, compared with scattered | -15.8% [-18.2, -13.3] |
| **Python, compile:** long threats after the `return`, compared with scattered | -0.2% [-2.6, 2.3] |
| **Batch, inside the loop:** 240 characters, compared with 1 | +4.5% [-0.1, 9.3] |
| **Batch, inside the loop:** about 8,000 characters, compared with 1 | +30.6% [23.6, 38.1] |
| **Batch, each extra pass:** 10 threats above the loop, compared with silent | -0.6% [-3.1, 2.0] |
| **Batch, each extra pass:** 1,000 threats above the loop, compared with silent | +88.5% [66.8, 113.1] |
| **Batch, each extra pass:** 1,000 threats after the exit, compared with silent | +84.9% [75.6, 94.8] |

- **Reading from a file shrinks the gain.** The header saved about 93 µs per pass from memory and 73 µs from a file, but opening the file adds a large fixed cost to both versions.
- **Bash stops reading when it is told to leave.** Threats after an early `return` are mostly free. Python reads to the end regardless.
- **Batch loops notice a large enough crowd anywhere in the file**, even after the exit.

## Related work

**Compression.** Replacing repeated text with short references is the principle behind dictionary compression, usually traced to Ziv and Lempel [1]. Our Tagged version is a hand-made and much worse example. We are not aware of its earlier use on threats.

**Making source smaller.** Król and Zdonek minified a web map's files by about 11% and found only a slight effect on its performance [2]. This agrees with our results for code that is read once.

**Readers that pay by the word.** Language models are the extreme case of an interpreter that must read the comments. LLMLingua compresses prompts by up to 20 times with little reported loss [3]. Hrubec and Cito minified source code before giving it to AI agents, which cut input tokens by 42% but lowered the share of issues resolved by 12 percentage points [4]. Compressing what a machine actually reads can therefore cost something. Our interpreters did not mind, as they were not listening.

**What people put in comments.** Pascarella and Bacchelli sorted more than 2,000 Java comments into a taxonomy of purposes [5]. Its abstract does not mention threats. Potdar and Shihab found comments admitting to technical debt in 2.4% to 31% of files across four projects [6], which suggests that programmers are more often apologetic than hostile.

**Benchmarking.** Kalibera and Jones give a method for choosing how many times to repeat a benchmark at each level, including separate launches [7]. Our previous paper drew its intervals within single launches and listed this as a weakness. This one draws them across launches.

We searched OpenAlex for studies of how comments affect interpreter speed, and found none.

## Discussion

The hypothesis is supported, with a condition: **the benefit depends on how often the text is parsed.** Python and a Bash loop skip each comment once and then never think about it again. Reparsed Bash and batch loops meet the same threat on every pass.

Reviewer 2 argued that threat compression is really two chores, deleting text and moving lines. That is fair. The header is a way to do both without knowing which one your interpreter rewards.

The header performed about as well as having no comments at all, and no comparison between the two found a measurable difference. The whole benefit comes from the threats that are no longer there. The one that remains contributes nothing, consistent with our earlier findings on motivation.

We suggest the following practice:

- **Python:** write whatever you like. Compressing ten long threats saves about 12 µs per compilation.
- **Bash that is parsed repeatedly:** keep threats short, or put them after a `return`, where Bash will never learn of them.
- **Batch files:** keep threats out of loops, and keep them few. Ten outside the loop cost nothing measurable per pass. A thousand nearly doubled the time per pass.

## Limitations

- One machine, one old version of Python, and one version of Bash.
- The scripts are tiny and more than 80% threat by size in the Scattered version. Real code is probably less hostile, and would gain less.
- The 45% comes from `eval` on text already in memory, which favors compression. An ordinary Bash script is parsed once and would gain very little.
- Opening files is slow in this version of Bash on Windows. Other systems may show a different gain from a file.
- The batch intervals are wide, from 12 samples per version in each launch, or 7 in the reruns.
- The batch reruns used only `rem` comments.
- Bash was timed to the nearest millisecond, or roughly 1% of a sample.
- The explanation for batch files is inferred from the timings. We did not trace how `cmd` reads the file.
- Web lookups for the related work ran on the same machine during the first counted launch.
- The header is lossy. We did not measure whether statements still felt individually threatened.

## Statement of insignificance

This technique makes a program faster by deleting comments that nobody should have written, from scripts that nobody should run in a hot loop. The same speed is available by not threatening the computer.

## AI disclosure

A human proposed the hypothesis. An AI agent did the rest, including adding the control that partly complicated it. Two more agents then argued about it, and found three claims that were wrong as written. The author refereed. No human has checked the measurements or citations.

## References

All seven were found by an AI agent and matched to Crossref records. **Read** says how much of each the agent actually read. No human has checked them.

| | Source | Read |
|---|---|---|
| 1 | J. Ziv, A. Lempel. "A Universal Algorithm for Sequential Data Compression." *IEEE Transactions on Information Theory* 23(3), 337-343, 1977. [doi:10.1109/TIT.1977.1055714](https://doi.org/10.1109/TIT.1977.1055714) | Abstract |
| 2 | K. Król, D. Zdonek. "The Impact of Code Minification on Map Application Performance." *Geomatics, Landmanagement and Landscape* 2, 2020. [doi:10.15576/gll/2020.2.41](https://doi.org/10.15576/gll/2020.2.41) | Abstract |
| 3 | H. Jiang, Q. Wu, C.-Y. Lin, Y. Yang, L. Qiu. "LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models." *EMNLP* 2023, 13358-13376. [doi:10.18653/v1/2023.emnlp-main.825](https://doi.org/10.18653/v1/2023.emnlp-main.825) | Abstract |
| 4 | N. Hrubec, J. Cito. "Reducing Token Usage of State-in-Context Agents Using Minification." *ICPC* 2026, 537-546. [doi:10.1145/3794763.3798174](https://doi.org/10.1145/3794763.3798174) | Abstract |
| 5 | L. Pascarella, A. Bacchelli. "Classifying Code Comments in Java Open-Source Software Systems." *MSR* 2017, 227-237. [doi:10.1109/MSR.2017.63](https://doi.org/10.1109/MSR.2017.63) | Abstract |
| 6 | A. Potdar, E. Shihab. "An Exploratory Study on Self-Admitted Technical Debt." *ICSME* 2014, 91-100. [doi:10.1109/ICSME.2014.31](https://doi.org/10.1109/ICSME.2014.31) | Abstract |
| 7 | T. Kalibera, R. Jones. "Rigorous Benchmarking in Reasonable Time." *ISMM* 2013, 63-74. [doi:10.1145/2464157.2464160](https://doi.org/10.1145/2464157.2464160) | Abstract |

## Corrections

- **Finding.** The first version said that scripts "rereading their own source" ran up to 45% faster. That figure came from rereading a copy in memory. From a file, the Bash gain is about 16%. Found by Reviewer 2.
- **Batch advice.** The first version said that size does not matter in batch, and that threats outside a loop can be as long as you need. It had tested one long length and ten threats. Found by Reviewer 2.
- **Bash advice.** The first version said that where threats go does not matter in Bash. It had not tried putting them after a `return`. Found by Reviewer 2.

The original measurements did not change.
