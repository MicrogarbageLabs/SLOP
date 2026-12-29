"""Draws figures/*.svg from results/*.csv. Plain Python."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
W, H, L, R, TOP, BOT = 760, 400, 56, 190, 58, 46


def col(name):
    rows = list(csv.DictReader(open(os.path.join(HERE, "results", name))))
    return {k: [float(r[k]) for r in rows] for k in rows[0]}


def chart(out, title, desc, xmax, xstep, ymin, ymax, ystep, lines, xlabel="Seconds in the oil"):
    X = lambda v: L + (W - L - R) * v / xmax
    Y = lambda v: H - BOT - (H - TOP - BOT) * (v - ymin) / (ymax - ymin)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="13" role="img">',
         f'<title>{title}</title><desc>{desc}</desc><rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="16" y="24" font-size="16" font-weight="600" fill="{INK}">{title}</text>',
         f'<text x="16" y="44" fill="{SOFT}">Temperature, °C</text>']
    v = ymin
    while v <= ymax:
        s.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end" fill="{SOFT}">{v}</text>')
        v += ystep
    v = 0
    while v <= xmax:
        s.append(f'<text x="{X(v):.1f}" y="{H-BOT+18}" text-anchor="middle" fill="{SOFT}">{v}</text>'); v += xstep
    s.append(f'<text x="{(L+W-R)/2}" y="{H-8}" text-anchor="middle" fill="{SOFT}">{xlabel}</text>')
    for xs, ys, color, dash, label, dy in lines:
        pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(xs, ys) if a <= xmax)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{2 if not dash else 3}" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + '/>')
        yl = Y([b for a, b in zip(xs, ys) if a <= xmax][-1]) + dy
        s.append(f'<line x1="{W-R+8}" x2="{W-R+26}" y1="{yl:.1f}" y2="{yl:.1f}" stroke="{color}" stroke-width="3"' + (f' stroke-dasharray="{dash}"' if dash else "") + f'/><text x="{W-R+32}" y="{yl+4:.1f}" fill="{INK}">{label}</text>')
    open(os.path.join(HERE, "..", "figures", out), "w", encoding="utf-8").write("\n".join(s + ["</svg>\n"]))


d = col("step.csv")
chart("step.svg", "The centre of a donut, three ways", "Core temperature against time for the 768-cell donut, two poles alone, and two poles with a delay.",
      600, 100, 0, 200, 50, [
          (d["t_s"], d["core_two_pole"], ORANGE, "", "Two poles", 20),
          (d["t_s"], d["core_768"], BLUE, "", "768 cells", -20),
          (d["t_s"], d["core_two_pole_delay"], AQUA, "9 9", "Two poles + delay", 0)])
d = col("flip.csv")
chart("flip.svg", "Flipping at 150 seconds, seen from the centre", "Core temperature with and without a flip, for the LTI donut and for one whose top side is in air.",
      300, 50, 20, 100, 20, [
          (d["t_s"], d["lti_core_noflip"], BLUE, "", "LTI, not flipped", 14),
          (d["t_s"], d["lti_core_flip"], AQUA, "9 9", "LTI, flipped", 32),
          (d["t_s"], d["real_h_core_noflip"], INK, "", "Not LTI, not flipped", -4),
          (d["t_s"], d["real_h_core_flip"], ORANGE, "", "Not LTI, flipped", -8)])
d = col("deadbeat60.csv")
oil = [425.969, 6.816, 95.0]
chart("deadbeat.svg", "Deadbeat frying, one decision per minute", "Oil temperature steps from 426 to 7 to 95 degrees while the core rises to 95 and stays.",
      360, 60, 0, 450, 50, [
          ([0, 60, 60, 120, 120, 360], [oil[0], oil[0], oil[1], oil[1], oil[2], oil[2]], ORANGE, "", "Oil", -24),
          (d["t_s"][1:], d["crust"][1:], AQUA, "", "Crust", -6),
          (d["t_s"], d["core"], BLUE, "", "Centre", 14)])
