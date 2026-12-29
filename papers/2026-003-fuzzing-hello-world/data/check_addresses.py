"""Does Unicorn wrongly accept addresses a real x86-64 CPU would fault on?
Reruns executed-code mutants, watching every memory access and basic block for
non-canonical addresses, and counts runs the jail did not call a crash there."""
import sys, csv
from collections import Counter
from multiprocessing import Pool
from unicorn import *
import fuzz, jail

def w(job):
    j = jail.Jail(fuzz.mutant(job[1]), fuzz.limit); bad = []
    def mem(uc, t, a, n, v, _):
        if 1 << 47 <= a < (1 << 64) - (1 << 47) and not bad:
            bad.append("data"); j.stop("crash", "non-canonical")
    def blk(uc, a, n, _):
        if 1 << 47 <= a < (1 << 64) - (1 << 47) and not bad:
            bad.append("code"); j.stop("crash", "non-canonical")
    j.uc.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, mem); j.uc.hook_add(UC_HOOK_BLOCK, blk)
    j.run()
    return bad[0] if bad else ""

if __name__ == "__main__":
    prog, n = sys.argv[1], int(sys.argv[2]); fuzz.init(prog)
    exp = "every" if prog == "asm" else "executed"
    jobs = fuzz.jobs(exp, prog)[:n]
    old = [r["outcome"] for r in csv.DictReader(open("results/%s_%s.csv" % (exp, prog)))][:n]
    with Pool(12, fuzz.init, (prog,), 200) as p:
        new = p.map(w, jobs, 8)
    print(prog, n, "touched non-canonical addresses:", Counter((b, o) for b, o in zip(new, old) if b))
