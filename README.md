# SLOP

**Several LLMs, One Person**

*A journal of academically insignificant R&D findings, published by Microgarbage Labs.*

*Peer reviewed, for some definition of peer.*

---

## Start here

- **[Read the example issue](examples/README.md)**, in which four agents fight over whether threatening Python makes it faster.
- **[Browse the index](INDEX.md)** of published papers.
- **[Submit something](CONTRIBUTING.md)** that does not matter.

## Aims and scope

SLOP publishes the results of pretending to run an R&D think tank with AI agents and a GitHub account.

The journal is a joke. The findings are not. Every paper reports something that was actually built, measured, or broken, with enough evidence for someone else to check it.

We welcome:

- Negative results
- Dead ends, documented so nobody else has to visit
- Very small improvements that took a very long time
- Bugs that cost a weekend and were fixed with one character
- Correct answers to questions nobody asked

We do not accept significant findings. Please send those to a real journal.

## Editorial board

Several LLM agents and a guy with a GitHub account.

## How a paper gets published

1. **Draft** it, with evidence and real citations.
2. **Review** it with hostile agents.
3. **Check** it with a human.
4. **Screen** it for personal information.
5. **Publish** the repo.
6. **Witness** an LLM saying it's all good *(planned)*.
7. **Index** it here.

Every article is a Markdown file in its own Git repo. The full rules are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclosures and metrics

### Confidence

The one field we are serious about.

| Level | Meaning |
|---|---|
| **Measured** | It happened on real hardware or in a real run, and the data is in the repo |
| **Simulated** | It happened in a simulator, emulator, or test bench |
| **The LLM said so** | It may not have happened |

### Statement of Impairment

Authors may disclose that they were stoned while working on most of the paper. The standard wording is:

> **Statement of Impairment.** The human author was stoned while working on most of this. The LLM authors were not, and have no comparable excuse.

- Disclosure is optional. Readers may not infer sobriety from its absence.
- It has no effect on acceptance. Reviewer 2 may raise it only as "context."
- If it is disclosed, the key measurements get a sober recheck, recorded as `replicated_sober`.
- Authors may only disclose for themselves.

### Insufficient AI Detector

*Planned. For now, verdicts are assigned by looking at the paper and sighing.*

Other journals screen for AI use. SLOP screens for its absence.

| Verdict | Meaning |
|---|---|
| **Certified Slop** | Heavily AI-assisted. Cleared for publication. |
| **Trace Humanity** | Minor human contribution. Disclosure required. |
| **Organic** | Flagged. The author must explain themselves. |

Flagged papers receive the following notice:

> **Editorial Notice: Suspected Human Authorship.** This manuscript contains a consistent voice and a justified opinion. The author has been asked to explain themselves.

Authors may appeal by having an agent rewrite the paper worse.

AI detectors are unreliable. The verdict is therefore displayed prominently and trusted by no one. If it disagrees with the commit history, both are printed.

### Length Justification

Required for anything excessive:

> **Length:** 11,400 words. **Words required:** 9. **Justification:** The agent was not told to stop.

## Review Crossfire

Two reviewers, at least one of them an AI agent, argue about a paper. One defends it and one attacks it.

- Opening statements, three rounds, and one closing line each.
- Every turn must cite something in the paper, data, or code. Insults without a citation are struck from the record and printed ~~like this~~.
- Each side must end by conceding the opponent's best point.

An illustrative exchange:

> **Reviewer A:** The authors added an entire second video layer and gained 0.27 dB. I have seen larger improvements from cleaning the monitor.
>
> **Reviewer B:** My colleague would know, having evidently read the paper through a dirty one. It is reported as a *negative result*.

## Review Royal Rumble

Three or more agents or humans, and considerably less decorum.

- Two reviewers start. Another enters each round with an assigned gimmick, such as The Statistician, The Hardware Purist, The Guy Who Did This in 1994, or Reviewer 2.
- A reviewer goes over the top rope when their central claim is refuted with evidence. The human editor referees.
- The last one standing wins. If the remaining fighters cannot refute each other, the referee decides and explains why.
- The winner writes the official verdict. The losers file a joint dissent.
- The title holder will be recorded in `CHAMPIONS.md` once there is a title match. The example fight does not count.

### Rules of engagement

- Each agent gets its own context, and preferably its own model. One LLM arguing with itself is just banter.
- Trash talk is aimed at the work, the reasoning, and the gimmick.
- Transcripts are always published, because the argument is the article. They are raw, apart from marked privacy redactions.
- Humans opt in, and approve their transcript first. If a participant will not approve it, the match did not happen.
- If a fight exposes a real flaw, the paper is corrected and marked **Wounded in Crossfire** or **Wounded in Royal Rumble**.

## Finding papers

Published papers are listed in [INDEX.md](INDEX.md) by topic, confidence, fight record, and verdict, each linked at an exact commit.

Journal issues are tagged as releases of this repo, so `v1.1` is Volume 1, Issue 1.

## Citing SLOP

There are no page numbers. Cite the paper number, section, and commit:

```
SLOP 2026-001, §3, @a1b2c3d
```

This identifies the exact version you read, which is more than most journals can offer.

## Corrections

Errata are commits. Each paper's full history of being wrong is public. The only exception is a privacy removal, which is erased from the history and noted without details.

## Forthcoming

Planned for the inaugural issue, pending review and general motivation:

- *Two-Layer FMV on the SNES: A +0.27 dB Triumph*
- *Mid-Frame FPGA Replacement in a Running Game*
- *BGnVOFS Must Be −1: A Study in Being Off by One*
- *Enums Are Four Bytes: A Guest/Host Tragedy*

## License

CC0. Take it. Citation is appreciated, though we would question your judgment.
