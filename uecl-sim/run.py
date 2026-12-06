"""Run all models: full-table MC + Brann scenario grid. Writes results.json and prints a summary."""
import json
import math
import sys

import numpy as np

import sim
from sim import FH, FA, FMD, IDX, MODELS, T, TEAMS, keys, positions, rates, sample

N_FULL = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000
N_GRID = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000
MAXG = 4  # Brann scorelines 0..MAXG per side in the scenario grid
rng = np.random.default_rng(20261206)

B = IDX["Brann"]
F5 = int(np.where((FH == B) & (FMD == 5))[0][0])   # Brann - Braga (H)
F6 = int(np.where((FA == B) & (FMD == 6))[0][0])   # Gent - Brann (A)


def pois(l, g):
    return math.exp(-l) * l**g / math.factorial(g)


out = {"teams": TEAMS, "models": {}}
for model in MODELS:
    # ---- 1) full simulation ----
    hg, ag = sample(model, N_FULL, rng)
    k, pts, gd, gf = keys(hg, ag)
    pos = positions(k)
    top8 = (pos <= 8).mean(0); top24 = (pos <= 24).mean(0)
    srt = np.sort(pts, axis=1)[:, ::-1]
    res = {
        "top8": top8.tolist(), "top24": top24.tolist(), "top16": (pos <= 16).mean(0).tolist(),
        "mean_pts": pts.mean(0).tolist(), "mean_pos": pos.mean(0).tolist(),
        "brann_pos_dist": np.bincount(pos[:, B], minlength=T + 1)[1:].tolist(),
        "pts8": np.bincount(srt[:, 7], minlength=19).tolist(),
        "pts24": np.bincount(srt[:, 23], minlength=19).tolist(),
    }
    # Brann outcome categories from the full sim (natural weighting)
    r5 = np.sign(hg[:, F5] - ag[:, F5])          # +1 Brann win
    r6 = np.sign(ag[:, F6] - hg[:, F6])          # +1 Brann win
    cat = {}
    for a in (1, 0, -1):
        for b in (1, 0, -1):
            m = (r5 == a) & (r6 == b)
            cat[f"{a},{b}"] = [float(m.mean()), float((pos[m, B] <= 8).mean()), float((pos[m, B] <= 24).mean())]
    res["brann_cat_full"] = cat

    # ---- 2) scenario grid: fix Brann's two scorelines, resimulate everything else ----
    lh, la = rates(model, 2.0 if model == "blend+home" else 1.0)
    grid = []
    for b5 in range(MAXG + 1):          # Brann goals vs Braga
        for c5 in range(MAXG + 1):      # Braga goals
            # re-sample with Brann's MD5 score fixed so the MD6 motivation penalty sees it
            hg, ag = sample(model, N_GRID, rng, fixed={F5: (b5, c5)})
            p5 = pois(lh[F5], b5) * pois(la[F5], c5)
            for b6 in range(MAXG + 1):  # Brann goals at Gent
                for c6 in range(MAXG + 1):
                    hg[:, F6], ag[:, F6] = c6, b6
                    p6 = pois(lh[F6], c6) * pois(la[F6], b6)
                    kk, *_ = keys(hg, ag)
                    rank = 1 + (kk > kk[:, [B]]).sum(1)
                    grid.append([b5, c5, b6, c6, p5 * p6,
                                 float((rank <= 8).mean()), float((rank <= 16).mean()),
                                 float((rank <= 24).mean()), N_GRID])
    res["grid"] = grid
    res["n_full"] = N_FULL
    out["models"][model] = res
    print(f"{model:12s} Brann top8 {top8[B]:.3f} top24 {top24[B]:.3f}", flush=True)

json.dump(out, open("results.json", "w"))
