"""Corrupts hello world in memory and records what it does in the jail.

    python fuzz.py EXPERIMENT PROGRAM     one of: every, single, executed, dose
    python fuzz.py repeat PROGRAM         runs 300 mutants twice and compares
    python fuzz.py shortcut PROGRAM       checks the reasoning in trace()

Writes results/EXPERIMENT_PROGRAM.csv. Seeded, so it is repeatable.
"""
import csv, os, random, sys, time
from collections import Counter
from multiprocessing import Pool
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
import jail

HERE = os.path.dirname(os.path.abspath(__file__))
WORKERS = int(os.environ.get("WORKERS") or max(1, (os.cpu_count() or 2) * 3 // 4))
DOSES = [1, 3, 10, 30, 100, 300, 1000, 3000, 10000, 30000]
data, limit, touched = None, 0, None


def init(prog, seen=None):
    global data, limit, touched
    touched = seen
    data = open(os.path.join(HERE, "bin", "hello_" + prog), "rb").read()
    limit = 100000 if prog == "asm" else 3000000


def trace(prog):
    """File offsets the healthy program (executes, touches in any way).

    A program can only notice a flipped bit by running or reading it, or by the
    loader or a system call reading it for it. If no flipped bit is touched, the
    mutant takes exactly the healthy program's path."""
    init(prog)
    j, code, reads = jail.Jail(data, 10 ** 8), {}, set()
    j.uc.hook_add(UC_HOOK_CODE, lambda uc, addr, size, _: code.__setitem__(addr, size))
    j.uc.hook_add(UC_HOOK_MEM_READ, lambda uc, t, addr, size, v, _: reads.add((addr, size)))
    real = j.uc.mem_read
    j.uc.mem_read = lambda addr, size: (reads.add((addr, size)), real(addr, size))[1]
    j.run()
    phoff, phnum = jail.struct.unpack_from("<Q", data, 32)[0], jail.struct.unpack_from("<H", data, 56)[0]
    segs = []
    for i in range(phnum):
        t, _, o, va, _, fsz, _, _ = jail.struct.unpack_from("<IIQQQQQQ", data, phoff + 56 * i)
        if t == 1:                       # whole pages of the file are mapped
            lo = va & ~4095
            segs.append((lo, min(jail.align(va + fsz) - lo, len(data) - (o - va + lo)), o - va + lo))
    where = lambda spans: {a + k - va + o for a, n in spans for k in range(n)
                           for va, size, o in segs if va <= a + k < va + size}
    ran = where(code.items())
    return ran, ran | where(reads) | set(range(phoff + 56 * phnum))


def mutant(bits):
    m = bytearray(data)
    for b in bits:
        m[b >> 3] ^= 1 << (b & 7)
    return m


def work(job):
    dose, bits = job
    r = jail.run(mutant(bits), limit)
    # Checking alignment is slow, so only survivors that could differ get it.
    if r["end"] == "exit" or r["out"]:
        if r["end"] != "hang" and any(b >> 3 in touched for b in bits):
            r = jail.run(mutant(bits), limit, strict=True)
    return [dose, bits[0] if dose == 1 else "", jail.classify(r), r["detail"],
            " ".join("%s:%d" % x for x in sorted(r["refused"].items())),
            len(r["out"]), repr(r["out"][:80]), repr(r["err"][:120])]


def jobs(exp, prog):
    rng = random.Random("SLOP 2026-003 %s %s" % (exp, prog))
    nbits = len(data) * 8
    if exp == "every":
        return [(1, [b]) for b in range(nbits)]
    if exp == "single":
        return [(1, [rng.randrange(nbits)]) for _ in range(10000)]
    if exp == "executed":
        code = sorted(trace(prog)[0])
        print(prog, "executes", len(code), "of", len(data), "bytes")
        every = [o * 8 + k for o in code for k in range(8)]
        return [(1, [b]) for b in (every if len(every) < 10000 else rng.sample(every, 10000))]
    if exp == "dose":
        return [(k, rng.sample(range(nbits), k)) for k in DOSES if k <= nbits for _ in range(400)]


def main(exp, prog):
    t = time.time()
    seen = frozenset(trace(prog)[1])
    init(prog)
    if exp == "repeat":
        todo = jobs("dose", prog)[::13][:300]
        with Pool(WORKERS, init, (prog, seen), 200) as p:
            a, b = p.map(work, todo, 4), p.map(work, todo, 4)
        print(prog, "repeat: %d of %d identical" % (sum(x == y for x, y in zip(a, b)), len(a)))
        return
    if exp == "shortcut":
        todo = [j for j in jobs("single", prog) if j[1][0] >> 3 not in seen][:300]
        with Pool(WORKERS, init, (prog, range(len(data))), 200) as p:
            n = sum(r[2] == "perfect" for r in p.map(work, todo, 4))
        print(prog, "untouched-byte mutants that are perfect under full checks: %d of %d" % (n, len(todo)))
        return
    todo = jobs(exp, prog)
    with Pool(WORKERS, init, (prog, seen), 200) as p:
        rows = list(p.imap(work, todo, 8))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "%s_%s.csv" % (exp, prog)), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("bits_flipped bit outcome detail refused_calls out_len stdout stderr".split())
        w.writerows(rows)
    print("%s %s: %d mutants in %.0fs" % (exp, prog, len(rows), time.time() - t),
          dict(Counter(r[2] for r in rows)))


if __name__ == "__main__":
    main(*sys.argv[1:])
