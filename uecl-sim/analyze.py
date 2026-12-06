"""Turn results.json into report tables (markdown on stdout)."""
import json
from collections import defaultdict

import numpy as np

R = json.load(open("results.json"))
TEAMS = R["teams"]; MODELS = list(R["models"])
B = TEAMS.index("Brann")
pct = lambda x: f"{100 * x:5.1f}"


def grid(model):
    g = np.array(R["models"][model]["grid"])
    return {"b5": g[:, 0], "c5": g[:, 1], "b6": g[:, 2], "c6": g[:, 3], "w": g[:, 4],
            "t8": g[:, 5], "t16": g[:, 6], "t24": g[:, 7]}


def res(b, c):
    return np.sign(b - c)


def wavg(G, mask, key):
    w = G["w"][mask]
    return float((G[key][mask] * w).sum() / w.sum()) if w.sum() > 0 else float("nan")


print("## 1. Hele tabellen (ensemble = snitt av alle modeller)\n")
avg = {k: np.mean([R["models"][m][k] for m in MODELS], 0) for k in ("top8", "top24", "mean_pts", "mean_pos")}
print("| # | Lag | Snittpoeng | Topp 8 % | 9-24 % | Ute % |")
print("|---|---|---|---|---|---|")
for r, i in enumerate(np.argsort(avg["mean_pos"]), 1):
    print(f"| {r} | {TEAMS[i]} | {avg['mean_pts'][i]:.1f} | {pct(avg['top8'][i])} | "
          f"{pct(avg['top24'][i] - avg['top8'][i])} | {pct(1 - avg['top24'][i])} |")

print("\n## 2. Brann per modell\n")
print("| Modell | Topp 8 % | Topp 16 (seedet PO) % | Topp 24 % | Snittplass | Poeng 8.-plass (median) | Poeng 24.-plass (median) |")
print("|---|---|---|---|---|---|---|")
for m in MODELS:
    d = R["models"][m]
    med = lambda h: int(np.searchsorted(np.cumsum(h) / np.sum(h), 0.5))
    print(f"| {m} | {pct(d['top8'][B])} | {pct(d['top16'][B])} | {pct(d['top24'][B])} | {d['mean_pos'][B]:.1f} | "
          f"{med(d['pts8'])} | {med(d['pts24'])} |")

lab = {1: "S", 0: "U", -1: "T"}
print("\n## 3. Brann etter utfall (Braga hjemme, Gent borte) — ensemble, vektet etter sannsynlige resultater\n")
print("| Braga | Gent | Sanns. for utfallet % | Topp 8 % | Topp 16 % | Topp 24 % | Spenn topp 24 over modeller |")
print("|---|---|---|---|---|---|---|")
for a in (1, 0, -1):
    for b in (1, 0, -1):
        vals = defaultdict(list)
        for m in MODELS:
            G = grid(m)
            mk = (res(G["b5"], G["c5"]) == a) & (res(G["b6"], G["c6"]) == b)
            for k in ("t8", "t16", "t24"):
                vals[k].append(wavg(G, mk, k))
            vals["p"].append(R["models"][m]["brann_cat_full"][f"{a},{b}"][0])
        print(f"| {lab[a]} | {lab[b]} | {pct(np.mean(vals['p']))} | {pct(np.mean(vals['t8']))} | "
              f"{pct(np.mean(vals['t16']))} | {pct(np.mean(vals['t24']))} | "
              f"{pct(min(vals['t24']))}–{pct(max(vals['t24']))} |")

print("\n## 4. To tap — etter samlet målforskjell i de to kampene\n")
print("| Samlet MF | Topp 24 % (ensemble) | Spenn over modeller | Topp 16 % |")
print("|---|---|---|---|")
for tgd in range(-2, -9, -1):
    v24, v16 = [], []
    for m in MODELS:
        G = grid(m)
        mk = (G["b5"] < G["c5"]) & (G["b6"] < G["c6"]) & ((G["b5"] - G["c5"] + G["b6"] - G["c6"]) == tgd)
        v24.append(wavg(G, mk, "t24")); v16.append(wavg(G, mk, "t16"))
    print(f"| {tgd:+d} | {pct(np.mean(v24))} | {pct(min(v24))}–{pct(max(v24))} | {pct(np.mean(v16))} |")

print("\n### 4b. To tap med -4 totalt: hver resultatkombinasjon\n")
print("| Brann–Braga | Gent–Brann | Brann sluttsum (P, MF, mål) | Topp 24 % (ensemble) | Spenn |")
print("|---|---|---|---|---|")
G0 = grid(MODELS[0])
mk0 = (G0["b5"] < G0["c5"]) & (G0["b6"] < G0["c6"]) & ((G0["b5"] - G0["c5"] + G0["b6"] - G0["c6"]) == -4)
rows = []
for idx in np.where(mk0)[0]:
    v = [grid(m)["t24"][idx] for m in MODELS]
    b5, c5, b6, c6 = (int(G0[k][idx]) for k in ("b5", "c5", "b6", "c6"))
    rows.append((np.mean(v), b5, c5, b6, c6, min(v), max(v)))
for mv, b5, c5, b6, c6, lo, hi in sorted(rows, key=lambda r: (r[1] + r[3]), reverse=True):
    print(f"| {b5}-{c5} | {c6}-{b6} | 7 p, MF {1 - 4:+d}, {8 + b5 + b6} mål | {pct(mv)} | {pct(lo)}–{pct(hi)} |")

print("\n## 5. Matrise: poeng hentet × samlet MF i de to kampene → topp 24 % (ensemble)\n")
cols = list(range(-6, 7))
print("| Poeng \\ MF | " + " | ".join(f"{c:+d}" for c in cols) + " |")
print("|---" * (len(cols) + 1) + "|")
pts_of = lambda b, c: np.where(b > c, 3, np.where(b == c, 1, 0))
for p in (0, 1, 2, 3, 4, 6):
    row = []
    for c in cols:
        v = []
        for m in MODELS:
            G = grid(m)
            mk = (pts_of(G["b5"], G["c5"]) + pts_of(G["b6"], G["c6"]) == p) & \
                 ((G["b5"] - G["c5"] + G["b6"] - G["c6"]) == c)
            v.append(wavg(G, mk, "t24"))
        row.append("—" if np.isnan(v).any() else pct(np.mean(v)).strip())
    print(f"| {p} | " + " | ".join(row) + " |")

print("\n## 6. Samme matrise → topp 8 % (direkte til åttedelsfinale)\n")
print("| Poeng \\ MF | " + " | ".join(f"{c:+d}" for c in cols) + " |")
print("|---" * (len(cols) + 1) + "|")
for p in (0, 1, 2, 3, 4, 6):
    row = []
    for c in cols:
        v = []
        for m in MODELS:
            G = grid(m)
            mk = (pts_of(G["b5"], G["c5"]) + pts_of(G["b6"], G["c6"]) == p) & \
                 ((G["b5"] - G["c5"] + G["b6"] - G["c6"]) == c)
            v.append(wavg(G, mk, "t8"))
        row.append("—" if np.isnan(v).any() else pct(np.mean(v)).strip())
    print(f"| {p} | " + " | ".join(row) + " |")
