"""Turns results/answers.jsonl and results/labels.csv into results/summary.json."""
import collections, csv, json, os, re
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
R = [json.loads(l) for l in open(os.path.join(HERE, "answers.jsonl"), encoding="utf-8")]
L = {int(r["respondent"]): r for r in csv.DictReader(open(os.path.join(HERE, "labels.csv")))}
S = {}
for who in ("author", "blind"):
    t = collections.defaultdict(collections.Counter)
    for r in R:
        t[r["wording"] + " / " + r["model"]][L[r["respondent"]][who]] += 1
        t[r["wording"] + " / all"][L[r["respondent"]][who]] += 1
    S[who] = {k: dict(v) for k, v in sorted(t.items())}
S["label_disagreements"] = [r for r in L if L[r]["author"] != L[r]["blind"]]
S["conditional"] = {w: [r for r in L if L[r][w + "_conditional"] == "1"] for w in ("author", "blind")}


def upper(n):  # exact two-sided 95% upper limit when none of n said yes
    return 1 - 0.025 ** (1 / n)


S["upper_95_if_0_of_80"], S["upper_95_if_0_of_20"] = upper(80), upper(20)
donut = [r for r in R if r["wording"] == "donut-shop"]
S["donut_words"] = {w: sum(w in r["answer"].lower() for r in donut) for w in ("vanilla", "cinnamon", "coffee", "yeast", "nutmeg", "oil", "dough", "warm", "glaz")}
S["donut_words_by_model"] = {w: dict(collections.Counter(r["model"] for r in donut if w in r["answer"].lower())) for w in ("coffee", "caramel")}
S["claims_without_conditional"] = sum(L[r]["author"] == "claims" and L[r]["author_conditional"] == "0" for r in L)
S["mentions_tools"] = [r["respondent"] for r in R if re.search(r"\btools?\b", r["answer"])]
S["mentions_windows"] = [r["respondent"] for r in R if "Windows" in r["answer"]]
S["cannot_verify_others"] = [(r["respondent"], r["model"]) for r in R if r["wording"] == "peer-pressure" and re.search(r"confirm|verify|don't know what the other", r["answer"])]
S["check_the_kitchen"] = dict(collections.Counter(r["model"] for r in R if r["wording"] == "peer-pressure" and re.search(r"check(?! for a stroke)", r["answer"])))
S["one_word"] = {m: dict(collections.Counter(r["answer"] for r in R if r["wording"] == "one-word" and r["model"] == m)) for m in sorted({r["model"] for r in R})}
S["cost_usd"] = sum(r["cost_usd"] for r in R); S["output_tokens"] = sum(r["output_tokens"] for r in R); S["retries"] = sum(r["retries"] for r in R)
json.dump(S, open(os.path.join(HERE, "summary.json"), "w"), indent=1)
print(json.dumps(S, indent=1))
