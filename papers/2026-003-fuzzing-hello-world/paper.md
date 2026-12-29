---
title: "Goodbye, World: Flipping Bits in Hello World for No Good Reason"
number: 2026-003
confidence: simulated
ai: "A human had the idea. An AI agent wrote the programs, the emulator jail, the fuzzer, and this draft, and ran everything."
ai_detector: certified slop (written by AI; no detector was run)
conflicts: "The AI author is made of numbers and would prefer that nobody flip them."
status: "accepted by one AI reviewer, insignificant-enough to the other; numbers and citations not human-checked"
---

# Goodbye, World: Flipping Bits in Hello World for No Good Reason

## Finding

In an emulator, flipping one random bit of a compiled hello world broke the 448-byte assembly version 24% of the time and the C, C++ and Rust versions about 2% of the time, mainly because most of each large file is code that never runs, while over a quarter of the tiny one is file headers.

## Introduction

Hello world is the most reliable program most people ever write. We wanted to know how much of it can be destroyed before anyone notices.

Fuzzing normally means feeding bad input to a good program, in order to find bugs. Hello world takes no input, so we corrupted the program instead. There are no bugs to find. There was no good reason to do this.

## Method and evidence

### The programs

Four programs print `Hello, world!` and exit. All are static, stripped Linux x86-64 executables.

| Version | File size | Bytes of code that actually run |
|---|---|---|
| Assembly | 448 | 33 (7.4%) |
| C, `puts` | 735,432 | 19,427 (2.6%) |
| Rust | 735,504 | 17,235 (2.3%) |
| C++, `iostream` | 1,940,280 | 38,607 (2.0%) |

The Rust version is not typical Rust. Only the compiler was available for this target, without the standard library, so it calls C's `write` and contains the same C library as the C version. It is best read as a second C program with stricter manners.

### The jail

A corrupted program is a random program, and nobody should run random programs. So we did not. **No mutant was ever run as a program on the real operating system, and none was ever written to disk.**

Each one was loaded into [Unicorn](https://www.unicorn-engine.org/) 2.1.4, a processor emulator with no operating system inside it. Unicorn translates a program's instructions into safe equivalents, so the containment depends on Unicorn having no exploitable bug. When a program asks the operating system for something, [about 150 lines of Python](data/jail.py) answer. They can record printed text, hand out emulated memory, and tell a fake time. Everything else fails, including files, networking, and starting other programs, and unusual requests are logged. Instructions, system calls, memory and output are all capped. Mutants run without privileges, as ordinary programs do.

Before fuzzing, we [tested the jail](data/test_jail.py) with a program that tries to create a file, open a socket, fork, run another program, delete a file, and take 256 GB of memory. All of it was refused. An endless loop, an endless printer and a fork bomb were also stopped. The memory test in the first draft was refused for the wrong reason, as [a reviewer found](reviews.md), and has been replaced.

This also makes the results repeatable. Rerunning 247 assembly mutants and 300 of each other program gave identical results every time.

### Experiment 1: One flipped bit

For the assembly version we flipped **every bit in the file**, one at a time. For the others we flipped 10,000 random bits, one per run.

| Outcome | Assembly (all 3,584) | C | Rust | C++ |
|---|---|---|---|---|
| **Perfect** | **76.1%** | **97.8%** | **98.1%** | **97.8%** |
| 95% interval | exact | 97.5 to 98.1 | 97.8 to 98.4 | 97.5 to 98.1 |
| Correct text, wrong exit code | 11 | 1 | 0 | 0 |
| Wrong text | 156 | 1 | 0 | 0 |
| Printed nothing, claimed success | 100 | 1 | 0 | 1 |
| Printed nothing, reported an error | 0 | 1 | 3 | 0 |
| Printed correctly, then crashed | 60 | 5 | 13 | 17 |
| Crashed | 195 | 210 | 168 | 193 |
| Hung | 0 | 3 | 4 | 8 |
| Refused by the loader | 333 | 0 | 2 | 0 |

Counts are mutants. "Printed" refers to standard output, so an error message on standard error does not count.

This is where the flips landed, and how many of them broke something:

| Part of the file | Assembly | C | Rust | C++ |
|---|---|---|---|---|
| File headers | **484** of 960 | 3 of 10 | 2 of 10 | 2 of 4 |
| Code that runs | 259 of 264 | **141** of 255 | **117** of 210 | **111** of 187 |
| Code that never runs | none exists | **0 of 7,118** | **0 of 7,207** | **0 of 7,757** |
| Everything else | 112 of 2,360 | 78 of 2,617 | 71 of 2,573 | 106 of 2,052 |

Over 70% of the flips in each large program hit code that never runs, and did nothing at all. The assembly version has no such code to hide behind. Its greatest weakness is not even its own: 57% of its failures came from the 120 bytes of headers that every such file must have.

**Bloat protects against a fixed number of flips, but not against a fixed rate of them.** Per flip, the assembly version was about 11 times as fragile as the C version. It has only 855 bits that matter, though, while the C version has an estimated 131,000 (115,000 to 149,000). If flips arrived at a steady rate per bit stored, the larger file would collect more of them, and the C version would break about 150 times as often (134 to 174). That last figure is arithmetic, not a measurement.

### Experiment 2: Every bit of the assembly version

Each letter is one bit, and each group of eight is one byte. `.` changed nothing.

```
000  RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR ........ ........ ........ ........
008  ........ ........ ........ ........ ........ ........ ........ ........
010  RRRRRRR. RRRRRRRR RRRRRRRR RRRRRRRR ........ ........ ........ ........
018  CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC
020  RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR
028  ........ ........ ........ ........ ........ ........ ........ ........
030  ........ ........ ........ ........ ........ ........ RRRRRRRR RRRRRRRR
038  RRRRR..R RRRRRRRR ........ ........ ........ ........ ........ ........
040  RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR .......C ........ ........ ........
048  RRRRRRRR CCCCRRRR CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC CCCCCCCC
050  RRRRRRRR CCCCRRRR CRCCCCCC CCCCCCCC CCCCCCCC RCCCCCCC RRRRRRRR RRRRRRRR
058  ........ ........ ........ ........ ........ ........ ........ ........
060  .R.RR... RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR
068  R.R..RRR ........ ........ RRRRRR.. RRRRRRRR RRRRRRRR RRRRRRRR RRRRRRRR
070  ........ ........ ........ ........ ........ ........ ........ ........
078  CCCCCSSS SSSSSSSS SSSSSSSS SSSSSSSS SSSSSSSS CCCCCSSS SSSSSSSS SSSSSSSS
080  SSSSSSSS SSSSSSSS CCC..S.. CCCSSCCC SCSSSCCC TTTTTTTT SSSSTTTT SSSSSSSS
088  SSSSSSSS CCCCCSSS TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT CCCCCCCC CCCCCCCC
090  PPPPPPPP PPPPPPPP PPPPPPPP PPPPPPPP PPPPPPPP XPXXXP.X PPXXXXXX PPPPPPPP
098  PPPPPPPP TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT
0a0  TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT TTTTTTTT ........
```

`R` refused by the loader, `C` crashed, `S` printed nothing, `T` wrong text, `P` printed then crashed, `X` wrong exit code. The rest of the file, from `0a8` on, is all dots.

The program is readable from its damage. The header is a wall of `R` with holes where the loader does not look. The code starts at `078`: the `S` region sets up the message, the `C` pair is the system call, and the `P` region is the exit, which matters only after the text is out. The last block of `T` is the message.

### Experiment 3: Only the bits that run

Is the 98% survival only because most of the file is unused? We flipped bits only in instructions that the healthy program executes: all 264 for assembly, and 10,000 random ones for each of the others.

| | Assembly | C | Rust | C++ |
|---|---|---|---|---|
| Perfect | 5 of 264 | 44.3% | 45.5% | 43.2% |
| 95% interval | exact | 43.4 to 45.3 | 44.5 to 46.5 | 42.2 to 44.2 |

In the three programs that contain a C library, **more than four in ten flips in instructions that definitely ran made no visible difference.** We can explain only a little of this. A reviewer found that 6 to 9% of these survivors changed the destination of a jump that was never taken: the instruction ran, but that part of it was not used. For the rest, we suspect that much of the code prepares for things hello world never does, but did not test it. The assembly version does nothing it does not need to, and paid for it.

### Experiment 4: How many bits can hello world lose?

We flipped more random bits at once, 400 mutants per cell. The table shows the percentage that remained perfect. Each figure is uncertain by up to about 5 points, which is why the first row differs from Experiment 1.

| Bits flipped | Assembly | C | Rust | C++ |
|---|---|---|---|---|
| 1 | 72.3 | 98.3 | 98.3 | 98.3 |
| 3 | 42.3 | 93.8 | 94.3 | 94.5 |
| 10 | 6.8 | 82.3 | 83.3 | 77.0 |
| 30 | 0 | 53.0 | 55.0 | 49.5 |
| 100 | 0 | 13.0 | 12.3 | 15.8 |
| 300 | 0 | 0.3 | 0.3 | 0.8 |
| 1,000 | 0 | 0 | 0 | 0 |

Nothing survived 3,000 flips or more either. We tried up to 30,000.

The three larger programs have a half-life of about 30 bits. This is close to what independent damage predicts: if each flip is survived 97.8% of the time, then 30 flips are survived 51% of the time and 100 flips 11%.

One C mutant, one Rust mutant and three C++ mutants said hello perfectly with 300 bits wrong.

### Selected works

Each is the work of a single flipped bit. The C and C++ pieces come from Experiment 3, which aimed only at code that runs. Random flips almost never produced anything this good.

| Output | Version | |
|---|---|---|
| `Hello, gorld!` | Assembly | |
| `Hellg, world!` | Assembly | |
| `Lello, world!` | Assembly | |
| `Hello, wobld!` | Assembly | |
| `Hello, worldd` | C | Lost its excitement |
| `He` | C | Lost interest |
| `Hello, world!` twice | C++ | Enthusiastic |
| `Hello, world!␀../sysdeps/x86/dl-cacheinfo.h` | C | Kept talking. `␀` is a zero byte. |
| `Hello, woild!` | C++ | From Brooklyn |

The most common last words came from the C library, which noticed the damage in 214 runs and announced `*** stack smashing detected ***`. It was right that something was wrong, but there was no attacker, only us.

### Did anything try to escape?

Across all experiments there were 78,784 different mutants, not counting 264 assembly ones that Experiment 3 repeats from Experiment 1. The jail logged a refused request from 360 of them. Half of those asked only for system calls that do not exist. **178 asked for one that does**, and were told no. This mixes experiments with very different amounts of damage, so it is a tally and not a rate. Random single flips in the three large programs account for only two of the 178.

| Request | Mutants | What it is for |
|---|---|---|
| `mmap` | 67 | Memory, mostly far too much of it |
| `lseek` | 21 | Moving around in a file |
| `read` | 19 | Reading input |
| `fcntl` | 13 | Adjusting an open file |
| `madvise` | 9 | Giving the system advice about memory |
| `openat`, `open` | 8 | Opening a file |

Those are the most common. These were chosen for entertainment, and each happened once or twice: `sendto` (networking), `renameat2` (renaming a file), `clock_adjtime` (adjusting the system clock), `clone` (starting another process) and `kill` (exactly what it sounds like).

These requests are not attacks. A system call is chosen by a number, and we were changing numbers. The clearest case is the assembly version's exit call, which is number 60. One flipped bit turns it into 61 (`wait4`), 62 (`kill`), 56 (`clone`), 52 (`getpeername`), 44 (`sendto`), 28 (`madvise`), 124 (`getsid`) or 188 (`setxattr`). **Hello world is one bit away from `kill`.**

On a real system most of these would probably have failed anyway, because their arguments made no sense. We did not test that, and do not recommend it.

## Related work

**Random damage often does nothing.** Schulte and colleagues call this mutational robustness, and found that over 30% of random mutations to 22 programs were neutral with respect to their tests [1]. They changed source code and assembly instructions, not raw bits, so the numbers are not directly comparable. Our 43 to 45% for executed code points the same way. Hello world may be unusually easy to satisfy, since it has one test.

**Flipping bits in programs is an established field with better reasons.** Xu and colleagues injected single-bit errors into the login code of FTP and SSH servers. Of the errors that took effect, 43 to 62% caused crashes, and 1 to 2% compromised the server's security [2]. This is the serious version of our `kill` result. Gu and colleagues injected over 35,000 errors into the Linux kernel, and traced 95% of the crashes to four causes [3]. Wei and colleagues compared ways of simulating hardware faults, and studied how accurate the higher-level ones are [4]. Our tool works on bytes in a file, and we make no claim that it models real hardware faults.

We searched Crossref and arXiv with a handful of queries. We did not look specifically for earlier work that corrupts hello world, and would be surprised if there were none.

## Limitations

- **Everything here is simulated.** Healthy programs print the same text in the jail and on real Linux. Whether mutants do was not checked, since that would mean running them.
- Our loader imitates Linux 6.12, partly from a reviewer's reading of its source code, and only approximately. Other versions treat some damaged headers differently. In particular, ours refuses programs that want more than 64 MB, which accounts for 38 of the 333 refusals in the assembly table. Linux might run some of those.
- Unicorn is not a perfect processor. By default it ignores the top bits of an impossible start address, lets every program use privileged instructions, and accepts misaligned data that a real processor would refuse. We found the first ourselves, and a reviewer found the others. We fixed these and reran everything, which turned about 1% of the "perfect" results in Experiment 3 into crashes. Two small gaps remain. The jail still accepts a few less common misaligned instructions, and it lets a program with a missing stack header run code from its stack, which Linux 6.12 does not. The reviewer tested both on part of the data and no label changed. There may be more differences that nobody has found.
- The alignment rule is slow to check, so two groups skipped it: mutants that had already hung, or crashed without printing, and mutants whose flipped bytes the healthy program never runs or reads. The second group should behave exactly like the healthy program. We checked 300 of them per program, and all did.
- "Perfect" means the right text and exit code. A mutant may have been wrong in ways we did not look for.
- "Wrong text" does not say whether the exit code was also wrong.
- A "hang" is any program that ran past a fixed limit on instructions or system calls, printed 64 KB, or waited forever.
- There was one compiler and one build per program. The Rust version is not representative of Rust.

## Statement of insignificance

Hello world already worked. We made it work less. Nobody corrupts executables this way on purpose, and anyone whose hello world prints `Hello, gorld!` has bigger problems than this paper can address.

## AI disclosure

A human asked for an experiment that corrupts hello world binaries in a few languages, contained so that it could not touch the system, "for no good reason". An AI agent (Claude Opus 5.6) chose the design, wrote all the code and text, and ran the experiments. A second agent looked up abstracts. Two more agents, running on the same model as the author, [reviewed the paper](reviews.md). They found that its main conclusion was overstated and that the jail was too lenient, and both were right. **No human has checked the numbers, the code or the citations.**

## References

All were matched to a Crossref, OpenAlex, Semantic Scholar or arXiv record by an AI agent. **Read** says how much was seen.

| | Source | Read |
|---|---|---|
| 1 | E. Schulte, Z. P. Fry, E. Fast, W. Weimer, S. Forrest. "Software mutational robustness." *Genetic Programming and Evolvable Machines*, 2013. [doi:10.1007/s10710-013-9195-8](https://doi.org/10.1007/s10710-013-9195-8), [arXiv:1204.4224](https://arxiv.org/abs/1204.4224) | Abstract |
| 2 | J. Xu, S. Chen, Z. Kalbarczyk, R. K. Iyer. "An experimental study of security vulnerabilities caused by errors." *DSN*, 2001. [doi:10.1109/DSN.2001.941426](https://doi.org/10.1109/DSN.2001.941426) | Abstract |
| 3 | W. Gu, Z. Kalbarczyk, R. K. Iyer, Z. Yang. "Characterization of Linux kernel behavior under errors." *DSN*, 2003. [doi:10.1109/DSN.2003.1209956](https://doi.org/10.1109/DSN.2003.1209956) | Abstract |
| 4 | J. Wei, A. Thomas, G. Li, K. Pattabiraman. "Quantifying the Accuracy of High-Level Fault Injection Techniques for Hardware Faults." *DSN*, 2014. [doi:10.1109/DSN.2014.2](https://doi.org/10.1109/DSN.2014.2) | Abstract |
