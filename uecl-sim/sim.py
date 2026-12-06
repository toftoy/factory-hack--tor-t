"""Monte Carlo simulation of the remaining UECL 2026/27 league phase (MD5 + MD6).

Models (goal-rate generators, all Poisson-based):
  flat     - all teams equal, home/away means from the 72 played matches
  form     - attack/defence ratings fitted to the 72 played matches (ridge-shrunk)
  elo      - prior strength from approximate Elo ratings (data.ELO)
  blend    - 50/50 log-rate blend of form and elo
  blend+draw   - blend with bivariate-Poisson correlation (more draws/low scores)
  blend+motiv  - blend, MD6 -25% attack for teams "with nothing to play for" after MD5; heuristic:
                 pts5 <= 3 (at most 6 final points, almost surely out) or pts5 >= 13 (top 8 virtually secure)
  blend+home   - blend with doubled home advantage
  elo-noise    - blend, but every simulation perturbs each team's Elo by Normal(0, ELO_SD)
"""
import numpy as np

from data import ELO, parse

PLAYED, FIX = parse()
TEAMS = sorted(ELO)
IDX = {t: i for i, t in enumerate(TEAMS)}
T = len(TEAMS)
FH = np.array([IDX[h] for _, h, _ in FIX])
FA = np.array([IDX[a] for _, _, a in FIX])
FMD = np.array([md for md, _, _ in FIX])
NF = len(FIX)

# ---------- base stats from played matches ----------
base = {k: np.zeros(T, dtype=np.int64) for k in ("pts", "gf", "ga", "agf", "w", "aw")}
OPP = np.zeros((T, T), dtype=np.int64)
for h, a, x, y in PLAYED:
    i, j = IDX[h], IDX[a]
    base["gf"][i] += x; base["ga"][i] += y
    base["gf"][j] += y; base["ga"][j] += x; base["agf"][j] += y
    if x > y: base["pts"][i] += 3; base["w"][i] += 1
    elif x < y: base["pts"][j] += 3; base["w"][j] += 1; base["aw"][j] += 1
    else: base["pts"][i] += 1; base["pts"][j] += 1
    OPP[i, j] = OPP[j, i] = 1
for i, j in zip(FH, FA):
    OPP[i, j] = OPP[j, i] = 1
ELO_RANK = np.argsort(np.argsort([ELO[t] for t in TEAMS]))  # 0 = weakest (coefficient proxy)

HG = np.array([x for *_, x, _ in PLAYED]); AG = np.array([y for *_, y in PLAYED])
MU_H, MU_A = HG.mean(), AG.mean()


# ---------- strength models (log-rate offsets) ----------
def fit_form(sigma=0.25, iters=6000, lr=0.02):
    """Poisson GLM: log lam = m + home + att_i - def_j, Gaussian prior on att/def."""
    hi = np.array([IDX[h] for h, *_ in PLAYED]); ai = np.array([IDX[a] for _, a, *_ in PLAYED])
    m, home = np.log((MU_H + MU_A) / 2), 0.0
    att, dfn = np.zeros(T), np.zeros(T)
    for _ in range(iters):
        lh = np.exp(m + home + att[hi] - dfn[ai]); la = np.exp(m + att[ai] - dfn[hi])
        rh, ra = HG - lh, AG - la
        g_att = np.bincount(hi, rh, T) + np.bincount(ai, ra, T) - att / sigma**2
        g_def = -np.bincount(ai, rh, T) - np.bincount(hi, ra, T) - dfn / sigma**2
        m += lr * (rh.sum() + ra.sum()) / len(HG)
        home += lr * rh.sum() / len(HG)
        att += lr * g_att / 8; dfn += lr * g_def / 8
    return m, home, att, dfn


def elo_k(m=np.log(1.4)):
    """Find k so that a 200-point Elo edge gives Elo expected score ~0.76 under Poisson."""
    g = np.arange(15)
    fact = np.cumprod(np.r_[1, g[1:]]).astype(float)
    best = None
    for k in np.linspace(0.1, 2.0, 381):
        lh, la = np.exp(m + k * 0.25), np.exp(m - k * 0.25)
        ph = np.exp(-lh) * lh**g / fact; pa = np.exp(-la) * la**g / fact
        M = np.outer(ph, pa)
        es = np.tril(M, -1).sum() + 0.5 * np.trace(M)
        err = abs(es - 1 / (1 + 10 ** (-0.5)))
        if best is None or err < best[0]:
            best = (err, k)
    return best[1]


FORM = fit_form()
K_ELO = elo_k()
ELO_ARR = np.array([ELO[t] for t in TEAMS], dtype=float)
ELO_ARR -= ELO_ARR.mean()
W_ELO = 0.5   # weight of the Elo half in the blend models (log-rate space)
ELO_SD = 75.0  # sd (Elo points) of the per-simulation rating perturbation in "elo-noise"


def rates(model, home_mult=1.0):
    """Return (lam_home, lam_away) arrays for the 36 remaining fixtures.

    For every non-flat model the strength offsets are applied to the flat means and the home
    (away) rates are then rescaled so their mean over the 36 fixtures is exactly MU_H (MU_A);
    symmetric log offsets would otherwise inflate mean goals (Jensen). home_mult is applied
    after this rescale, so blend+home doubles the home advantage relative to those means."""
    mh, ma = np.log(MU_H), np.log(MU_A)
    hadv = (mh - ma) / 2
    mid = (mh + ma) / 2
    # flat (unscaled home advantage; home_mult is applied at the end)
    lh = np.full(NF, mid + hadv); la = np.full(NF, mid - hadv)
    if model == "flat":
        return np.exp(lh + hadv * (home_mult - 1)), np.exp(la - hadv * (home_mult - 1))
    # form offsets
    _, _, att, dfn = FORM
    f_h, f_a = att[FH] - dfn[FA], att[FA] - dfn[FH]
    # elo offsets: +- k*d/2 with d = elo diff / 400
    d = (ELO_ARR[FH] - ELO_ARR[FA]) / 400
    e_h, e_a = K_ELO * d / 2, -K_ELO * d / 2
    if model == "form":
        oh, oa = f_h, f_a
    elif model == "elo":
        oh, oa = e_h, e_a
    else:  # blends (incl. elo-noise, whose unperturbed rates are the blend)
        oh, oa = (1 - W_ELO) * f_h + W_ELO * e_h, (1 - W_ELO) * f_a + W_ELO * e_a
    rh, ra = np.exp(lh + oh), np.exp(la + oa)
    rh *= MU_H / rh.mean(); ra *= MU_A / ra.mean()
    return rh * np.exp(hadv * (home_mult - 1)), ra * np.exp(-hadv * (home_mult - 1))


def sample(model, N, rng, fixed=None):
    """Draw (hg, ag) of shape (N, 36). `fixed` = {fixture_index: (home_goals, away_goals)}
    is applied to all rows (before the MD6 motivation penalty for "blend+motiv")."""
    fixed = fixed or {}
    home_mult = 2.0 if model == "blend+home" else 1.0
    lh, la = rates(model, home_mult)
    if model == "elo-noise":
        # per-sim Elo noise shifts the Elo half of the blended log-rates: W_ELO * K * (d' - d) / 2
        noise = rng.normal(0.0, ELO_SD, (N, T))
        dd = ((noise[:, FH] - noise[:, FA]) / 400) * (W_ELO * K_ELO / 2)
        lh, la = lh * np.exp(dd), la * np.exp(-dd)
    if model == "blend+draw":
        l3 = 0.12  # shared component -> positive goal correlation, more draws
        c = rng.poisson(l3, (N, NF))
        hg = rng.poisson(np.maximum(lh - l3, 0.05), (N, NF)) + c
        ag = rng.poisson(np.maximum(la - l3, 0.05), (N, NF)) + c
        for f, (x, y) in fixed.items():
            hg[:, f], ag[:, f] = x, y
        return hg, ag
    hg = rng.poisson(lh, (N, NF)); ag = rng.poisson(la, (N, NF))
    for f, (x, y) in fixed.items():
        hg[:, f], ag[:, f] = x, y
    if model == "blend+motiv":
        # heuristic: after MD5, teams on <=3 pts (<=6 final: almost surely out) or >=13 pts (top 8
        # virtually secure) play MD6 at -25% attack
        md5 = FMD == 5
        pts5 = np.tile(base["pts"], (N, 1)).astype(np.int64)
        h5, a5 = hg[:, md5], ag[:, md5]
        for c_, (i, j) in enumerate(zip(FH[md5], FA[md5])):
            pts5[:, i] += np.where(h5[:, c_] > a5[:, c_], 3, np.where(h5[:, c_] == a5[:, c_], 1, 0))
            pts5[:, j] += np.where(a5[:, c_] > h5[:, c_], 3, np.where(h5[:, c_] == a5[:, c_], 1, 0))
        md6 = np.where(FMD == 6)[0]
        dead = (pts5 <= 3) | (pts5 >= 13)
        for c_ in md6:
            i, j = FH[c_], FA[c_]
            mh_ = np.where(dead[:, i], 0.75, 1.0); ma_ = np.where(dead[:, j], 0.75, 1.0)
            hg[:, c_] = rng.poisson(lh[c_] * mh_)
            ag[:, c_] = rng.poisson(la[c_] * ma_)
            if c_ in fixed:
                hg[:, c_], ag[:, c_] = fixed[c_]
    return hg, ag


# ---------- table & ranking ----------
def keys(hg, ag):
    """Build an int64 sort key per (sim, team) implementing UEFA tiebreakers 1-8 (+coef proxy)."""
    N = hg.shape[0]
    hw, dr, aw_ = hg > ag, hg == ag, hg < ag
    pts = np.tile(base["pts"], (N, 1)); gf = np.tile(base["gf"], (N, 1)); ga = np.tile(base["ga"], (N, 1))
    agf = np.tile(base["agf"], (N, 1)); w = np.tile(base["w"], (N, 1)); aw = np.tile(base["aw"], (N, 1))
    # each team appears exactly once as home/away per MD -> vectorised scatter via matrices
    Hm = np.zeros((NF, T)); Hm[np.arange(NF), FH] = 1
    Am = np.zeros((NF, T)); Am[np.arange(NF), FA] = 1
    pts = pts + ((3 * hw + dr) @ Hm + (3 * aw_ + dr) @ Am).astype(np.int64)
    gf = gf + (hg @ Hm + ag @ Am).astype(np.int64)
    ga = ga + (ag @ Hm + hg @ Am).astype(np.int64)
    agf = agf + (ag @ Am).astype(np.int64)
    w = w + (hw @ Hm + aw_ @ Am).astype(np.int64)
    aw = aw + (aw_ @ Am).astype(np.int64)
    gd = gf - ga
    opp_pts, opp_gd, opp_gf = pts @ OPP.T, gd @ OPP.T, gf @ OPP.T
    k = np.clip(pts, 0, 31)
    for v, bits, off in ((gd, 7, 64), (gf, 6, 0), (agf, 6, 0), (w, 3, 0), (aw, 2, 0),
                         (opp_pts, 7, 0), (opp_gd, 8, 128), (opp_gf, 8, 0)):
        k = (k << bits) | np.clip(v + off, 0, (1 << bits) - 1)
    k = (k << 6) | ELO_RANK
    return k, pts, gd, gf


def positions(k):
    """1-based final position for every (sim, team)."""
    order = np.argsort(-k, axis=1)
    pos = np.empty_like(order)
    np.put_along_axis(pos, order, np.arange(1, T + 1)[None, :].repeat(k.shape[0], 0), axis=1)
    return pos


MODELS = ["flat", "form", "elo", "blend", "blend+draw", "blend+motiv", "blend+home", "elo-noise"]
