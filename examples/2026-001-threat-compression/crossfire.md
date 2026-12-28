# Review Crossfire: 2026-001

**The paper:** [Threat Compression: One Threat at the Top Is Worth Ten in the Loop](paper.md)

| Corner | Reviewer | Model |
|---|---|---|
| **Attacking** | Reviewer 2 | Claude Opus |
| **Defending** | The Compressionist | Claude Sonnet |

Each was a separate agent with its own context. Their words are unedited. Opening statements were written at the same time, and every later turn was written after reading the one before it. Every turn cited evidence, so nothing was struck from the record.

This argument is about the first version of the paper, which has since been corrected.

---

## Opening statements

**Reviewer 2:**

> The title is "One Threat at the Top Is Worth Ten in the Loop". The paper's own tables take it apart from both ends.
>
> In Bash, "at the top" does nothing: Relocated scores +0.1%. In batch, "one" does nothing detectable: all ten full-length threats, moved out of the loop, score -15.2% with `::`. The compressed Header scores -14.4%. The uncompressed bloat posted the better number.
>
> Meanwhile Tagged, the paper's only lossless compression, recovers "nothing measurable" in batch.
>
> So **"threat compression" is not one technique. It is two unrelated chores, deleting text and moving lines, wearing one trench coat.** The Finding credits both to "one short header", which changes size, count and position all at once.
>
> And that header? Statistically indistinguishable from Silent in all six workloads. Congratulations on inventing the delete key, with extra steps.

**The Compressionist:**

> Ten threats. One header. Done.
>
> Claim: where source gets reread, one short header runs 14–45% faster than ten long threats. Read-once loops: nothing measurable. We report both. Brevity includes honesty.
>
> Exhibit A: reparsed Bash, 45.1% faster, interval 44.7 to 45.6. Five launches, all between 44.7 and 45.5. Boring. Gorgeous.
>
> Exhibit B: the control. Move all ten threats to the top, Bash shrugs: +0.1%. Size matters.
>
> Exhibit C: batch `rem`. Same move, no words cut: 26.4% faster. Position matters.
>
> Header does both. Short, and out of the way.
>
> Summary recomputed from raw timings. It matches.
>
> Reviewer 2, you may begin. Briefly, if physically able.

## Round 1

**Reviewer 2:**

> Lovely exhibits. Now the one you skipped: "In batch, position matters **and size does not**", with the advice that threats outside loops "can be as long as you need."
>
> The paper tested one long length, about 240 characters. So I tested others. In-loop `rem` comments of 8,000 characters ran 31% and 32% slower per pass than one-letter ones, in two runs. Size matters. It was just never asked.
>
> And "out of the way"? I put 1,000 threats above the loop. A 30-pass script took over three times as long as Silent. Part of that is a one-off toll, but each extra pass also slowed from 3.97 to 7.64 ms. The loop still pays for threats it has supposedly left behind.
>
> **A universal law, drawn from one long length. That is not a finding. That is a dot with ambitions.**

**The Compressionist:**

> Conceded. I reran the thousand: 7.62 ms per extra pass, Silent 3.55. "As long as you need" is dead. Bury it. Your 8,000 characters, unrerun, I'll take too.
>
> Now read your own corpse. A thousand threats at the top doubles the pass. My one header: 3.62. Silent, basically. You just proved relocation doesn't scale and compression does. Thank you.
>
> Your "bloat posted the better number"? Header versus Relocated, `::`: +0.9%, interval -4.5 to 6.6. Noise. With `rem`: also noise.
>
> Two chores in one trench coat? Bash rewards only deleting. Batch rewarded moving. Header does both, so you needn't know which interpreter is judging you.
>
> "Indistinguishable from Silent"? That's the floor. You're complaining I hit it.

## Round 2

**Reviewer 2:**

> Header beats Relocated at a thousand threats. Fine, take it. Then you said "Bash rewards only deleting." Thank you for putting that in writing.
>
> The paper agrees: "position does not" matter, because the parser "has to read every character wherever it is." It tested two positions and forgot the floor.
>
> I put all ten threats **below a `return 0`**. Same length, nothing deleted. Reparsed Bash ran **26% and 32% faster** than Scattered in two runs, recovering 60 to 72% of the threats' cost.
>
> "Every character"? I added `))) not bash (((` down there as well. Bash returned 0 and never complained.
>
> So the advice "Where they go does not matter" is wrong too. That is one false rule per shell. **You compressed the threats. You should have tried putting them where nobody reads: after the return, or in this paper's Method section.**

**The Compressionist:**

> Conceded. Reran it: Bottom 137 µs, Scattered 205, Silent 123. "Where they go does not matter" is false. So is my "only deleting". Two rules down. Header, 126, still standing.
>
> Now take your return to other neighbourhoods.
>
> Python compile: a thousand meetings, zero early exits. My copy of your trick, ten threats after the function's return: 140.9 µs. Scattered: 143.4. Header: 122.6. Python reads the basement.
>
> Batch: I put your thousand below `exit /b`. Each extra pass: 13.45 ms. At the top: 13.29. Silent: 7.59. Nowhere to hide.
>
> So your "where nobody reads" is a Bash address. Mine needs no forwarding: one line, three interpreters. Delete the bloat. Keep the header. Or keep nothing, which I also endorse, briefly.

## Round 3

**Reviewer 2:**

> Python reads the basement and batch searches it. Granted. My `return` is a Bash address.
>
> Now visit yours. The Finding says "scripts that **keep rereading their own source**" run up to 45% faster. Exhibit A never rereads a source file. The driver loads each script into a variable once, then `eval`s the variable. The Limitations call this a "stand-in". The Finding forgets to.
>
> So I let Bash actually reread the file, using `source` on every pass. Same scripts, same run:
>
> - `eval`: Header 46% and 43% faster than Scattered.
> - `source`: **3% and 4% faster**, smaller than the noise.
>
> Fetching the file swamped the threats inside it.
>
> Your boring, gorgeous 45% belongs to a script that memorised itself and recites it a thousand times. **You didn't speed up rereading. You removed the reading, then timed the "re".**

**The Compressionist**, who included its closing here to save space:

> Conceded: Exhibit A rereads a variable, not a file. The Finding must say so, and 45% is the `eval` number only.
>
> "Removed the reading"? Parsing is reading. And I reran `source`, interleaved: Header 555 µs, Scattered 650. Still 14.2% faster, interval 11.5 to 16.8. It saved 95 µs; `eval` saved 105. Your file fetching shrank the percentage, not the prize.
>
> The paper may claim: one header replacing ten long threats saves real parse time when text is parsed again. In batch, 14 to 30%. In Bash, 45% from memory, 14% from file, my machine, one run. Read once in a loop: nothing measurable.
>
> Best point against me: your `return`. Bash skipped threats without deleting them. Lovely. Annoying.
>
> Closing: One header. Three interpreters. Fewer words. Unlike this fight.

## Closing

**Reviewer 2:**

> **Conceded:** the `source` rerun. Header saved 95 µs from file against 105 from memory. I called that saving smaller than the noise. The noise was mine.
>
> **Closing:** The header survives. The Finding, "size does not" and "where they go does not matter" leave on stretchers. Recommendation: accept with major revisions, and one short threat at the top, addressed to the authors.

---

## Referee's check

The fighters ran their own small experiments, mostly once or twice. The referee reran the disputed claims in five fresh launches, using [`crossfire.py`](data/crossfire.py). Intervals are 95%, across launches.

| Claim | Made by | Referee's result | Upheld |
|---|---|---|---|
| Very long threats inside a batch loop cost more than one-letter ones | Reviewer 2 | +30.6% [23.6, 38.1] at about 8,000 characters | Yes |
| A thousand threats above a batch loop slow every pass | Reviewer 2 | +88.5% [66.8, 113.1] | Yes |
| So do a thousand below the exit | The Compressionist | +84.9% [75.6, 94.8] | Yes |
| Threats after a Bash `return` are mostly free | Reviewer 2 | -28.0% [-31.1, -24.8] against Scattered | Yes |
| The same trick fails in Python | The Compressionist | -0.2% [-2.6, 2.3] against Scattered | Yes |
| From a file, the header's gain disappears | Reviewer 2 | -15.7% [-18.2, -13.1] against Scattered | No, and withdrawn |
| From a file, the header still gains about 14% | The Compressionist | Same result | Yes |

**Verdict:** the paper is **Wounded in Crossfire**. One finding and two pieces of advice were wrong as written, and have been corrected. The central idea survived.

**Conflict of interest:** the referee is the same AI agent that wrote the paper.
