"""Runs every experiment in the paper and writes results/. About half a minute."""
import csv, json, math, os
import numpy as np
from donut import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)
S = {}
alpha = BASE["k"] / (BASE["rho"] * BASE["cp"])


def save(name, head, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)


def J(n, x):  # Bessel function by its integral, no SciPy needed
    t = (np.arange(2000) + 0.5) * np.pi / 2000
    return np.mean(np.cos(n * t - x * np.sin(t)))


def bisect(f, lo, hi, n=80):
    for _ in range(n):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(lo) * f(m) > 0 else (lo, m)
    return (lo + hi) / 2


def cross(t, y, level):
    i = int(np.argmax(y >= level))
    return float(t[i - 1] + (level - y[i - 1]) / (y[i] - y[i - 1]) * (t[i] - t[i - 1])) if y.max() >= level else None


full = Donut(300, 300)            # fully submerged; also the only LTI donut
lam1, g1, lam2 = two_pole(full)

# 1. Checks on the solver
Bi = BASE["h_oil"] * BASE["a"] / BASE["k"]
mu = bisect(lambda x: x * J(1, x) - Bi * J(0, x), 0.1, 2.4048)
cyl = Donut(300, 300, shape="cylinder")
lc = two_pole(cyl)[0]
t = np.arange(0, 601.0)
fine = Donut(300, 300, nr=36, nth=40)
c0 = run({"x": full}, [("x", [OIL, OIL], 600)], dt=5)[1][:, 0]
c1 = run({"x": fine}, [("x", [OIL, OIL], 600)], dt=5)[1][:, 0]
S["checks"] = dict(alpha=alpha, biot=Bi, cylinder_pole_exact=alpha * mu ** 2 / BASE["a"] ** 2,
                   cylinder_pole_solver=float(lc), refine_max_core_change_C=float(np.abs(c0 - c1).max()),
                   dc_gain=float((full.residues().sum(1) / full.lam).sum()))

# 2. Two poles, then two poles and a delay, against all 768
T = 10.0
ts, ys, _ = run({"x": full}, [("x", [OIL, OIL], 900)], dt=T)
wob_rng = np.random.RandomState(2026)
wob = np.repeat(wob_rng.uniform(150, 210, 30), 3)
_, yw, _ = run({"x": full}, [("x", [v, v], T) for v in wob], dt=T)


def iir(coef, u, D=0):
    """The donut, as a difference equation."""
    b1, b2, a1, a2 = coef
    x = np.r_[np.zeros(D), np.asarray(u) - DOUGH]
    y = np.zeros(len(u) + 1)
    for n in range(1, len(y)):
        y[n] = b1 * x[n - 1] - a1 * y[n - 1]
        if n > 1:
            y[n] += b2 * x[n - 2] - a2 * y[n - 2]
    return y + DOUGH


def against(coef, D):
    s1 = np.abs(iir(coef, np.full(90, OIL), D) - ys[:, 0]); s2 = np.abs(iir(coef, wob, D) - yw[:, 0])
    return dict(D=D, b1=coef[0], b2=coef[1], a1=coef[2], a2=coef[3], max_err_step=s1.max(), t_max_err=ts[s1.argmax()], max_err_wander=s2.max())


plain = difference_equation(lam1, g1, lam2, T)
exact = OIL - (OIL - DOUGH) * (g1 * np.exp(-lam1 * ts) + (1 - g1) * np.exp(-lam2 * ts))
_, D, gd, lam2d = delayed_two_pole(full, T, (ys[:, 0] - DOUGH) / (OIL - DOUGH), ts)
late = difference_equation(lam1, gd, lam2d, T)
S["two_pole"] = dict(states=full.n, T=T, tau1=1 / lam1, g1=g1, tau2=1 / lam2, zoh_vs_exact=np.abs(iir(plain, np.full(90, OIL)) - exact).max(), **against(plain, 0))
S["delayed"] = dict(tau1=1 / lam1, tau2=1 / lam2d, g=gd, p1=math.exp(-lam1 * T), p2=math.exp(-lam2d * T), zero=-late[1] / late[0], **against(late, D))
save("step.csv", ["t_s", "core_768", "core_two_pole", "core_two_pole_delay", "crust_768"],
     np.round(np.c_[ts, ys[:, 0], iir(plain, np.full(90, OIL)), iir(late, np.full(90, OIL), D), ys[:, 1]], 4).tolist())
S["tau_h1100"] = 1 / two_pole(Donut(1100, 1100))[0]

# 3. The donut as an audio filter
f = np.logspace(-5, -2, 121)
H = np.abs(full.freq(f))
H2 = np.abs(gd * lam1 / (2j * np.pi * f + lam1) + (1 - gd) * lam2d / (2j * np.pi * f + lam2d))
save("bode.csv", ["f_Hz", "dB_768", "dB_two_pole"], np.c_[f, 20 * np.log10(H), 20 * np.log10(H2)].tolist())
fc = bisect(lambda x: abs(full.freq(x)[0]) - 2 ** -0.5, 1e-5, 1e-1)


def cyl_db(freq):  # exact straight cylinder, large-argument I0 and I1
    x = np.sqrt(2j * np.pi * freq / alpha) * BASE["a"]
    lnI = x.real - 0.5 * math.log(2 * math.pi * abs(x))
    return 20 / math.log(10) * (math.log(Bi) - lnI - math.log(abs(Bi * (1 + 1 / (8 * x)) + x * (1 - 3 / (8 * x)))))


S["audio"] = dict(cutoff_Hz=float(fc), cutoff_period_min=1 / float(fc) / 60, db_20Hz=cyl_db(20.0), db_440Hz=cyl_db(440.0),
                  check_0p01Hz_exact_vs_solver=[cyl_db(0.01), float(20 * np.log10(H[-1]))])

# 4. Flipping
eq = {"L": full}
sw = {"A": Donut(300, 15), "B": Donut(15, 300)}     # A: bottom in oil. B: top in oil.
rows = []
for total in (120, 300, 600):
    half = total // 2
    _, n1, e1 = run(eq, [("L", [OIL, AIR], total)])
    _, n2, e2 = run(eq, [("L", [OIL, AIR], half), ("L", [AIR, OIL], total - half)])
    tt, m1, _ = run(sw, [("A", [OIL, AIR], total)])
    _, m2, _ = run(sw, [("A", [OIL, AIR], half), ("B", [AIR, OIL], total - half)])
    rows.append(dict(total=total, lti_core=float(n1[-1, 0]), lti_flip_max=float(np.abs(n1[:, 0] - n2[:, 0]).max()),
                     sw_core_noflip=float(m1[-1, 0]), sw_core_flip=float(m2[-1, 0]),
                     sw_flip_max=float(np.abs(m1[:, 0] - m2[:, 0]).max()),
                     sw_crust_noflip=m1[-1, 1:].tolist(), sw_crust_flip=m2[-1, 1:].tolist(),
                     lti_crust_noflip=n1[-1, 1:].tolist(), lti_crust_flip=n2[-1, 1:].tolist()))
    if total == 300:
        save("flip.csv", ["t_s", "lti_core_noflip", "lti_core_flip", "real_h_core_noflip", "real_h_core_flip",
                          "real_h_bottom_flip", "real_h_top_flip"],
             np.round(np.c_[tt, n1[:, 0], n2[:, 0], m1[:, 0], m2[:, 0], m2[:, 1], m2[:, 2]], 6).tolist())
S["flip"] = rows
# published doughnut: 180 C oil, 180 s, flipped halfway, top crust about 42 C before the flip
_, m2, _ = run(sw, [("A", [180, AIR], 90), ("B", [AIR, 180], 90)])
A = sw["A"]; Tt = A.advance(np.full(A.n, DOUGH), [180, AIR], 90.0)
f_top = A.surf[A.nth // 4]
tops = [(1 - f_top) * Tt[A.top_cell] + f_top * AIR]
Tt = sw["B"].advance(Tt, [AIR, 180], 90.0); f_top = sw["B"].surf[A.nth // 4]
tops.append((1 - f_top) * Tt[A.top_cell] + f_top * 180)
S["very_top"] = [float(v) for v in tops]
S["published_flip"] = dict(float_steady_core={o: [(o + AIR) / 2, float(sw["A"].w[0] @ sw["A"].advance(np.zeros(full.n), [o, AIR], 1e6))] for o in (150, 165, 180)}, core_40s=m2[40, 0], top_crust_at_flip=m2[90, 2], top_crust_end=m2[-1, 2], core_end=m2[-1, 0])
rng = np.random.RandomState(1)
# many flips, random times
tm = 0; Tm = np.full(full.n, DOUGH); Tn = Tm.copy(); worst = 0
side = 0
for _ in range(100):
    dt = rng.uniform(1, 8); side ^= rng.randint(2)
    Tm = full.advance(Tm, [OIL, AIR] if side else [AIR, OIL], dt); Tn = full.advance(Tn, [OIL, AIR], dt)
    worst = max(worst, abs(full.w[0] @ (Tm - Tn)))
S["flip_random_100_max_C"] = float(worst)
rd = full.out[1] * (full.drive[:, 0] - full.drive[:, 1]) / 2
rcm = full.out[1] * full.drive.sum(1)
anti = np.abs(full.drive.sum(1)) < 1e-9 * np.abs(full.drive).max()
S["flip_pole"] = dict(common=float(lam1), difference=float(full.lam[anti & (np.abs(rd / full.lam) > 1e-6)][0]))
S["flip_pole"]["ratio"] = S["flip_pole"]["difference"] / S["flip_pole"]["common"]
S["flip_pole"]["tau"] = 1 / S["flip_pole"]["difference"]
sens = []
for name, kw, ha, ho in [("as above", {}, 15, 300), ("h_air 5", {}, 5, 300), ("h_air 50", {}, 50, 300), ("h_air 150", {}, 150, 300), ("h_oil 1100", {}, 15, 1100),
                     ("a 10 mm", dict(a=0.010), 15, 300), ("a 20 mm", dict(a=0.020), 15, 300), ("k 0.5", dict(k=0.5), 15, 300)]:
    m = {"A": Donut(ho, ha, 24, 16, **kw), "B": Donut(ha, ho, 24, 16, **kw)}
    q1 = run(m, [("A", [OIL, AIR], 300)])[1][:, 0]; q2 = run(m, [("A", [OIL, AIR], 150), ("B", [AIR, OIL], 150)])[1][:, 0]
    sens.append([name, float(q1[-1]), float(q2[-1]), float(np.abs(q1 - q2).max())])
S["flip_sensitivity"] = sens

# 5. What is the hole for?
V = 2 * math.pi ** 2 * BASE["R"] * BASE["a"] ** 2
rs = (3 * V / (4 * math.pi)) ** (1 / 3)
bis = BASE["h_oil"] * rs / BASE["k"]
roots = [bisect(lambda x: x * math.cos(x) - (1 - bis) * math.sin(x), n * math.pi + 1e-9 if n else 1e-3, (n + 1) * math.pi - 1e-9) for n in range(60)]
tt = np.arange(1, 5001.0)
ball = np.array([OIL - (OIL - DOUGH) * sum(4 * (math.sin(m) - m * math.cos(m)) / (2 * m - math.sin(2 * m)) * math.exp(-alpha * m * m * q / rs ** 2) for m in roots) for q in tt])
tf, yf, _ = run({"x": full}, [("x", [OIL, OIL], 600)]); tc, yc, _ = run({"x": cyl}, [("x", [OIL, OIL], 600)])
# a solid disc of the same volume and thickness: slab response times cylinder response
rd2 = math.sqrt(V / (math.pi * 2 * BASE["a"])); bs = BASE["h_oil"] * BASE["a"] / BASE["k"]; bc = BASE["h_oil"] * rd2 / BASE["k"]
sr = [bisect(lambda x: x * math.sin(x) - bs * math.cos(x), n * math.pi + 1e-9, (n + .5) * math.pi) for n in range(30)]
xs = np.linspace(1e-3, 60, 1500); q = [x * J(1, x) - bc * J(0, x) for x in xs]
cr_ = [bisect(lambda x: x * J(1, x) - bc * J(0, x), xs[i], xs[i + 1], 40) for i in range(len(xs) - 1) if q[i] * q[i + 1] < 0]
cw = [2 * J(1, m) / (m * (J(0, m) ** 2 + J(1, m) ** 2)) for m in cr_]
disc = np.array([OIL - (OIL - DOUGH) * sum(4 * math.sin(m) / (2 * m + math.sin(2 * m)) * math.exp(-alpha * m * m * u / BASE["a"] ** 2) for m in sr)
                 * sum(w * math.exp(-alpha * m * m * u / rd2 ** 2) for m, w in zip(cr_, cw)) for u in tt])
S["hole"] = dict(disc_radius_mm=rd2 * 1e3, disc_tau=1 / (alpha * (sr[0] ** 2 / BASE["a"] ** 2 + cr_[0] ** 2 / rd2 ** 2)), t93_disc=cross(tt, disc, 93), ball_radius_mm=rs * 1e3, ball_tau=rs ** 2 / alpha / roots[0] ** 2, donut_tau=1 / float(lam1), cylinder_tau=1 / float(lc),
                 t93_donut=cross(tf, yf[:, 0], 93), t93_cylinder=cross(tc, yc[:, 0], 93), t93_ball=cross(tt, ball, 93),
                 curvature=[dict(R_mm=R * 1e3, tau=1 / float(two_pole(Donut(300, 300, R=R))[0])) for R in (0.016, 0.02, 0.03, 0.06, 0.3)])

# 6. Deadbeat frying: 95 C at the centre in the fewest samples, forever
def deadbeat(T, target=95.0):
    d10 = D * 10.0                       # same dead time, whatever the sample period
    b1, b2, a1, a2 = difference_equation(lam1, gd, lam2d, T)
    d = (target - DOUGH) / (b1 + b2)
    return [DOUGH + d, DOUGH + d * (1 + a1), DOUGH + d * (1 + a1 + a2)], d10

rows = []
for T in (10, 20, 30, 60, 90, 120, 180, 240):
    u, dead = deadbeat(T)
    tt, y, _ = run({"x": full}, [("x", [v, v], T) for v in u[:2]] + [("x", [u[2]] * 2, 1200)])
    after = y[tt >= 2 * T + dead, 0]
    rows.append(dict(T=T, u0=u[0], u1=u[1], hold=u[2], due_s=2 * T + dead, core_max=y[:, 0].max(), after_min=after.min(), after_max=after.max(), crust_max=y[:, 1].max(), crust_min=y[1:, 1].min()))
    if T == 60:
        save("deadbeat60.csv", ["t_s", "core", "crust"], np.round(np.c_[tt, y[:, 0], y[:, 1]], 4).tolist())
S["deadbeat"] = rows
S["deadbeat_T_first_above_absolute_zero"] = bisect(lambda T: deadbeat(T)[0][1] + 273.15, 5, 400)

# 7. Forward Euler
S["euler"] = dict(first_model_limit_s=2 / float(lam2), two_pole_limit_s=2 / float(lam2d), full_limit_s=2 / float(full.lam.max()))
y1 = 0.0; y2 = 0.0; eu = []
for n in range(12):
    y1 += 240 * lam1 * (gd * 160 - y1); y2 += 240 * lam2d * ((1 - gd) * 160 - y2); eu.append(DOUGH + y1 + y2)
S["euler"]["core_at_T240"] = [float(v) for v in eu]

# 8. Against a real donut: 30 to 119 C in 120 s at 190.6 C
def core120(**kw):
    d = Donut(300, 300, nr=20, nth=12, **kw); return float(d.w[0] @ d.advance(np.full(d.n, 30.0), [190.6, 190.6], 120.0))
rows = []
for a in (0.010, 0.0125, 0.015, 0.0175):
    m = bisect(lambda q: core120(a=a, k=BASE["k"] * q) - 119, 0.5, 40, 20)
    rows.append(dict(a_mm=a * 1e3, core120=core120(a=a), k_multiplier=m))
S["reality"] = rows
# the same, floating, flipped at 60 s, with realistic air
def float120(**kw):
    m1, m2 = Donut(300, 15, 20, 12, **kw), Donut(15, 300, 20, 12, **kw)
    return float(m2.w[0] @ m2.advance(m1.advance(np.full(m1.n, 30.0), [190.6, AIR], 60.0), [AIR, 190.6], 60.0))
S["reality_floating"] = dict(core120=float120(), k_multiplier=bisect(lambda q: float120(k=BASE["k"] * q) - 119, 1, 20, 12),
                             radius_needed_mm=1e3 * bisect(lambda a: float120(a=a) - 119, 0.004, 0.015, 12))
# the ring that the published 76.2 mm cutter with a 25.4 mm hole would give, if it puffed up round
S["published_size_floating"] = {f"k={k}": float120(a=0.0127, R=0.0254, k=k) for k in (0.25, 0.37)}
S["base_size_k0.37"] = dict(floating=float120(k=0.37), submerged=core120(k=0.37))
rows = []
for k in (0.15, 0.25, 0.40, 0.25 * 2.83):
    m = Donut(300, 300, 24, 12, k=k); t1, y1_, _ = run({"x": m}, [("x", [1, 1], 900)], T0=0)
    er, dd, _, _ = delayed_two_pole(m, 1.0, y1_[:, 0], t1, 200)
    rows.append(dict(k=k, cutoff_mHz=1e3 * bisect(lambda x: abs(m.freq(x)[0]) - 2 ** -.5, 1e-5, 1e-1, 40), delay_s=dd, err_C=160 * er))
S["conductivity"] = rows
S["reality_radius_needed_mm"] = 1e3 * bisect(lambda a: core120(a=a) - 119, 0.004, 0.015, 20)

text = json.dumps(S, indent=1, default=float)
open(os.path.join(OUT, "summary.json"), "w").write(text)
print(text)
