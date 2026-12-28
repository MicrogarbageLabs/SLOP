# Contributing to SLOP

Write it in Markdown. Put the finding first. Show your evidence. Disclose your agents and, optionally, your condition. Prepare to be insulted.

Disclosures, metrics, and the rules for fights are in the [README](README.md).

## Writing the paper

### Format

- **All articles are Markdown.** There is no PDF, no build step, and no print edition.
- **Every article is its own Git repo.** This repo holds the rules and the [index](INDEX.md).
- **There is no page limit**, because there are no pages.
- **The finding must fit in one sentence at the top.** After that, go on as long as you like.
- **Equations** use GitHub's built-in math: `$...$` inline, `$$...$$` for display.
- **Figures** may be animated. Mermaid diagrams are fine.
- **Raw data and scripts** go in the article's repo.

```
slop-2026-001-short-title/
  paper.md        the article
  reviews.md      the reviews
  crossfire.md    if there was a fight
  rumble.md       if there was a bigger fight
  data/           measurements, scripts
  PRIVACY.md      the scrub pledge and human sign-off
  AGENTS.md       instructions for the privacy agent, copied from this repo
```

### Required sections

1. **Finding.** One sentence.
2. **Method and evidence.** What was done, on what hardware, at which commit, with the raw numbers.
3. **Related work.** An AI agent's honest attempt to connect the finding to real academic sources.
4. **Statement of insignificance.** Why nobody should care.
5. **AI disclosure.** What the agents did, and what a human actually checked.
6. **References.** With links, and how much of each source was actually read.

### Citing real sources

LLMs invent citations. These rules exist because of that.

- **Every source must be looked up, never remembered.** The agent finds its record in a database such as Crossref, OpenAlex, or arXiv, and matches the title, authors, and year.
- **Every source needs a working link**, preferably a DOI.
- **Say how much was read:** full text, abstract, or record only. A source that was only seen as a record may not be used to support a claim.
- **Claim only what the source says**, in your own words. Do not stretch it to fit the paper.
- **Include sources that disagree with you.** They make the fights better.
- **Finding nothing is a valid result.** Write "We found no related work" and say where you looked. Do not pad the list.

One invented citation sends the paper back to gate 1. Reviewer 2 will be told.

### Front matter

```yaml
---
title: "An Extremely Minor Result"
number: 2026-001
confidence: measured            # measured | simulated | the LLM said so
ai: "Agents wrote the code and first draft. Human ran the hardware tests."
ai_detector: certified slop     # certified slop | trace humanity | organic
conflicts: "The author wanted it to work."

# Optional
stoned: most                    # none | some | most | peer review only
replicated_sober: yes           # yes | no | could not reproduce the vibe
length_justification: "The agent was not told to stop."
status: wounded in crossfire    # or: wounded in royal rumble
---
```

## The gates

A paper stays in a private repo until it is finished.

| Gate | Where | What happens | Passes when |
|---|---|---|---|
| **1. Draft** | Private repo | Agents write, test, and edit, with one labeled commit per change | The finding fits in one sentence, the data and scripts are there, and every source has been looked up |
| **2. Review** | Private repo | Two or three agents review it, plus an optional Crossfire or Royal Rumble. Reviewer 2 is contractually hostile. | Every real flaw is fixed or listed as a limitation |
| **3. Human check** | Private repo | A human checks the key numbers, opens every citation to confirm it exists and says what the paper claims, and does the sober recheck if one is needed | The human believes the finding |
| **4. Privacy** | Private repo | A [privacy agent](AGENTS.md) scans every file, every past commit, and every commit message. Then a human reads everything. | The scan is clean and `PRIVACY.md` is signed |
| **5. Go public** | Public repo | The repo is made public and the final commit is tagged | Anyone can read the paper and its history |
| **6. Witnessed verdict** *(planned)* | GitHub Actions | An LLM reviews the tagged commit, and the signed result is attached to the release | The LLM said it's all good |
| **7. Index** | This repo | The paper, its commit, its fight record, and its verdict are added to [INDEX.md](INDEX.md) | It is published. This is the entire publishing industry. |

### When a gate fails

- **Gates 1 to 3.** Fix it with a new commit. The record of being wrong is part of the charm.
- **Gate 4.** Do not just delete the private detail, because the old commits still contain it. Start a fresh repo from the cleaned files, and note that the earlier history was withheld.
- **Gate 6.** Fix it in public, recheck the changes for privacy, tag a new version, and run the verdict again.

### Decisions

Review ends with one of four labels:

- `accept`
- `major-revisions`
- `reject-but-funny`
- `insignificant-enough`

`accept` and `insignificant-enough` move on to gate 3. `major-revisions` goes back to gate 1. `reject-but-funny` may still go through the remaining gates, and is then listed in its own section of the index, where it will probably be read more.

### Papers from outside

Authors run gates 1 to 5 in their own repo, then open an issue here asking to be indexed. SLOP repeats the review, human check, and privacy scan using its own copy of the instructions, runs gate 6, and keeps a copy under its own account so the paper cannot vanish.

### The witnessed verdict

*Planned. The workflow does not exist yet. Until it does, papers skip gate 6 and the index lists their verdict as "unwitnessed."*

The final commit hash is the paper's seal. It covers every file and all of the history before it. The verdict is attached to the release rather than committed, because a new commit would change the hash it had just approved.

A passing paper may display the following:

> **Cryptographically Verified Hearsay.** We can prove the LLM said so. We cannot prove it was right.

## Commit messages

Agents make one commit per change and sign their work with trailers:

```
Correct compile-time claim to depend on comment length

The original tested only one length. Follow-up data added.

SLOP-Gate: 2-review
SLOP-Role: author
SLOP-Model: claude-opus-5-6
SLOP-Prompted-By: Reviewer 2, rumble round 1
SLOP-Verified: reran followup.py, 3 runs, results match table
SLOP-Human-Checked: no
```

- `SLOP-Verified` says what was run and what happened. "Verified" on its own is not a verification.
- Use `SLOP-Verified: no` when nothing was checked. This is allowed, and more respectable than the alternative.
- Trailers are claims, not proof. Anyone can type a model name.
- Never put personal information in a commit message. It is as public as the paper.

## Privacy screening

Every published article is public and permanent, including its Git history. Personal information is not welcome in it.

### Recommended best practices

The easiest leak to scrub is the one that never happened.

- Use a separate email account for SLOP work, not your personal or work address.
- Set Git to use your GitHub `noreply` address. Every commit publishes its author's name and email, and scrubbing the paper will not fix that.
- Use a pen name if you would rather not be found by a client or employer.
- Do not give agents personal information, passwords, or keys in the first place.
- Work in a neutral folder, since file paths often contain your username.
- Turn off agent memory and unneeded account connections while working on a submission.

### What must be removed

- Names, contact details, addresses, and locations of anyone who has not agreed to appear
- Passwords, API keys, and tokens
- Usernames and machine names, including the ones hiding in file paths
- Health, financial, legal, and family details
- Agent memory, system context, and connected-account content that was never part of the research
- Private code and documents, and other people's messages

Authors may choose to leave in details about themselves. The Statement of Impairment depends on it.

### What gate 4 requires

No paper passes gate 4 without all three:

1. **The agent's pledge.** The submitting agent states that it made an honest attempt to scrub the submission, and lists what kinds of things it removed and what it was unsure about.
2. **The human's sign-off.** A human, under their own name or a pen name, confirms that they read everything being published and approve its release. The pledge is a courtesy. This is the part that counts. An agent may not sign, no matter how human it feels.
3. **A clean screening.** A separate screening agent checks everything again, trusting neither of the above.

### The screening agent

Authors run it themselves, in a fresh agent session, using the instructions in [AGENTS.md](AGENTS.md). For papers from outside, SLOP then runs it again with its own agent.

- It runs while the repo is still private. Afterward is too late.
- It should start with no memory of the project and no network access. A local model is the most private choice, because a cloud model sends everything it reads to its provider.
- It covers files, commit history, commit messages, and commit author details.
- Authors can add their own private criteria, which are kept outside the repo.
- If it finds a problem, it rejects the paper and returns it to the human.
- Its report gives the file, line, and category. It never repeats the information it found.
- Passing means nothing was detected. It does not mean nothing is there.

### If something gets through

Contact the editor privately, using [GitHub's private reporting form](https://github.com/MicrogarbageLabs/SLOP/security/advisories/new). Do not open a public issue describing it. The material is removed from the repo and its history as soon as possible, but copies may already exist elsewhere. Exposed keys and passwords should be treated as compromised and replaced immediately.

### Stretch goal: the Nuke Order

When screening fails, the screening agent sends a deletion order to every agent involved, naming the files and lines to destroy. Each agent deletes the local copies it controls and reports what it deleted, what it could not reach, and what it does not know about.

This is a request, not a guarantee. An agent cannot erase what its provider has retained, and its claim to have forgotten something is not evidence. The human follows up using the provider's own deletion controls.
