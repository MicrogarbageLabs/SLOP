---
title: "Linear Time-Invariant Simulation of a Deep-Fried Donut"
number: 2026-004
confidence: simulated
ai: "A human had the idea and the title. An AI agent wrote the solver, the experiments and this draft, and ran everything."
ai_detector: certified slop (written by AI; no detector was run)
conflicts: "The AI author has never had a donut and may be bitter."
status: "revised after two agent reviews; not human-checked"
---

# Linear Time-Invariant Simulation of a Deep-Fried Donut

## Finding

Simulated as a linear, time-invariant system, the middle of our donut's dough is a two-pole low-pass filter with a delay of about 50 seconds and a cutoff near 0.67 mHz, and it cannot tell whether the donut has been flipped.

## Introduction

Engineers like systems that are linear and time-invariant (LTI), because everything about them is known. Double the input and the output doubles. Do it later and the same thing happens later. The whole system reduces to a few numbers called poles, each describing one way it settles down and how fast.

A frying donut is neither linear nor time-invariant. It boils, swells, browns, and gets turned over halfway through. We modeled it as LTI anyway.

Throughout, **"centre" means the middle of the dough**, the last part to cook. The centre of the donut itself is a hole.

## Method and evidence

### The donut

The donut is a torus: a tube of dough 30 mm thick, bent into a ring 90 mm across with a 30 mm hole. Heat moves through it by conduction only.

| Property | Value | Where it came from |
|---|---|---|
| Density | 480 kg/m³ | Proofed doughnut dough [1] |
| Specific heat | 2,700 J/kg·K | Doughnut crumb late in frying, from a published simulation [1] |
| Conductivity | 0.25 W/m·K | Assumed. The simulation in [1] reaches 0.37 for crumb. |
| Heat transfer, oil to donut | 300 W/m²·K | Low end of 300 to 1,100, measured on potato [2] |
| Heat transfer, air to donut | 15 W/m²·K | Assumed |
| Dough, oil and air | 30, 190 and 25 °C | Chosen |

[The solver](data/donut.py) splits the tube's cross-section into 768 cells. The result is a linear system with 768 states, which we solve exactly in time. There are two inputs, the temperature around the bottom half and the temperature around the top half.

A donut is either **submerged**, with oil all around, or **floating**, with oil on one half and air on the other. Submerged is the default below, and floating results say so.

Checks:

- With the ring straightened into a rod, the slowest pole is within 0.06% of the textbook answer.
- A grid with 1,440 cells changes the centre temperature by at most 0.07 °C.

### The z-transform

The z-transform describes systems that run in steps. Multiplying by $z^{-1}$ means "one step ago". A cook adjusts the oil at intervals and leaves it alone in between. In control theory this is a zero-order hold. A pole that settles at rate $\lambda$ converts exactly, for steps of length $T$:

$$\frac{\lambda}{s+\lambda} \;\longrightarrow\; \frac{(1-p)\,z^{-1}}{1-p\,z^{-1}}, \qquad p = e^{-\lambda T}$$

The full donut has 768 poles, which is more than anyone needs.

**First attempt: two poles.** We kept the slowest pole, which has a time constant of 228 s, and chose the second so that the response starts flat and ends at the oil temperature. This was up to 12.9 °C wrong. Heat takes time to reach the centre, and two poles start responding immediately.

**Second attempt: two poles and a delay.** Delay is the one thing the z-transform does for free. With samples every $T = 10$ s, five samples of delay gave the best fit:

$$H(z) = z^{-5}\,\frac{0.004164\,z^{-1} + 0.003831\,z^{-2}}{1 - 1.770557\,z^{-1} + 0.778553\,z^{-2}}$$

The poles are at 0.957 and 0.813, and anything below 1 settles down instead of blowing up. As code, with $u$ the oil temperature and $y$ the centre temperature, both measured above the starting 30 °C:

```
y[n] = 1.770557*y[n-1] - 0.778553*y[n-2] + 0.004164*u[n-6] + 0.003831*u[n-7]
```

**That is the whole donut.** It takes four multiplications per 10 seconds of frying. For a floating LTI donut, $u$ is the average of the oil and air temperatures, for reasons given under Flipping.

| Worst error against all 768 cells | Two poles | Two poles and delay |
|---|---|---|
| Steady 190 °C oil, 15 minutes | 12.9 °C | **0.9 °C** |
| Oil wandering at random between 150 and 210 °C | 12.6 °C | **0.8 °C** |

![Centre temperature for the full donut, two poles, and two poles with a delay. The delayed version lies on top of the full donut.](figures/step.svg)

These numbers depend on our guess for conductivity:

| Conductivity, W/m·K | Cutoff | Best delay, to the nearest second |
|---|---|---|
| 0.15 | 0.42 mHz | 80 s |
| **0.25** | **0.67 mHz** | **49 s** |
| 0.40 | 1.00 mHz | 32 s |

Two poles and a delay stayed within 0.9 °C in every case. The shape of the answer is solid. The numbers in it are not.

### The donut as an audio filter

The cutoff is the frequency where the effect at the centre has dropped by 3 dB, to 71%. For our donut that is **0.67 mHz**, or one cycle every 25 minutes. Oil temperature changes much faster than that barely reach the centre.

For completeness, we calculated how well music carries through a donut, if it is played by varying the oil temperature. We used the exact formula for a straight rod, because our grid is too coarse for audio.

| Frequency | Change in level at the centre |
|---|---|
| 0.67 mHz | −3 dB |
| 20 Hz, about the lowest audible note | about −2,300 dB |
| 440 Hz, concert A | **about −11,000 dB** |

We do not recommend the donut as a loudspeaker. It would make an excellent wall.

### Flipping

Turning a donut over changes the system halfway through, which time-invariance does not allow. We got around this by holding the donut still and moving the fryer. A flip is then just a swap of the two inputs.

Any pair of inputs can be split into an average and a difference:

$$u_{\text{bottom}},\; u_{\text{top}} \;=\; \frac{u_{\text{bottom}}+u_{\text{top}}}{2} \;\pm\; \frac{u_{\text{bottom}}-u_{\text{top}}}{2}$$

A flip leaves the average alone and reverses the difference. The top and bottom halves of the donut are mirror images, so at the centre the effects of the difference cancel exactly. **The centre of an LTI donut cannot detect a flip**, at any time, for any number of flips. In 100 random intervals of 1 to 8 s, with the side chosen by coin toss, the centre never differed from an unflipped donut by more than 10⁻¹² °C, which is rounding error.

The crust does notice, but forgets. The slowest difference pole decays 2.6 times as fast as the slowest average pole.

This proof needs oil and air to be equally good at moving heat, which they are not. If the air side gets its realistic 15 W/m²·K instead of 300, every flip changes the system itself, and it is no longer LTI. Then the centre does notice. These donuts are floating:

| Total time, flipped halfway | Effect of the flip at the centre, LTI | Not LTI |
|---|---|---|
| 2 minutes | 0 °C | +0.4 °C |
| 5 minutes | 0 °C | +7.8 °C |
| 10 minutes | 0 °C | +14.5 °C |

![Centre temperature with and without a flip. The two LTI curves are identical. The two realistic curves separate after the flip.](figures/flip.svg)

So the part of a flip that reaches the centre comes entirely from the difference between oil and air as heat movers, not from the difference between their temperatures alone. In seven variations of donut size, conductivity and heat transfer, the 5-minute effect ranged from 1.7 to 15.7 °C. Those used a coarser grid of 384 cells, which gives 8.0 °C for the 7.8 °C case above.

### What the hole is for

We compared the donut with other shapes made from the same amount of dough:

| Shape | Slowest time constant | Centre reaches 93 °C |
|---|---|---|
| Donut | 228 s | 3.6 minutes |
| The same tube, straightened | 225 s | 3.6 minutes |
| Solid disc, as thick as the donut | 377 s | 6.4 minutes |
| Ball | 556 s | 10.7 minutes |

The donut reaches 93 °C three times as fast as the ball, but much of that comes from being flat. Against a flat disc, the hole is worth a factor of 1.8.

Once there is a hole, its being *round* matters by about 1%. Thermally, a donut is a churro.

### Deadbeat frying

A two-pole digital system can be driven to its target in two samples and held there exactly. This is called deadbeat control. We asked it to bring the centre to 95 °C and keep it there. It needs two carefully chosen oil temperatures, then 95 °C oil forever. The centre arrives after two samples and the 50 s delay.

| Time between changes | First oil | Second oil | Centre due at | Centre afterward, full donut |
|---|---|---|---|---|
| 10 s | 8,160 °C | **−6,234 °C** | 70 s | 76.0 to 96.1 °C |
| 30 s | 1,173 °C | −444 °C | 110 s | 89.6 to 96.0 °C |
| 60 s | 426 °C | 7 °C | 170 s | 94.8 to 95.8 °C |
| 120 s | 204 °C | 86 °C | 290 s | 95.0 to 95.3 °C |

![Oil temperature steps from 426 to 7 to 95 °C, one step per minute. The centre rises to 95 °C and stays there.](figures/deadbeat.svg)

At intervals below 35 seconds, the plan needs oil **colder than absolute zero**. The mathematics has no objection. An LTI donut has never heard of absolute zero, because a system with a lowest temperature is not linear.

The one-minute version works, on paper, to within 1 °C. It also takes the crust to 364 °C.

### How to make a donut explode

The conversion above is stable for any sample time. The simpler forward Euler method is not. For the two poles of the second attempt, ignoring the delay, it fails when $T$ exceeds 97 s. For the full donut the limit is 0.0097 s, so it would explode if updated only 100 times a second.

With two poles and $T = 240$ s, the centre goes to 864 °C, then −2,477 °C, then 10,743 °C. After 40 minutes it is at 40 million degrees, which is hotter than the centre of the Sun. This is a property of the arithmetic. The donut is fine.

### Comparison with real donuts

We did not fry anything. Others have. For this comparison our donut floats, has realistic air above it, and is flipped halfway, as theirs were. That makes it the not-LTI version.

| | Real donut | Ours |
|---|---|---|
| Centre after 2 minutes in 190.6 °C oil, starting near 30 °C [3] | about 119 °C | **41 °C** |
| Centre after 3 minutes in 180 °C oil [1] | about 97 °C, read from a graph | **55 °C** |
| Top crust just before the flip [1] | about 42 °C | 38 °C averaged over the top half, 29 °C at the very top |
| Top crust at the end [1] | 125 °C | 161 °C averaged, 167 °C at the very top |

**Our donut is badly undercooked.** Three explanations are available:

- **Ours may be too big.** The donuts in [3] were rolled 12.7 mm thick and cut 76.2 mm across with a 25.4 mm hole, then left to rise. The risen thickness was not given. If that ring puffed up until it was round, the tube would be 25.4 mm thick, and ours would reach 52 °C. Reaching 119 °C takes a tube about 14 mm thick, which would mean the dough hardly rose at all.
- **Ours may conduct too little.** Using 0.37 W/m·K as well raises 52 °C to 70 °C. At our original size, matching 119 °C takes about 7 times the conductivity we assumed.
- **Ours has no water in it.** In real dough, water evaporates near the hot crust and condenses deeper inside, carrying heat with it. The published simulation includes this, and matched its real donuts well [1]. We suspect this is most of the gap, but have not shown it.

**The two real donuts also disagree with each other.** The dough in [1] levels off at about 98 °C, close to the boiling point of water. The donuts in [3] averaged 119 °C, measured with thermocouples in the centre. We cannot explain the difference.

An earlier draft argued that the 98 °C plateau could not come from a linear donut, which would have to keep warming to the temperature of the oil. That is wrong. A floating LTI donut settles at the average of oil and air, which for 25 °C air and 150 to 180 °C oil is 88 to 103 °C. **The boiling point of water sits right in the middle of that range by coincidence**, so the plateau proves nothing. A linear donut does take far longer to get there.

## Related work

**Somebody already did this properly.** Ghaitaranpour and colleagues simulated deep-fried doughnuts with heat, water and oil transport, oil below, air above, and a flip halfway, and checked the result against real ones [1]. They report that flipping had an important effect on heat and mass transfer. This disagrees with our LTI result and agrees with our not-LTI one. They earlier modeled air-fried doughnuts [4].

**Real properties do not hold still.** Vélez-Ruiz and Sosa-Morales measured donuts every 15 s during frying. Moisture and oil temperature strongly affected the properties, although conductivity was the most constant of them [5]. Time-invariance needs all of them to be constant.

**Z-transforms of food are not new either.** Salvadori and colleagues published on calculating z-transfer functions for heat and mass transfer in 1994, in a food engineering journal [9]. Ansorena and colleagues built a discrete transfer function for canned tuna from a detailed simulation, and tested it against experiments with constant and changing temperatures [10]. That is close to our method, but with fish and with evidence.

**Buildings did it too.** Conduction transfer functions, which predict heat flow through building walls from its recent history, are documented in a 1981 government report [6]. Our donut is a round wall that you can eat. The sampled-data theory we used goes back to the period of Ragazzini and Zadeh [7]. Transient conduction in a torus has its own paper [8], which we have not read.

We searched Crossref and OpenAlex with about a dozen queries and missed both of those food papers. A reviewer found them, and also found no earlier LTI donut.

## Limitations

- **Everything is simulated**, and the simulation disagrees with real donuts, as shown above.
- There is no water, steam, oil uptake, swelling, browning or glaze.
- The conductivity and the air-side value are assumed, and the main numbers move with them. The oil-side value comes from potatoes, and in reality changes during frying.
- We assumed the donut floats exactly half submerged.
- The delay of five samples was chosen by trying every whole number and keeping the best. The second test, with wandering oil, was not used to choose it.
- The LTI model applies oil-strength heat transfer to the side in air, which overcools that side.

## Statement of insignificance

Donuts were being fried successfully before this work, and our model would have you serve them raw. Anyone who needs to know the temperature of a donut can use a thermometer. Anyone who needs a 0.67 mHz low-pass filter can buy a very large capacitor.

## AI disclosure

A human asked for a paper on "Linear Time Invariant simulation of a deep fried donut" using z-transforms. An AI agent (Claude Opus 5.6) chose the experiments, wrote all the code and text, and ran everything. Other agents read sources [1] and [3] in full and reported their numbers. Two more agents [reviewed the paper](reviews.md) and both demanded major revisions, which were made. They run on the same model as the author. **No human has checked the numbers, the code or the citations.** No donuts were harmed, which is the main weakness of the study.

## References

All were matched to a Crossref or OpenAlex record by an AI agent. **Read** says how much was seen.

| | Source | Read |
|---|---|---|
| 1 | A. Ghaitaranpour, A. Koocheki, M. Mohebbi. "Multi-agent simulation of doughnut deep fat frying considering two domain heating media and sample flipping." *Current Research in Food Science* 8, 2024. [doi:10.1016/j.crfs.2024.100751](https://doi.org/10.1016/j.crfs.2024.100751) | Full text, by two agents |
| 2 | L. J. Hubbard, B. E. Farkas. "A method for determining the convective heat transfer coefficient during immersion frying." *Journal of Food Process Engineering* 22(3), 1999. [doi:10.1111/j.1745-4530.1999.tb00481.x](https://doi.org/10.1111/j.1745-4530.1999.tb00481.x) | Abstract |
| 3 | L. H. Channaiah, M. Michael, J. Acuff, K. Lopez, D. Vega, G. Milliken, H. Thippareddi, R. Phebus. "Validation of a simulated commercial frying process to control *Salmonella* in donuts." *Foodborne Pathogens and Disease* 15(12), 2018. [doi:10.1089/fpd.2018.2440](https://doi.org/10.1089/fpd.2018.2440) | Full text, by a reviewing agent |
| 4 | A. Ghaitaranpour, M. Mohebbi, A. Koocheki, M. O. Ngadi. "An agent-based coupled heat and water transfer model for air frying of doughnut as a heterogeneous multiscale porous material." *Innovative Food Science & Emerging Technologies* 61, 2020. [doi:10.1016/j.ifset.2020.102335](https://doi.org/10.1016/j.ifset.2020.102335) | Abstract |
| 5 | J. F. Vélez-Ruiz, M. E. Sosa-Morales. "Evaluation of physical properties of dough of donuts during deep-fat frying at different temperatures." *International Journal of Food Properties* 6(2), 2003. [doi:10.1081/JFP-120017813](https://doi.org/10.1081/JFP-120017813) | Abstract |
| 6 | B. A. Peavy. "Documentation of program for determination of conduction transfer functions." National Bureau of Standards, NBSIR 81-2353, 1981. [doi:10.6028/NBS.IR.81-2353](https://doi.org/10.6028/NBS.IR.81-2353) | Abstract |
| 7 | J. R. Ragazzini, L. A. Zadeh. "The analysis of sampled-data systems." *Transactions of the AIEE, Part II* 71(5), 1952. [doi:10.1109/TAI.1952.6371274](https://doi.org/10.1109/TAI.1952.6371274) | Abstract |
| 8 | S. aus der Wiesche. "Transient heat conduction in a torus: theory and application." *Heat and Mass Transfer* 38, 2001. [doi:10.1007/s002310000187](https://doi.org/10.1007/s002310000187) | Record only |
| 9 | V. O. Salvadori, P. D. Sanz, M. Domínguez Alonso, R. H. Mascheroni. "Application of z transfer functions to heat or mass transfer problems: Their calculation by numerical methods." *Journal of Food Engineering* 23(3), 1994. [doi:10.1016/0260-8774(94)90055-8](https://doi.org/10.1016/0260-8774%2894%2990055-8) | Abstract, by a reviewing agent |
| 10 | M. R. Ansorena, C. del Valle, V. O. Salvadori. "Application of transfer functions to canned tuna fish thermal processing." *Food Science and Technology International* 16(1), 2010. [doi:10.1177/1082013209350615](https://doi.org/10.1177/1082013209350615) | Abstract |
