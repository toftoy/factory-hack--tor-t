# Plan: Harden the UECL 2026/27 Monte Carlo (Brann scenarios)

Spec: the user's request (Norwegian): "Find the table and remaining fixtures in the
Conference League. Run a full Monte Carlo simulation with different weightings and
heuristics. For Brann, I'm interested in what happens under different outcomes of
their matches, e.g. the probability of advancing with two losses and -4 total goal
difference." No separate spec file exists; this plan section is the authority.

Existing code (in `uecl-sim/`): `data.py` (results, fixtures, published table,
guessed Elo), `sim.py` (models, sampling, tiebreak keys, positions), `run.py`
(full MC + Brann scenario grid -> `results.json`), `analyze.py` (markdown tables).

## Global Constraints

- Python 3 + numpy only for library code; pytest for tests. No new dependencies.
  No network access (external APIs are blocked).
- Do not change `data.py` match data or the published `TABLE`.
- Advancement: positions 1-8 -> round of 16; 9-24 -> knockout play-offs (9-16 seeded);
  25-36 eliminated.
- Tiebreak order (UEFA league phase): points, goal difference, goals scored, away goals
  scored, wins, away wins, opponents' collective points, opponents' collective goal
  difference, opponents' collective goals scored, then (proxy) Elo rank.
- Brann's remaining fixtures: MD5 Brann v Braga (home), MD6 Gent v Brann (away).
- Keep `run.py` CLI: `python3 run.py N_FULL N_GRID`. Fixed RNG seeds for reproducibility.
- Commit with message trailer lines:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and
  `Claude-Session: https://claude.ai/code/session_01XB383wwsYcmnH8AxWquXgT`.

## Task 1: Test suite for data integrity and ranking

Create `uecl-sim/tests/test_sim.py` (pytest; run from `uecl-sim/` with
`python3 -m pytest -q tests`). Tests must cover:

1. Rebuilding the table from `PLAYED` reproduces `data.TABLE` exactly for all 36 teams.
2. Fixture integrity: 36 remaining fixtures; every team appears exactly once in MD5 and
   once in MD6; no pair of teams meets twice across played + remaining; every team has
   exactly 6 distinct opponents; `sim.OPP` is symmetric with row sums 6.
3. Tiebreak ordering of `sim.keys`: with hand-built goal arrays (shape (1, 36)) verify
   that (a) more points ranks higher regardless of GD; (b) equal points -> higher GD
   ranks higher; (c) equal points and GD -> more goals scored ranks higher;
   (d) equal on those -> more away goals ranks higher. Construct cases by choosing
   remaining-fixture scores for two teams whose base stats are known and
   asserting the relative order of their keys. Document each case's arithmetic in a
   comment.
4. `sim.positions` returns, for every simulation row, a permutation of 1..36, and the
   team with the largest key gets position 1.
5. `rates(model)` returns positive finite arrays of length 36 for every model in
   `sim.MODELS`.
6. Brann fixture indices: the MD5 fixture with Brann at home is v Braga; the MD6
   fixture with Brann away is at Gent.

Fix only genuine bugs that the tests expose in `sim.py` (report each one). Commit.

## Task 2: Uncertainty — Monte Carlo error and Elo-prior sensitivity

Modify `uecl-sim/sim.py` and `uecl-sim/run.py`:

1. Add model `"elo-noise"` to `sim.MODELS`: same as `"blend"`, but each simulation
   draws an independent perturbation of every team's Elo rating, Normal(0, 75 Elo
   points), before computing the Elo part of the rates. This expresses uncertainty in
   the hand-guessed ratings. `sample()` must vectorise this (rates become (N, 36)
   arrays for this model). `rates()` keeps returning the unperturbed blend rates
   (used for scenario weights).
2. Scenario grid consistency: in `run.py`, for the `"blend+motiv"` model the MD6
   penalty currently derives from MD5 results sampled before Brann's MD5 score is
   overwritten. Fix so that, in the grid, Brann's fixed MD5 score is what feeds
   Brann's and Braga's post-MD5 points for the MD6 penalty. (Simplest acceptable
   approach: `sample()` accepts an optional `fixed={fixture_index: (hg, ag)}` that is
   applied before the MD6 penalty is computed, and `run.py` re-samples per MD5
   Brann scoreline.) Keep run time of `python3 run.py 200000 10000` under ~10 min.
3. Store in each grid row, alongside the probabilities, the per-row sample count so
   that standard errors can be computed downstream: append `N_GRID` as a 9th column.
4. Store per-model the full-sim sample size under key `"n_full"`.

Add tests to `uecl-sim/tests/test_sim.py`: `"elo-noise"` sampling returns integer
arrays of shape (N, 36) with mean goals within 15% of the `"blend"` model means
(N=20000, fixed seed); `sample(..., fixed=...)` honours the fixed scores. Then run
`python3 run.py 200000 10000` from `uecl-sim/` to regenerate `results.json`. Commit
code and the regenerated `results.json`.

## Task 3: Norwegian report with confidence intervals and threat analysis

Rewrite `uecl-sim/analyze.py` so `python3 analyze.py > report.md` produces a
Norwegian (bokmål) markdown report `uecl-sim/report.md`, and commit both. The report
must contain:

1. Header: data as of matchday 4 (26 Nov 2026), source Wikipedia league-phase page,
   remaining fixture dates (MD5 10 Dec, MD6 17 Dec 2026), number of simulations.
2. Method section: one line per model in `sim.MODELS` (including `elo-noise`), the
   tiebreak order, and an explicit caveat that the Elo ratings are hand-estimated.
3. Full table projection (ensemble = mean over models): mean points, P(top 8),
   P(9-24), P(out).
4. Brann per model: P(top 8), P(top 16), P(top 24), mean position, median points of
   8th and 24th place.
5. Brann by outcome pair (S/U/T × S/U/T), ensemble, with min–max across models.
6. Two losses by total goal difference -2..-8: ensemble P(top 24), min–max across
   models, and a 95% Monte Carlo interval for the ensemble value
   (binomial standard error from the effective sample count; state the formula used).
   Highlight the -4 row as the answer to the user's example.
7. Points × goal difference matrices for P(top 24) and P(top 8).
8. Threat analysis for the two-loss, -4 scenario: using the `"blend"` model, re-run
   the 34 other matches (N ≥ 20000, fixed seed) with Brann fixed at 0-2 v Braga and
   2-0 at Gent, and list the teams that finish above Brann most often, with
   frequency — answering "who must Brann fear". This may live in a small helper
   function in `analyze.py` that imports `sim`.

Add a test that `analyze.py` runs against the committed `results.json` without error
and that its output contains the strings "To tap" and "-4". Commit.
