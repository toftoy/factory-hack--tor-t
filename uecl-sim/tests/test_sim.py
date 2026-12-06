"""Data-integrity and ranking tests for the UECL league-phase simulation."""
from collections import Counter

import numpy as np
import pytest

import data


@pytest.fixture(scope="module")
def sim():
    import sim as s  # importing runs the (short) ridge fit once
    return s


# ---------- 1. table rebuilt from PLAYED == published TABLE ----------
def test_played_rebuilds_published_table():
    played, _ = data.parse()
    rows = {}
    for h, a, x, y in played:
        for team, gf, ga in ((h, x, y), (a, y, x)):
            p, w, d, l, f, g, pts = rows.get(team, (0, 0, 0, 0, 0, 0, 0))
            win, draw = gf > ga, gf == ga
            rows[team] = (p + 1, w + win, d + draw, l + (gf < ga), f + gf, g + ga,
                          pts + 3 * win + draw)
    assert len(data.TABLE) == 36
    assert rows == data.TABLE


def test_sim_base_matches_table(sim):
    for team, (p, w, d, l, gf, ga, pts) in data.TABLE.items():
        i = sim.IDX[team]
        assert (sim.base["pts"][i], sim.base["gf"][i], sim.base["ga"][i], sim.base["w"][i]) \
            == (pts, gf, ga, w)


# ---------- 2. fixture integrity ----------
def test_fixture_integrity(sim):
    played, fixtures = data.parse()
    assert len(played) == 72
    assert len(fixtures) == 36
    teams = set(data.ELO)
    assert len(teams) == 36
    for md in (5, 6):
        appearances = Counter(t for m, h, a in fixtures if m == md for t in (h, a))
        assert set(appearances) == teams
        assert set(appearances.values()) == {1}

    pairs = Counter(frozenset((h, a)) for h, a, *_ in played)
    pairs.update(frozenset((h, a)) for _, h, a in fixtures)
    assert all(len(p) == 2 for p in pairs)  # nobody plays themselves
    assert set(pairs.values()) == {1}  # no pair meets twice
    opponents = {t: set() for t in teams}
    for p in pairs:
        a, b = tuple(p)
        opponents[a].add(b)
        opponents[b].add(a)
    assert all(len(o) == 6 for o in opponents.values())

    assert np.array_equal(sim.OPP, sim.OPP.T)
    assert (sim.OPP.sum(axis=1) == 6).all()
    assert (np.diag(sim.OPP) == 0).all()


# ---------- 3. tiebreak ordering of sim.keys ----------
def _scenario(sim, scores):
    """scores: {(team, md): (goals_for, goals_against)}; all other matches 0-0.
    Returns keys (1, 36) plus pts/gd/gf for the single simulated row."""
    hg = np.zeros((1, sim.NF), dtype=np.int64)
    ag = np.zeros((1, sim.NF), dtype=np.int64)
    for (team, md), (gf, ga) in scores.items():
        i = sim.IDX[team]
        f = int(np.where(((sim.FH == i) | (sim.FA == i)) & (sim.FMD == md))[0][0])
        if sim.FH[f] == i:
            hg[0, f], ag[0, f] = gf, ga
        else:
            hg[0, f], ag[0, f] = ga, gf
    return sim.keys(hg, ag)


def _stats(sim, out, team):
    _, pts, gd, gf = out
    i = sim.IDX[team]
    return int(pts[0, i]), int(gd[0, i]), int(gf[0, i])


def test_tiebreak_points_beat_goal_difference(sim):
    # Copenhagen base: 7 pts, GD +2 (7-5). Mjallby base: 7 pts, GD +3 (5-2). They never meet.
    # Copenhagen: MD5 home 1-0 W, MD6 away 0-0 D -> 7+3+1 = 11 pts, GD +2+1 = +3.
    # Mjallby:    MD5 home 5-0 W, MD6 away 0-4 L -> 7+3+0 = 10 pts, GD +3+5-4 = +4.
    out = _scenario(sim, {("Copenhagen", 5): (1, 0), ("Copenhagen", 6): (0, 0),
                          ("Mjallby", 5): (5, 0), ("Mjallby", 6): (0, 4)})
    assert _stats(sim, out, "Copenhagen")[:2] == (11, 3)
    assert _stats(sim, out, "Mjallby")[:2] == (10, 4)
    k = out[0][0]
    assert k[sim.IDX["Copenhagen"]] > k[sim.IDX["Mjallby"]]


def test_tiebreak_equal_points_goal_difference_decides(sim):
    # All remaining matches 0-0, so both stay level on 7+1+1 = 9 pts.
    # Mjallby GD +3 (5-2, gf 5) vs Copenhagen GD +2 (7-5, gf 7): higher GD wins even
    # though Copenhagen has scored more.
    out = _scenario(sim, {})
    assert _stats(sim, out, "Mjallby") == (9, 3, 5)
    assert _stats(sim, out, "Copenhagen") == (9, 2, 7)
    k = out[0][0]
    assert k[sim.IDX["Mjallby"]] > k[sim.IDX["Copenhagen"]]


def test_tiebreak_equal_points_and_gd_goals_scored_decides(sim):
    # Copenhagen: MD5 home 2-0 W, MD6 away 0-1 L -> 7+3 = 10 pts, GD +2+2-1 = +3,
    #   gf 7+2+0 = 9, away gf 2+0 = 2.
    # Mjallby: MD5 home 1-0 W, MD6 away 1-2 L -> 7+3 = 10 pts, GD +3+1-1 = +3,
    #   gf 5+1+1 = 7, away gf 1+1 = 2.   (away goals level, so gf alone decides)
    out = _scenario(sim, {("Copenhagen", 5): (2, 0), ("Copenhagen", 6): (0, 1),
                          ("Mjallby", 5): (1, 0), ("Mjallby", 6): (1, 2)})
    assert _stats(sim, out, "Copenhagen") == (10, 3, 9)
    assert _stats(sim, out, "Mjallby") == (10, 3, 7)
    k = out[0][0]
    assert k[sim.IDX["Copenhagen"]] > k[sim.IDX["Mjallby"]]


def test_tiebreak_equal_on_points_gd_gf_away_goals_decide(sim):
    # Brann base: 7 pts, 8-7 (GD +1), away gf 5. Atalanta base: 7 pts, 7-6 (GD +1), away gf 3.
    # Brann: both remaining matches 0-0 -> 9 pts, GD +1, gf 8, away gf 5.
    # Atalanta: MD5 away 1-1 at Riga, MD6 home 0-0 -> 7+1+1 = 9 pts, gf 8, ga 7 (GD +1),
    #   away gf 3+1 = 4.
    # Brann wins on away goals (despite Atalanta's far higher Elo proxy).
    out = _scenario(sim, {("Atalanta", 5): (1, 1)})
    assert _stats(sim, out, "Brann") == (9, 1, 8)
    assert _stats(sim, out, "Atalanta") == (9, 1, 8)
    k = out[0][0]
    assert k[sim.IDX["Brann"]] > k[sim.IDX["Atalanta"]]


# ---------- 4. positions ----------
def test_positions_are_permutations_and_follow_keys(sim):
    rng = np.random.default_rng(0)
    hg, ag = sim.sample("blend", 300, rng)
    k, *_ = sim.keys(hg, ag)
    pos = sim.positions(k)
    assert pos.shape == (300, 36)
    expected = np.arange(1, 37)
    assert (np.sort(pos, axis=1) == expected).all()
    # the team with the largest key is first, the smallest is last
    assert (pos[np.arange(300), k.argmax(axis=1)] == 1).all()
    assert (pos[np.arange(300), k.argmin(axis=1)] == 36).all()
    # keys are strictly ordered by position (no ties handled arbitrarily)
    assert (np.diff(np.take_along_axis(k, np.argsort(pos, axis=1), axis=1), axis=1) < 0).all()


# ---------- 5. rates ----------
def test_rates_positive_finite(sim):
    for model in sim.MODELS:
        lh, la = sim.rates(model)
        for arr in (lh, la):
            assert arr.shape == (36,), model
            assert np.isfinite(arr).all() and (arr > 0).all(), model


def test_rates_mean_preserving(sim):
    for model in sim.MODELS:
        if model == "flat":
            continue
        lh, la = sim.rates(model)
        assert lh.mean() == pytest.approx(sim.MU_H, abs=1e-9), model
        assert la.mean() == pytest.approx(sim.MU_A, abs=1e-9), model
    # blend+home: doubled home advantage applied after the rescale
    hmult = 2.0
    hadv = (np.log(sim.MU_H) - np.log(sim.MU_A)) / 2
    lh, la = sim.rates("blend", hmult)
    assert lh.mean() == pytest.approx(sim.MU_H * np.exp(hadv), rel=1e-9)
    assert la.mean() == pytest.approx(sim.MU_A * np.exp(-hadv), rel=1e-9)


# ---------- 6. Brann fixtures ----------
def test_brann_fixtures(sim):
    b = sim.IDX["Brann"]
    md5 = [f for f in range(sim.NF) if sim.FMD[f] == 5 and sim.FH[f] == b]
    assert len(md5) == 1 and sim.FA[md5[0]] == sim.IDX["Braga"]
    md6 = [f for f in range(sim.NF) if sim.FMD[f] == 6 and sim.FA[f] == b]
    assert len(md6) == 1 and sim.FH[md6[0]] == sim.IDX["Gent"]
    # and these are Brann's only two remaining fixtures
    assert int(((sim.FH == b) | (sim.FA == b)).sum()) == 2


# ---------- 7. elo-noise and fixed scores ----------
def test_elo_noise_sampling_matches_blend_means(sim):
    assert "elo-noise" in sim.MODELS
    hg, ag = sim.sample("elo-noise", 20000, np.random.default_rng(1))
    bh, ba = sim.sample("blend", 20000, np.random.default_rng(2))
    for x in (hg, ag):
        assert x.shape == (20000, 36) and np.issubdtype(x.dtype, np.integer)
    assert hg.mean() == pytest.approx(bh.mean(), rel=0.15)
    assert ag.mean() == pytest.approx(ba.mean(), rel=0.15)


@pytest.mark.parametrize("model", ["blend", "blend+draw", "blend+motiv", "elo-noise"])
def test_sample_honours_fixed(sim, model):
    b = sim.IDX["Brann"]
    f5 = int(np.where((sim.FH == b) & (sim.FMD == 5))[0][0])
    f6 = int(np.where((sim.FA == b) & (sim.FMD == 6))[0][0])
    hg, ag = sim.sample(model, 500, np.random.default_rng(3), fixed={f5: (3, 1), f6: (0, 2)})
    assert (hg[:, f5] == 3).all() and (ag[:, f5] == 1).all()
    assert (hg[:, f6] == 0).all() and (ag[:, f6] == 2).all()


@pytest.mark.parametrize("start_pts, thresh_ok", [(3, "<=3"), (10, ">=13")])
def test_motiv_penalty_reads_fixed_md5_score(sim, monkeypatch, start_pts, thresh_ok):
    """Brann MD5 fixed result moves it across the dead threshold; its MD6 goals drop ~25%."""
    b = sim.IDX["Brann"]
    f5 = int(np.where((sim.FH == b) & (sim.FMD == 5))[0][0])
    f6 = int(np.where((sim.FA == b) & (sim.FMD == 6))[0][0])
    pts = sim.base["pts"].copy(); pts[b] = start_pts
    monkeypatch.setitem(sim.base, "pts", pts)
    loss, win = (0, 2), (2, 0)  # (home, away) goals; Brann is home in f5
    N = 20000
    res = {}
    for name, score in (("loss", loss), ("win", win)):
        _, ag = sim.sample("blend+motiv", N, np.random.default_rng(7), fixed={f5: score})
        res[name] = ag[:, f6].mean()  # Brann is away in f6
    if thresh_ok == "<=3":   # loss -> 3 pts (dead), win -> 6 pts (live)
        assert res["loss"] < 0.9 * res["win"]
    else:                    # win -> 13 pts (dead), loss -> 10 pts (live)
        assert res["win"] < 0.9 * res["loss"]


# ---------- 8. report ----------
def test_analyze_runs_and_reports_two_losses():
    import os
    import subprocess
    import sys
    cwd = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = subprocess.run([sys.executable, "analyze.py"], cwd=cwd, capture_output=True,
                         text=True, check=True).stdout
    assert "To tap" in out and "-4" in out
    assert "| **-4** |" in out                     # highlighted answer row
    assert "Monte Carlo" in out                    # MC-interval wording
    assert "## 8. Hvem må Brann frykte?" in out    # threat analysis section
    assert "estimert for hånd" in out              # hand-estimated Elo caveat
    assert open(os.path.join(cwd, "report.md"), encoding="utf-8").read() == out, \
        "report.md is stale: run `python3 analyze.py > report.md`"
