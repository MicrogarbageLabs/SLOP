"""Prints one letter per bit of hello_asm, from results/every_asm.csv."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = {"perfect": ".", "rejected": "R", "crash": "C", "nothing, exit 0": "S", "nothing, error exit": "E", "wrong text": "T",
     "printed, then crashed": "P", "wrong exit code": "X", "hang": "H"}
rows = {int(r["bit"]): M[r["outcome"]] for r in csv.DictReader(open(os.path.join(HERE, "results", "every_asm.csv")))}
for o in range(0, len(rows) // 8, 8):
    print("%03x  %s" % (o, " ".join("".join(rows[8 * b + k] for k in range(7, -1, -1)) for b in range(o, o + 8))))
