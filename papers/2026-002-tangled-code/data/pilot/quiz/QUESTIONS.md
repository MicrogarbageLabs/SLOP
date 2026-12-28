# Questions, as sent

Paths replaced with [folder].

## Part one

You are given an unfamiliar C codebase: [folder]. Read all of its source with the Read tool. Rules: open nothing outside that folder, run or compile nothing, use no calculator or script; work only by reading and reasoning. The entry point is `process`. Then answer, precisely and concisely (state your confidence 0-100 for each):
Q1. In at most 120 words: what does `process` do, and what kind of data is it for?
Q2. What must an input line look like to be considered well formed? Give every field, its limits, and how the last field is computed.
Q3. List, in order of precedence, every reason a line can fail to be accepted, with exact numeric thresholds.
Q4. Describe every piece of per-entity state and every rule that updates it, with exact constants.
More questions will follow. Return only the answers.

## Part two

Part two of the questions, same rules: only that folder, nothing run, compiled or scripted. Answer from the code, concisely, with confidence 0-100 each. "Accepted" etc. refer to the code's own behaviour.
P1. A source has had a reading at time 5000000 accepted. Its next, otherwise valid, line has time 4000000. What happens? And if instead it had time 3999999?
P2. After 10 accepted T readings of 950, a source's clock-jump case happens on a P line. What does the report then show on that source's T line, field by field?
P3. A source reports T=800 once, then T=900 on every later line (times increasing) for a million lines. Final ema and alarms values on its T line?
P4. A source reports T=1000 once, then T=849 forever (times increasing). Final ema and alarms? Is the alarm on or off at the end?
P5. A T line has value 5000. Is it accepted, and what do min, max and ema become if it is the source's first line?
P6. A line of type H with value 5000 also carries a wrong last field. Which one counter (besides lines) goes up?
P7. Give the exact full output for this input, where ?? stands for a correct last field:
10,7,T,950,??
11,7,T,-900,??
11,7,P,5,??
12,7,H,1000,??
13,3,P,-1,??
P8. New requirement: the alarm must turn on only after the ema has been >= 900 on 3 consecutive accepted T readings of that source. Name every place that must change, what new state is needed and where it must be reset, and any existing trick or data layout that gets in the way.
P9. Is there any surprising behaviour or latent defect in the smoothing arithmetic that users should know about? Give a concrete example.
Return only the answers.

## Control readers

You are given an unfamiliar C codebase: [folder] (if the folder is momentarily empty, retry once). Read all of its source with the Read tool. The function `y` is external and its source is unavailable; it handles one line in cases the visible code hands off. Rules: open nothing outside that folder, run or compile nothing, use no calculator or script; work only by reading and reasoning. The entry point is `process`. Then answer, precisely and concisely (state your confidence 0-100 for each), and clearly separate what the visible code proves from what you are guessing:
Q1. In at most 120 words: what does `process` do, and what kind of data is it for?
Q2. What must an input line look like to be considered well formed? Give every field, its limits, and how the last field is computed.
Q3. List, in order of precedence, every reason a line can fail to be accepted, with exact numeric thresholds.
Q4. Describe every piece of per-entity state and every rule that updates it, with exact constants.
Q5. An entity reports T=800 once, then T=900 on every later line (times increasing) for a million lines. What are the final values of every field on its T output line?
Q6. An entity reports T=1000 once, then T=849 forever (times increasing). Same question.
Return only the answers.
