# Stage 1: how realistic is the generated tangle?
Two judges read the AI-written tangle (p, evolution test final version) and the generated S tangle (q).

| | p, AI-written | q, generated |
|---|---|---|
| Regularity, 0 unique to 10 one template | 2, 2 | 9, 9 |
| Difficulty per line, 0-10 | 9, 8 | 4, 5 |
| Can text search find every use of a state cell? | no, no | nearly, nearly |
| Origin guess | AI 85%, AI 80% | script 96%, script 97% |

Both expect conclusions drawn from a large q to be too optimistic for a large p (confidence 80 and 85):
idioms are learned once and reused, and state can be searched by number. Exception named by both: p keeps
meaningful labels, so "what is this program for" may be easier there.

Consequence: stage 2 tests size and scattering with regular, searchable tangle. A tangled win there does not
carry over to AI-written tangle. A tangled loss would be stronger evidence, though not proof.

Caveat: judge 2 reported seeing context about the experiment, so its authorship guess was not blind. The
readers may have seen the same project notes; check this in the audit.
