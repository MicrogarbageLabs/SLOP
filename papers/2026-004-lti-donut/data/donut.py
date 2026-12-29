"""A deep-fried donut as a linear time-invariant system.

Heat conduction in a torus (tube radius a, ring radius R), finite volumes in
tube coordinates (r, theta), axisymmetric around the hole. theta = +90 deg is
up. Two inputs: temperature around the bottom half and around the top half.
Units: SI, temperatures in deg C.
"""
import numpy as np

BASE = dict(a=0.015, R=0.030, k=0.25, rho=480.0, cp=2700.0, h_oil=300.0, h_air=15.0)
OIL, AIR, DOUGH = 190.0, 25.0, 30.0


class Donut:
    """dT/dt = A T + B [T_bottom, T_top], solved exactly by eigenvectors."""

    def __init__(self, h_bottom, h_top, nr=24, nth=32, shape="torus", **kw):
        p = dict(BASE, **kw)
        a, R, k = p["a"], p["R"], p["k"]
        dr, dth = a / nr, 2 * np.pi / nth
        r = (np.arange(nr) + 0.5) * dr
        th = (np.arange(nth) + 0.5) * dth
        # Distance from the axis of the hole. A straight cylinder has none.
        ring = (lambda rr, tt: R + rr * np.cos(tt)) if shape == "torus" else (lambda rr, tt: R + 0 * rr * tt)
        n = nr * nth
        idx = np.arange(n).reshape(nr, nth)
        rr, tt = np.meshgrid(r, th, indexing="ij")
        self.vol = (rr * ring(rr, tt) * dr * dth).ravel()
        C = p["rho"] * p["cp"] * self.vol
        K = np.zeros((n, n))

        def link(i, j, g):
            np.add.at(K, (i, i), g); np.add.at(K, (j, j), g)
            np.add.at(K, (i, j), -g); np.add.at(K, (j, i), -g)

        rf = np.arange(1, nr) * dr
        rf2, tf2 = np.meshgrid(rf, th, indexing="ij")
        link(idx[:-1].ravel(), idx[1:].ravel(), (k * rf2 * ring(rf2, tf2) * dth / dr).ravel())
        rg, tg = np.meshgrid(r, th + dth / 2, indexing="ij")
        link(idx.ravel(), np.roll(idx, -1, 1).ravel(), (k * ring(rg, tg) * dr / (rg * dth)).ravel())

        h = np.where(np.sin(th) < 0, h_bottom, h_top)
        area = a * ring(np.full(nth, a), th) * dth
        g = area / (dr / (2 * k) + 1 / h)
        s = idx[-1]
        K[s, s] += g
        B = np.zeros((n, 2))
        low = np.sin(th) < 0
        B[s[low], 0] = g[low]
        B[s[~low], 1] = g[~low]

        c = np.sqrt(C)
        lam, V = np.linalg.eigh(K / c[:, None] / c[None, :])
        self.lam, self.p, self.n, self.nth = lam, p, n, nth
        self.fwd = V.T * c               # temperatures -> modes
        self.back = V / c[:, None]       # modes -> temperatures
        self.drive = V.T @ (B / c[:, None])
        # What we look at: the centre of the tube, and the two crusts.
        w = np.zeros((3, n))
        w[0, idx[0]] = 1.0 / nth
        surf = (dr / (2 * k)) / (dr / (2 * k) + 1 / h)   # surface T = (1-f) T_cell + f T_fluid
        self.surf_f = np.array([surf[low].mean(), surf[~low].mean()])
        w[1, s[low]] = 1.0 / low.sum()
        w[2, s[~low]] = 1.0 / low.sum()
        self.w = w
        self.top_cell = s[nth // 4]       # the very top of the donut
        self.surf = surf
        self.mean = self.vol / self.vol.sum()
        self.out = w @ self.back

    def residues(self, output=0):
        """H_i(s) = sum res[m,i] / (s + lam[m])"""
        return self.out[output][:, None] * self.drive

    def advance(self, T, u, dt):
        """Exact step for inputs held constant over dt (zero-order hold)."""
        q = np.exp(-self.lam * dt)
        x = q * (self.fwd @ T) + (1 - q) / self.lam * (self.drive @ np.asarray(u, float))
        return self.back @ x

    def freq(self, f, output=0, common=True):
        s = 2j * np.pi * np.atleast_1d(f)
        res = self.residues(output)
        r = res.sum(1) if common else (res[:, 0] - res[:, 1]) / 2
        return (r / (s[:, None] + self.lam)).sum(1)


def run(models, plan, T0=DOUGH, dt=1.0):
    """plan: list of (model key, [T_bottom, T_top], seconds). Returns t, outputs."""
    T = np.full(models[plan[0][0]].n, float(T0))
    ts, ys, t = [0.0], [models[plan[0][0]].w @ T], 0.0
    for key, u, secs in plan:
        m = models[key]
        x, q = m.fwd @ T, np.exp(-m.lam * dt)
        push = (1 - q) / m.lam * (m.drive @ np.asarray(u, float))
        for _ in range(int(round(secs / dt))):
            x = q * x + push; t += dt
            ts.append(t); ys.append(m.out @ x)
        T = m.back @ x
    return np.array(ts), np.array(ys), T


def two_pole(d):
    """Second-order model with the true slowest pole and its true gain, unit
    DC gain, and zero initial slope. Nothing is fitted."""
    r = d.residues().sum(1)
    big = np.abs(r / d.lam) > 1e-6
    lam1 = d.lam[big][0]
    g1 = (r / d.lam)[big][0]
    return lam1, g1, lam1 * g1 / (g1 - 1)


def difference_equation(lam1, g1, lam2, T):
    """Step-invariant (zero-order hold) z-transform of the two-pole donut:
    H(z) = (b1 z^-1 + b2 z^-2) / (1 + a1 z^-1 + a2 z^-2)"""
    p1, p2, g2 = np.exp(-lam1 * T), np.exp(-lam2 * T), 1 - g1
    b1 = g1 * (1 - p1) + g2 * (1 - p2)
    b2 = -(g1 * (1 - p1) * p2 + g2 * (1 - p2) * p1)
    return b1, b2, -(p1 + p2), p1 * p2


def delayed_two_pole(d, T, core, t, most=40):
    """The same idea behind a delay line of D samples. The slowest pole and its
    gain stay exact, so the second pole follows from D. Only D is chosen, by
    trying each and keeping the smallest worst error on a step."""
    lam1, g1, _ = two_pole(d)
    best = None
    for D in range(0, most):
        g = g1 * np.exp(-lam1 * D * T)
        if g <= 1.0001:
            break
        lam2 = lam1 * g / (g - 1)
        s = np.maximum(t - D * T, 0)
        y = 1 - g * np.exp(-lam1 * s) - (1 - g) * np.exp(-lam2 * s)
        e = np.abs(y - core).max()
        if best is None or e < best[0]:
            best = (e, D, g, lam2)
    return best
