"""Brukerdefinert resultatmodell for alle kamper utenom Brann sine.

P(hjemmeseier) = 0.45, P(uavgjort) = 0.20, P(borteseier) = 0.35.
Seiersmargin 1/2/3/4 mål med sannsynlighet 0.4/0.3/0.2/0.1. Uavgjort = 2-2.
Margin alene bestemmer ikke målene (som teller i tiebreak), så to varianter:
  "m-0"     : vinneren scorer m, taperen 0     (1-0, 2-0, 3-0, 4-0)
  "(m+1)-1" : vinneren scorer m+1, taperen 1   (2-1, 3-1, 4-1, 5-1)
Brann sine to kamper låses til hvert av de 9x9 mulige utfallene i samme modell;
utfallene vektes med den samme fordelingen når de slås sammen til kategorier.

Bruk: python3 custom.py [N]   (skriver custom_report.md)
"""
import sys

import numpy as np

import sim
from sim import FA, FH, FMD, IDX, NF, T, TEAMS, keys, positions

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
P_H, P_D, P_A = 0.45, 0.20, 0.35
MARGINS, P_M = np.array([1, 2, 3, 4]), np.array([0.4, 0.3, 0.2, 0.1])
VARIANTS = {"m-0": 0, "(m+1)-1": 1}
B = IDX["Brann"]
F5 = int(np.where((FH == B) & (FMD == 5))[0][0])   # Brann - Braga (H)
F6 = int(np.where((FA == B) & (FMD == 6))[0][0])   # Gent - Brann (A)

# Utfall for én kamp, sett fra hjemmelaget: (hjemmemål, bortemål, sannsynlighet)
def outcomes(loser_goals):
    out = [(2, 2, P_D)]
    for m, pm in zip(MARGINS, P_M):
        out.append((m + loser_goals, loser_goals, P_H * pm))
        out.append((loser_goals, m + loser_goals, P_A * pm))
    return out


def sample(rng, loser_goals):
    u = rng.random((N, NF))
    m = rng.choice(MARGINS, size=(N, NF), p=P_M)
    hg = np.where(u < P_H, m + loser_goals, np.where(u < P_H + P_D, 2, loser_goals))
    ag = np.where(u < P_H, loser_goals, np.where(u < P_H + P_D, 2, m + loser_goals))
    return hg.astype(np.int64), ag.astype(np.int64)


def run(variant, loser_goals, seed=20261207):
    rng = np.random.default_rng(seed)
    hg, ag = sample(rng, loser_goals)
    # Hele tabellen (Brann sine kamper trekkes fra samme fordeling)
    k, pts, *_ = keys(hg, ag)
    pos = positions(k)
    full = {"top8": (pos <= 8).mean(0), "top16": (pos <= 16).mean(0),
            "top24": (pos <= 24).mean(0), "mean_pts": pts.mean(0), "mean_pos": pos.mean(0)}
    # Brann-rutenett: 9 x 9 låste utfall
    grid = []
    above_44 = np.zeros(T)  # hvem ender over Brann ved to tap, samlet -4 (vektet)
    w_44 = 0.0
    for h5, a5, p5 in outcomes(loser_goals):            # Brann (H) - Braga
        for h6, a6, p6 in outcomes(loser_goals):        # Gent (H) - Brann
            hg[:, F5], ag[:, F5], hg[:, F6], ag[:, F6] = h5, a5, h6, a6
            kk, *_ = keys(hg, ag)
            rank = 1 + (kk > kk[:, [B]]).sum(1)
            b_gf, b_ga = h5 + a6, a5 + h6
            grid.append(dict(b5=h5, c5=a5, b6=a6, c6=h6, w=p5 * p6,
                             t8=(rank <= 8).mean(), t16=(rank <= 16).mean(),
                             t24=(rank <= 24).mean()))
            if h5 < a5 and a6 < h6 and (b_gf - b_ga) == -4:
                above_44 += p5 * p6 * (kk > kk[:, [B]]).mean(0)
                w_44 += p5 * p6
    return full, grid, (above_44 / w_44 if w_44 else None)


def res(b, c):
    return 1 if b > c else (0 if b == c else -1)


def wavg(rows, key):
    w = sum(r["w"] for r in rows)
    return sum(r["w"] * r[key] for r in rows) / w if w else float("nan")


pct = lambda x: f"{100 * x:.1f}"
L = []
out = {v: run(v, lg) for v, lg in VARIANTS.items()}
main = "m-0"
full, grid, threat = out[main]

L.append("# Conference League 2026/27 — brukerdefinert resultatmodell\n")
L.append("Alle kamper utenom Brann sine: **45 % hjemmeseier, 20 % uavgjort, 35 % borteseier**. "
         "Seiersmargin 1/2/3/4 mål med 40/30/20/10 %. Uavgjort ender alltid 2-2. "
         f"{N:,} simuleringer per variant (fast seed).".replace(f"{N:,}", f"{N:,}".replace(",", "\u00a0")))
L.append("\nOppgaven sier ikke hvor mange mål taperen scorer, og det betyr noe for målforskjell vs. "
         "mål scoret i tiebreak. Hovedtallene bruker **vinneren scorer marginen, taperen 0** "
         "(1-0, 2-0, 3-0, 4-0). Varianten **taperen scorer 1** (2-1 … 5-1) vises til sammenligning.\n")
L.append("Brann sine kamper er låst til hvert mulig utfall i samme modell og slått sammen med samme "
         "sannsynligheter (Brann–Braga: Brann er hjemmelag; Gent–Brann: Gent er hjemmelag).\n")

L.append("## 1. Tabellprognose (hovedvariant)\n")
L.append("| # | Lag | Snittpoeng | Topp 8 % | 9–24 % | Ute % |")
L.append("|---|---|---|---|---|---|")
for r, i in enumerate(np.argsort(full["mean_pos"]), 1):
    L.append(f"| {r} | {TEAMS[i]} | {full['mean_pts'][i]:.1f} | {pct(full['top8'][i])} | "
             f"{pct(full['top24'][i] - full['top8'][i])} | {pct(1 - full['top24'][i])} |")

L.append("\n## 2. Brann totalt (Brann sine kamper i samme fordeling)\n")
L.append("| Variant | Topp 8 % | Topp 16 % | Topp 24 % |")
L.append("|---|---|---|---|")
for v in VARIANTS:
    g = out[v][1]
    L.append(f"| {v} | {pct(wavg(g, 't8'))} | {pct(wavg(g, 't16'))} | {pct(wavg(g, 't24'))} |")

lab = {1: "S", 0: "U", -1: "T"}
L.append("\n## 3. Brann etter utfall (Braga hjemme, Gent borte)\n")
L.append("| Braga | Gent | Sanns. % | Topp 8 % | Topp 16 % | Topp 24 % | Topp 24 % (taper scorer 1) |")
L.append("|---|---|---|---|---|---|---|")
for a in (1, 0, -1):
    for b in (1, 0, -1):
        sel = lambda g: [r for r in g if res(r["b5"], r["c5"]) == a and res(r["b6"], r["c6"]) == b]
        rows = sel(grid)
        L.append(f"| {lab[a]} | {lab[b]} | {pct(sum(r['w'] for r in rows))} | {pct(wavg(rows, 't8'))} | "
                 f"{pct(wavg(rows, 't16'))} | {pct(wavg(rows, 't24'))} | {pct(wavg(sel(out['(m+1)-1'][1]), 't24'))} |")

L.append("\n## 4. To tap — etter samlet målforskjell i de to kampene\n")
L.append("| Samlet MF | Topp 24 % (taper 0 mål) | Topp 24 % (taper 1 mål) |")
L.append("|---|---|---|")
for tgd in range(-2, -9, -1):
    vals = []
    for v in VARIANTS:
        rows = [r for r in out[v][1] if r["b5"] < r["c5"] and r["b6"] < r["c6"]
                and r["b5"] - r["c5"] + r["b6"] - r["c6"] == tgd]
        vals.append(pct(wavg(rows, "t24")))
    hl = "**" if tgd == -4 else ""
    L.append(f"| {hl}{tgd:+d}{hl} | {hl}{vals[0]}{hl} | {hl}{vals[1]}{hl} |")

L.append("\n### 4b. To tap, samlet -4: hver kombinasjon (hovedvariant)\n")
L.append("| Brann–Braga | Gent–Brann | Topp 24 % |")
L.append("|---|---|---|")
for r in grid:
    if r["b5"] < r["c5"] and r["b6"] < r["c6"] and r["b5"] - r["c5"] + r["b6"] - r["c6"] == -4:
        L.append(f"| {r['b5']}-{r['c5']} | {r['c6']}-{r['b6']} | {pct(r['t24'])} |")

L.append("\n## 5. Poeng hentet × samlet MF → topp 24 % (hovedvariant)\n")
cols = list(range(-8, 9))
pts_of = lambda b, c: 3 if b > c else (1 if b == c else 0)
L.append("| Poeng \\ MF | " + " | ".join(f"{c:+d}" for c in cols) + " |")
L.append("|---" * (len(cols) + 1) + "|")
for p in (0, 1, 2, 3, 4, 6):
    cells = []
    for c in cols:
        rows = [r for r in grid if pts_of(r["b5"], r["c5"]) + pts_of(r["b6"], r["c6"]) == p
                and r["b5"] - r["c5"] + r["b6"] - r["c6"] == c]
        cells.append(pct(wavg(rows, "t24")) if rows else "—")
    L.append(f"| {p} | " + " | ".join(cells) + " |")

L.append("\n## 6. Hvem ender over Brann ved to tap og samlet -4? (hovedvariant)\n")
L.append("| Lag | Ender over Brann % |")
L.append("|---|---|")
for i in np.argsort(-threat):
    if i != B and 0.01 <= threat[i] < 0.995:
        L.append(f"| {TEAMS[i]} | {pct(threat[i])} |")
L.append(f"\nLag som alltid (≥ 99,5 %) ender over: "
         + ", ".join(TEAMS[i] for i in np.argsort(-threat) if i != B and threat[i] >= 0.995) + ".")

open("custom_report.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
