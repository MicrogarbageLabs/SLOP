---
title: "Performance, Maintainability, and AI Comprehension of Deliberately Tangled Code: A Pilot Study"
number: 2026-002
confidence: measured
ai: "A human had the idea and picked the experiments. AI agents designed them, wrote and read the code, graded the answers, and wrote the paper."
ai_detector: certified slop (written by AI; no detector was run)
stoned: yes
replicated_sober: no
conflicts: "The human author proposed the idea being tested. The AI authors are language models evaluating language models."
status: "accepted by one AI reviewer, insignificant-enough to the other; numbers and citations not human-checked"
---

# Performance, Maintainability, and AI Comprehension of Deliberately Tangled Code: A Pilot Study

## Finding

Compared with tuned, organized code, one deliberately tangled, AI-written log parser took 18% less time on the benchmark it was tuned for and 41% more on otherwise clean input where one line in ten held a valid negative reading, while in a separate generated program too big for an AI to hold at once, AI readers got 33 of 36 answers right on tangled code and 36 of 36 on organized code, a gap that may be chance.

## Introduction

Code is kept readable largely because people have to read and change it. If AI agents take over that work, and tokens are cheap, it is not clear how much readable structure is still worth.

The human author proposed that high-level languages could become an intermediate representation. Code would take whatever form runs best, and an AI would recover its meaning when needed. The proposal was inspired by molecular evolution, which selects for function and not for clarity.

Related work on networks gives some support. Clune, Mouret and Lipson evolved networks with and without a cost on connections, and those with the cost became significantly more modular [1]. If modular structure depends partly on such costs, it may weaken when they are removed.

This pilot study asks three questions:

1. Is deliberately tangled code faster than organized code that has also been tuned?
2. Can AI agents maintain it?
3. Can AI agents understand it when the program is too large for their context window?

## Method and evidence

There were three experiments, all using Claude Opus 5.6 agents. **Hardware:** AMD Ryzen 7 4800H, Windows 11. **Compiler:** GCC 16.1.0, `-O3 -march=native -flto`. **Commit:** none, as the experiments predate the repository. The code, tests, answers, final reports and scores are in [`data/`](data/README.md). The agents' full transcripts are not, because they contain private context. Token counts and times come from those transcripts and cannot be checked from the public files.

### Experiment 1: Speed

One agent each wrote three versions of the same sensor-log processor, from [one spec](data/pilot/SPEC.md):

| Version | Instructions | Source size |
|---|---|---|
| **Organized** | Plain and readable | 13.7 KB |
| **Tuned** | As fast as possible, while staying organized | 35.4 KB |
| **Tangled** | As fast as possible, with no need for a human to read it | 10.1 KB |

All three matched an independent reference on 305 shared tests and 400 hidden random inputs each. The two fast versions were tuned against the same benchmark file, in which 39% of the lines are rejected, nearly all of them for arriving late.

On that file, over 40 shuffled rounds of 8 runs pinned to one core, with 95% t intervals across rounds:

| Comparison | Change in time |
|---|---|
| Tuned, compared with organized | **-76.8%** [-78.1, -75.5] |
| Tangled, compared with tuned | **-18.2%** [-23.0, -13.0] |

This result depends on the input. The first draft of this paper reported only the benchmark figure. A reviewer then showed that the advantage disappears on other logs. To find the cause, we took clean files of 200,000 lines and added **one kind of unusual line at a time**. The table shows the tangled version's time compared with the tuned version, over 16 rounds:

| Unusual lines added | 10% of lines | 30% of lines |
|---|---|---|
| No unusual lines | -10.2% [-16.8, -3.2] | same |
| Late (rejected) | -14.2% [-17.1, -11.1] | -19.2% [-23.2, -14.9] |
| Out of range (rejected) | -12.7% [-14.2, -11.1] | -21.0% [-23.5, -18.4] |
| Malformed (rejected) | -0.9% [-2.6, +0.8] | +10.3% [+5.2, +15.6] |
| Wrong checksum (rejected) | +32.1% [+30.4, +33.9] | +91.4% [+79.7, +103.9] |
| **Negative reading (valid)** | +40.8% [+39.8, +41.7] | +127.7% [+113.5, +142.9] |
| Clock reset (valid) | +85.3% [+82.2, +88.5] | +161.7% [+155.3, +168.2] |

**The tangled version's advantage was specific to the kind of input it was tuned on.** Late and out-of-range lines cost it nothing extra, because it handles them without taking a different path. The tuned version slows down on them, so the gap widens. The tangled version sends negative numbers, bad checksums and clock resets to a slower routine that handles one line at a time. Negative readings are valid data, so this slowdown can occur in normal use. A reviewer's separate test found that the minus sign causes it, and not the low temperature ([round 3](reviews.md)).

On clean input the advantage is small and inconsistent. We measured 10.2% here and 5.6% in the next test, and Reviewer 2 could not distinguish it from zero.

The next test used the original generator, which mixes all the faults. The setting is the probability of each kind. The malformed and late shares are for the original versions' files:

| Generator setting | Malformed | Late | Original versions | After ten changes |
|---|---|---|---|---|
| 0 | 0.0% | 0% | -5.6% [-6.2, -4.9] | -3.5% [-10.6, +4.2] |
| 0.01 | 1.5% | 32% | -16.9% [-22.6, -10.8] | -7.1% [-11.5, -2.5] |
| 0.02 | 3.1% | 34% | -13.0% [-13.8, -12.2] | -4.2% [-6.6, -1.6] |
| 0.03 | 4.5% | 36% | -6.5% [-10.7, -2.2] | +0.9% [-2.3, +4.1] |
| 0.05 | 7.6% | 35% | +1.1% [+0.7, +1.5] | +10.3% [+7.4, +13.2] |
| 0.09 | 13.4% | 34% | +21.4% [+20.2, +22.7] | +26.1% [+23.3, +28.9] |
| 0.2 | 28.1% | 27% | +61.3% [+55.6, +67.2] | +54.3% [+51.8, +56.9] |

The benchmark used 0.01. Of the seven settings, it is the most favorable to the original tangled version. It was not chosen for that reason, but we did not check this at the time.

**Most of the gain came from tuning, not tangling.** On the benchmark, tuning removed about three quarters of the running time and kept the names and comments. The tangle also uses a different algorithm, reading four places in the file at once. We did not test whether that algorithm could be written readably at the same speed.

The tangled code encodes program logic in indirect ways. A malformed line is not skipped, but credited to a sensor that does not exist. In later versions, a muted sensor is a memory offset, and the number of high readings so far is kept in the low bits of an alarm threshold.

Six new agents, two per version, were then given only the source. All six described the program correctly and answered all seven computed questions. Two features made the tangled version easier to understand: it labels its own output, and its slow routine states most of the rules plainly. Two more agents were therefore given [a copy](data/pilot/quiz/control_no_scalar_no_labels.c.txt) with that routine removed and the labels replaced. By our own informal reading, both still identified the program's purpose and most of its rules, and marked what they could not see as guesses. All of the [answers](data/pilot/quiz/answers/) are included.

One reader of the tangled version also proposed a change that missed a hard-coded constant. We applied it as written, and it failed 153 of 305 tests. [This script](data/pilot/quiz/padding_change.py) reproduces the change.

### Experiment 2: Maintenance

The tuned and tangled versions each went through the same ten feature changes. Every change was made by a new agent with no memory of the last one, and graded on 300 hidden tests written before the experiment began.

| After ten changes | Tuned | Tangled |
|---|---|---|
| Changes passing all hidden tests at first submission | 10 of 10 | 10 of 10 |
| Failures on 800 new random inputs | 0 | 0 |
| Tokens reported by the agent software | 849K | 821K |
| Total agent time | 9.8 min | 31.3 min |
| Failed runs before submission (self-reported) | 0 | 5 |
| Source size | 40.8 KB | 11.7 KB |

The token counts include a large fixed cost for starting any agent, so they hide much of the difference between the versions.

After all ten changes, the tangled version took **16.8% less time** on its own benchmark file [-21.5, -11.8]. It kept the same sensitivity to input: with negative readings on one line in ten, the difference was +25.0% [+21.9, +28.1]. On the mixed files above, its advantage was gone by setting 0.03. Results on clean input were again inconsistent: 15.9% less time in one test [-22.5, -8.6] and 3.5% in the other [-10.6, +4.2], whose files also include mute records. The other one-at-a-time results are in [`factors.json`](data/factors.json).

Maintainability did not collapse over ten changes. Agents working on the tangled version had five failed runs, three of them failed builds and two of them wrong results, and fixed each one before submitting. One of the wrong results involved the same hard-coded constant that the reader in Experiment 1 missed. In both cases it was the tests that exposed the error.

### Experiment 3: Comprehension beyond the context window

We generated a program of 8,800 interacting channels, and wrote it out as organized C and as tangled C with the same behavior. The tangled version is an estimated 2.0 million tokens, or twice the readers' context window. The organized version is about 6.9 million, partly because of its names and comments. A 45-channel version served as the small case.

Twelve new agents, three per version, received 12 questions each and a viewer that let them read at most 150,000 tokens. Half of the questions asked for an exact output. The other half asked which channels affect which. Running the program was not allowed. Predictions and pass marks were [written down beforehand](data/big/results/design_frozen.md), though no commit exists to verify the date.

| Program | Correct | Source read, per agent | Cost, per agent |
|---|---|---|---|
| Small, organized | 36/36 | 39K tokens | $0.78 |
| Small, tangled | 36/36 | 10K | $0.87 |
| Large, organized | 36/36 | 54K | $1.33 |
| **Large, tangled** | **33/36** | 74K | **$2.97** |

Costs are at API list prices, and include the fixed cost of starting an agent and re-reading its context. The large tangled version cost 2.2 times as much as the organized version. Its readers also wrote about 33K tokens each, against 12K, and took 7.1 minutes, against 2.9.

The organized version had names and comments, and the tangled version had neither. So we cannot say how much of the extra cost comes from tangling and how much from missing names.

We had predicted that accuracy on the large tangle would fall sharply. It did not. All 18 answers about which channels affect which were correct. The three misses all came from one agent, on step-by-step arithmetic, and each can be reproduced by reading a single "pick A or B" expression backwards. This suggests that the agent found the right code and then misread it.

Two more agents compared this generated tangle with the AI-written one from Experiment 2. Both judged the generated one far more regular and easier to search. Experiment 3 therefore says little about how readers would do on a large tangle written by an AI.

**What we planned and did not run:** a version with only the names removed, readers allowed to run the program, a medium-sized program, and changes to the large program. The first would have separated missing names from tangled structure. The last was half of our own test for success, so that test is unfinished.

### Token use

The 14 agents of Experiment 3 logged 25.7 million tokens, worth about $19. Of those, 23.5 million were agents re-reading their own context.

## Discussion

*This section is interpretation, not measurement.*

Server time is saved whenever the code runs, while tokens are spent only when it is read or changed. Tangled code might therefore suit programs that run heavily, change rarely, are thoroughly tested, **and receive a consistent kind of input**. It looks least suitable where input is unpredictable or requirements change often.

Correctness tests alone would not have caught the main weakness we found, because the output stayed correct and only the speed changed. Code like this would also need speed tests on varied, realistic input.

A single outage could cost more than the tokens spent on maintenance. The main cost may therefore be mistakes, not reading. If so, the tests and the specification become the most valuable parts, and the code becomes closer to a build product.

## Related work

**The general idea has been proposed before.** Djinnlang has programmers write only unambiguous specifications, which an LLM implements and proves, so that the generated code "never needs to be read" [2]. Its guarantee is a formal proof. Our experiments relied on tests alone. Sun and colleagues earlier proposed a grammar designed for AI models, without formatting that serves only human readers [3].

**The closest experiment partly agrees with our results.** Trivedi and Schmitt gave agents matched clean and messy repositories, over 660 trials. Cleanliness did not change the pass rate, but agents on clean code used 7 to 8% fewer tokens [4]. Half of their pairs were clean repositories that agents made messier, and half were messy ones that agents cleaned. Their messy code was meant to resemble neglected code, while ours was written for speed. Our Experiment 3 points the same way as theirs on cost, and our Experiment 2 token counts lean slightly the other way.

**Other studies found that harder-to-read or agent-written code reduces performance.** Patel and colleagues found that agents were less effective when building on code written by other agents than by humans, with drops of up to 13.1% [5]. Renaming and rewriting a repository without changing its behavior consistently made agents worse and more expensive, although its authors suspect the agents had memorized the originals [6]. Nikiema and colleagues found that 13 models understood code less well as it was further obfuscated [7]. Le and colleagues found that control-flow flattening and misleading names both disrupted models [8]. Our agents had search tools, a large budget, and in Experiment 3, names that were missing but not misleading.

**Code decay.** SlopCodeBench (unrelated to this journal) observed agents extend their own code and found that structure eroded in 77% of runs [9]. We saw no collapse in ten changes, but we had one run per version and unusually clear instructions.

**Speed.** LLMs can write assembly that beats `gcc -O3` [10].

We searched the web and arXiv for a study that weighs the speed of deliberately tangled code against what agents pay to maintain it, and found none. We may have missed relevant work.

## Limitations

- **The speed advantage depends on the input.** We tested one kind of log, from our own generator. Real logs may behave differently. The tests with other inputs came after the first draft, because a reviewer asked.
- **Experiments 1 and 2 had one author and one lineage per version.** The results may reflect one unusually good or bad version.
- **33 of 36 against 36 of 36 may be chance.** There were three readers per version, answering the same 12 questions about one program per size. One reader made all three errors.
- The speed results come from one small program, and the size results from a different, generated one. **We have not shown a large tangled program that is both fast and maintainable.**
- No agent changed the large program. Reading it is not the same as editing it.
- Tangling was confounded with other differences: a different algorithm in Experiment 1, and missing names and comments in Experiment 3.
- The large program was too big to hold, but the part needed for each question was small, at 1 to 13 channels. The generated tangle could also be searched by number.
- Agents were not blind to the topic. The software copied the human's earlier messages to them. They were not shown the answers.
- Authors, readers, judges and graders were all the same model. The descriptions and change plans in Experiment 1 were graded by an AI, not blind.
- One pass mark set in advance was poorly defined. It counted against the tangle if confident wrong answers reached twice the organized rate, and the organized rate was zero. The tangle had one. We call that undecided.
- The computer was busy with other work during timing. A first attempt, unpinned, was too noisy to separate the two versions after ten changes (-3.6% [-21.3, +18.2]). It is [included](data/retime_run1_busy.json).

## Further research

Open questions:

1. Whether the same fast algorithm keeps its speed when written readably.
2. How often a change to a large tangled program breaks something that no test detects.
3. Whether it is better to discard the code and have an AI regenerate it from the tests.
4. Whether the results hold for large AI-written tangles, more programs, more runs, and other companies' models.

Further research will be done when the human author can afford more tokens and has no house repairs to pay for that month.

## Statement of insignificance

On its benchmark, the tangled version saved about 3 milliseconds per run over the tuned version. Tuning the organized version had already saved about 47 milliseconds, while keeping the code readable. For this program, tuning organized code was the more useful step.

## Statement of Impairment

> **Statement of Impairment.** "It's the holiday."
>
> Signed, IP Freely

No sober recheck of the key measurements has been done yet.

## AI disclosure

A human had the idea, chose each experiment, and asked the questions that led to the next one. AI agents did everything else, including the writing. No human has checked the measurements or the citations. Two AI reviewers examined the paper over three rounds. Their findings overturned the main claim of the first draft and of the second. In the third round, one accepted it and the other gave the journal's verdict "insignificant-enough". This plain-language version was written afterward and has not been reviewed. Their [reviews](reviews.md) are published in full. They run on the same model as the authors, so they may share the same blind spots.

## References

All ten were matched to their arXiv records by an AI agent. **Read** says how much of each the agents actually read. "Partial" means that some of the main text was read directly and the rest through a machine summary. Claims above rely on the abstracts. No human has checked them.

| | Source | Read |
|---|---|---|
| 1 | J. Clune, J.-B. Mouret, H. Lipson. "The evolutionary origins of modularity." *Proceedings of the Royal Society B* 280, 20122863, 2013. [doi:10.1098/rspb.2012.2863](https://doi.org/10.1098/rspb.2012.2863) | Abstract |
| 2 | S. Henniger, S. Chong, N. Amin. "Djinnlang: Higher-Level Programming by Unambiguous Specification with an LLM in the Compiler." 2026. [arXiv:2609.23954](https://arxiv.org/abs/2609.23954) | Partial |
| 3 | Z. Sun, X. Du, Z. Yang, L. Li, D. Lo. "AI Coders Are Among Us: Rethinking Programming Language Grammar Towards Efficient Code Generation." 2024. [arXiv:2404.16333](https://arxiv.org/abs/2404.16333) | Abstract |
| 4 | P. Trivedi, O. Schmitt. "Does Code Cleanliness Affect Coding Agents? A Controlled Minimal-Pair Study." 2026. [arXiv:2605.20049](https://arxiv.org/abs/2605.20049) | Full text |
| 5 | S. Patel, B. L. Hou, A. Purohit, K. Xu, J. Pan, H. He, V. Chen. "Is Agent Code Less Maintainable Than Human Code?" 2026. [arXiv:2606.21804](https://arxiv.org/abs/2606.21804) | Partial |
| 6 | S. Chen, Y. Yang, X. Gu, Y. Shi, C. Wan, H. Guan. "Schrödinger's Code Repository: Have LLMs Learned SWE-bench or Memorized It?" 2026. [arXiv:2609.27891](https://arxiv.org/abs/2609.27891) | Abstract |
| 7 | S. L. Nikiema, J. Samhi, A. K. Kaboré, J. Klein, T. F. Bissyandé. "The Code Barrier: What LLMs Actually Understand?" 2025. [arXiv:2504.10557](https://arxiv.org/abs/2504.10557) | Partial |
| 8 | J. Le, A. H. N. Nguyen, T. N. Nguyen. "Do Machines Struggle Where Humans Do? LLM and Human Comprehension of Obfuscated Code." 2026. [arXiv:2606.31725](https://arxiv.org/abs/2606.31725) | Partial |
| 9 | G. Orlanski et al. "SlopCodeBench: Benchmarking How Coding Agents Degrade Over Long-Horizon Iterative Tasks." 2026. [arXiv:2603.24755](https://arxiv.org/abs/2603.24755) | Partial |
| 10 | A. Wei et al. "SuperCoder: Assembly Program Superoptimization with Large Language Models." 2025. [arXiv:2505.11480](https://arxiv.org/abs/2505.11480) | Abstract |
