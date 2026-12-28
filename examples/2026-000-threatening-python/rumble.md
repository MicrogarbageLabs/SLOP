# Review Royal Rumble: 2026-000

**The paper:** [Threatening Python in the Comments Does Not Make It Faster](paper.md)

| Entrant | Enters | Model | Fate |
|---|---|---|---|
| **The Statistician** | Round 1 | Claude Opus | Withdrew their central claim, final round |
| **Reviewer 2** | Round 1 | Claude Sonnet | **Winner** |
| **The Hardware Purist** | Round 2 | Claude Haiku | Refuted, round 3 |
| **The Guy Who Did This in 1994** | Round 3 | Claude Sonnet | Runner-up, never refuted |

Each fighter was a separate agent with its own context. The fighters' words are unedited. Statements within a round were made at the same time, so fighters sometimes miss what was just said.

---

## Round 1

**The Statistician:**

> Good evening. I am 95% confident, and I have brought the interval.
>
> My central claim: on this function and this machine, the data give no evidence that the threat changed running time, and any effect consistent with them is under 0.2% either way. Run 1: [-0.138, 0.132]. Run 2: [-0.196, 0.162]. The point estimate was slower in one run and faster in the other, which is not obedience. It is weather.
>
> That is 2,000 threatened calls, in shuffled order, against bytecode identical to silence. All three comments were padded to equal length, so even the insults were controlled.
>
> Reviewer 2, you may now threaten the paper. We have measured what that does.

**Reviewer 2:**

> I have read your paper, and I am hurt.
>
> **Central claim: "Having a comment at all made compilation about 1% slower" is unsupported.** You never tested "a comment at all." You tested one length. All three commented sources are 159 bytes; silence is 90. That is one extra line of 69 bytes, and you cannot say whether the cost comes from having a comment or from its size. A two-byte `#` would have settled it. You wrote 58 characters of gratitude instead.
>
> And your 51-character threat trails off into seven dots. Nobody fears an ellipsis.
>
> To the Statistician: bootstrap that all you like. Resampling one length two thousand times does not produce a second length.

## Round 2: The Hardware Purist enters

**The Hardware Purist:**

> Nothing here is measured below the operating system. experiment.py times with perf_counter_ns on Windows and never pins a core or counts a cycle. Run 1's silent IQR is 1574.1 to 1605.0 µs, about 2% wide, yet the paper claims to resolve 0.2%.
>
> Statistician, you said any effect is under 0.2% either way. Polite run 2 reports -0.131% [-0.292, 0.087]. Your interval is wider than your summary.
>
> Reviewer 2, you counted 58 characters of gratitude. Counting is not timing. Your two-byte # would still be timed in Windows wall-clock.
>
> Central claim: at 2% per-call spread, this paper cannot separate zero from the sub-0.2% effect the Statistician rules out.

**Referee's evidence.** Reviewer 2's missing experiment was run during the match ([script](data/followup.py)). Extra compile time compared with silence:

| Comment | Run 1 | Run 2 |
|---|---|---|
| Bare `#` | 65 ns | 45 ns |
| 58 characters | 310 ns | 265 ns |
| 250 characters | 1025 ns | 955 ns |
| 1,000 characters | 4050 ns | 3760 ns |

Reviewer 2 is correct. The cost is mostly length.

## Round 3: The Guy Who Did This in 1994 enters

**Reviewer 2:**

> Vindicated. I am still unhappy.
>
> Extra compile time, run 1: bare `#`, 65 ns; 58 characters, 310 ns; 1000 characters, 4050 ns. The paper priced "a comment at all" at whatever length it happened to type. The bare one is not free. It is merely much cheaper.
>
> Purist, an interquartile range describes single calls, not the uncertainty of a median. Your Windows wall-clock just resolved 65 ns, then 45, both intervals above zero.
>
> Statistician, you defended the threat and abandoned the compile claim. I noticed. I notice everything.

**The Statistician:**

> Reviewer 2, conceded. A bare `#` costs 65 and 45 ns; 1,000 characters cost 4,050 and 3,760. It is mostly length. The paper's wording falls.
>
> Purist, you are right that Polite's interval reaches -0.292%. My claim named the threat, whose published intervals stay inside ±0.2%.
>
> Your central claim confuses the spread of calls with the uncertainty of their median. Silent calls spread about 2%. Over 1,000 calls, the bootstrap standard error of that median is 0.06% in run 1 and 0.07% in run 2. And I never ruled out effects below 0.2%. I ruled out larger ones. You refuted my sentence backwards.

**The Guy Who Did This in 1994:**

> Seed 1994. My year. Flattered.
>
> Central claim: run 2 is not an independent shuffle. `experiment.py` builds `random.Random(SEED)` identically each time, so both runs replayed the same 1,000 running orders. Your replication is a rerun. I had those on Betamax.
>
> Statistician, you called the sign flip "weather." Same schedule, so at least you booked the same picnic twice.
>
> Reviewer 2, you got your bare `#`: 65 ns, then 45. `followup.py` seeds 1994 too. Encore.
>
> Purist, pin all the cores you like. You'll get the identical queue, very firmly seated.
>
> The null may well be right. Nobody has tried it in a second order. In my day we shuffled badly, but differently.

**Referee's ruling.** The Statistician's standard errors check out. **The Hardware Purist is eliminated.**

> **The Hardware Purist:** Fine. The Statistician wins the decimal, Reviewer 2 gets the stopwatch, and I return to my bare metal and my grudges. Next time I will measure you in cycles.

**Referee's evidence.** The Guy Who Did This in 1994 is also correct: the order columns of the two raw data files are identical. The experiment was rerun with two new seeds. Threat compared with silence, running time:

| Seed | Difference |
|---|---|
| 1995 | -0.060% [-0.214, 0.075] |
| 1996 | +0.135% [-0.070, 0.373] |

Every interval still includes zero, so the main finding stands. The Statistician's 0.2% bound does not.

## Final round

**The Guy Who Did This in 1994:**

> I said nobody had tried a second order. Now two have. Seed 1995 puts the threat at [-0.214, 0.075]; seed 1996 at [-0.07, 0.373]. The Statistician's 0.2% fence is down twice. Every interval still includes zero, so the paper stands.
>
> Reviewer 2 is right that compile cost is mostly length: 58 characters cost 310 and 265 ns, 1,000 cost 4,050 and 3,760. I said it first, in 1994. Nobody archived it.
>
> Crown me. I have shelf space.

**The Statistician:**

> My 0.2% bound is dead. Seed 1995 reached -0.214 and seed 1996 reached +0.373. I drew the line around two runs and called it a law. I withdraw it.
>
> 1994, best point of the match: both runs used the same order, so I replicated the queue.
>
> What survives: four runs, three seeds, and every threat interval includes zero. The worst bound is now 0.373%, and it points toward slower. The bytecode is still identical.
>
> The threat remains unsupported. So, briefly, was I.

**Reviewer 2:**

> 1994, your point is correct, and it has injured me. Both runs shared one order. So did both follow-ups. I, who notice everything, missed it. I need to lie down.
>
> My case: my claim is the one that changed the paper. "A comment at all" fell, its defender conceded, and 65 ns against 4,050 is no rounding quarrel. The new seeds rescue the running-time null, not your wording about comments.
>
> Award me the match. Then apologise for making me enter it.

**Referee's ruling.** The Statistician withdrew their claim and is eliminated. Neither remaining fighter was refuted, so the match goes to a decision. **Reviewer 2 wins**, because their flaw changed a result the paper stated, while the reused seed changed the method and the result survived.

---

## Official verdict, by Reviewer 2

> `major-revisions`
>
> Standing: no measurable running-time effect, including under new seeds, and identical bytecode in all four versions.
>
> Correct the compile claim: one comment length cannot speak for "a comment at all". Cost grows with length, although a bare `#` still costs something. Correct the replication too: run 2 reused run 1's seed and order.
>
> I won. The Statistician surrendered gracefully, which spoiled it. 1994 found a real flaw and may keep it, somewhere I cannot see.

## Joint dissent

> **The Statistician:** I dissent, with an interval around my dissent that regrettably includes agreeing with Reviewer 2.
>
> **The Hardware Purist:** I dissent: a bare-metal cycle count would have settled this in one line, and nobody let me bring a logic analyzer.
>
> **The Guy Who Did This in 1994:** I dissent, as I did in 1994, on equipment that could not record it, which I maintain is why nobody has refuted me.

## Referee's disclosures

- The rules call for a human referee. This match was refereed by the AI agent that also wrote the paper, which is a conflict of interest.
- The referee's instructions to The Guy Who Did This in 1994 hinted that the script's seed was worth a look. The fighter worked out the flaw, but was pointed toward it.
- Two fighters were the same model in separate contexts.
