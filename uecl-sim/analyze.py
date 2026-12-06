"""Turn results.json into a Norwegian markdown report on stdout.

Usage: python3 analyze.py > report.md   (run from uecl-sim/)
"""
import json
import os
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))
TEAMS = R["teams"]; MODELS = list(R["models"])
B = TEAMS.index("Brann")
N_FULL = R["models"][MODELS[0]]["n_full"]
N_GRID = int(np.array(R["models"][MODELS[0]]["grid"])[0, 8])
nf = lambda n: f"{n:,}".replace(",", "\u00a0")  # Norwegian thousands separator (non-breaking space)
Z95 = 1.96
pct = lambda x: f"{100 * x:5.1f}"
lab = {1: "S", 0: "U", -1: "T"}
MODEL_DESC = {
    "flat": "like lag; hjemme-/bortesnitt fra de 72 spilte kampene",
    "form": "angreps-/forsvarsstyrke tilpasset de 72 spilte kampene (ridge-skrumpet)",
    "elo": "forhåndsstyrke fra omtrentlige Elo-rangeringer (`data.ELO`)",
    "blend": "50/50 log-rate-miks av form og elo",
    "blend+draw": "blend med bivariat Poisson (korrelerte mål, flere uavgjorte/lavscorede kamper)",
    "blend+motiv": "blend; i runde 6 -25 % angrep for lag uten noe å spille for etter runde 5 (heuristikk: <=3 poeng, dvs. høyst 6 sluttpoeng og nesten sikkert ute, eller >=13 poeng, dvs. topp 8 nær sikret)",
    "blend+home": "blend med doblet hjemmefordel",
    "elo-noise": "blend, men hver simulering forstyrrer hvert lags Elo med Normal(0, 75) (modellusikkerhet i styrke)",
}


def grid(model):
    g = np.array(R["models"][model]["grid"])
    return {"b5": g[:, 0], "c5": g[:, 1], "b6": g[:, 2], "c6": g[:, 3], "w": g[:, 4],
            "t8": g[:, 5], "t16": g[:, 6], "t24": g[:, 7]}


GRIDS = {m: grid(m) for m in MODELS}
res = lambda b, c: np.sign(b - c)
pts_of = lambda b, c: np.where(b > c, 3, np.where(b == c, 1, 0))
tgd_of = lambda G: G["b5"] - G["c5"] + G["b6"] - G["c6"]


def wavg(G, mask, key):
    w = G["w"][mask]
    assert w.sum() > 0, "empty mask: no weight in this category"
    return float((G[key][mask] * w).sum() / w.sum())


def wvar(G, mask, key):
    """Variance of the weighted mean. Cells sharing (b5, c5) reuse the same N_GRID draws, so they
    are treated as perfectly correlated: group SD = sum_i (w_i/W) sqrt(p_i(1-p_i)/n); groups
    are independent, so the variance is the sum of squared group SDs."""
    w = G["w"][mask]
    assert w.sum() > 0, "empty mask: no weight in this category"
    p = G[key][mask]
    sd = (w / w.sum()) * np.sqrt(p * (1 - p) / N_GRID)
    groups = defaultdict(float)
    for g5, s_ in zip(zip(G["b5"][mask], G["c5"][mask]), sd):
        groups[g5] += s_
    return float(sum(v * v for v in groups.values()))


def ensemble(mask_fn, key):
    """-> (ensemble value, min, max over models, 95% MC interval low, high)."""
    vals, vars_ = [], []
    for m in MODELS:
        G = GRIDS[m]
        mk = mask_fn(G)
        vals.append(wavg(G, mk, key)); vars_.append(wvar(G, mk, key))
    val = float(np.mean(vals))
    se = float(np.sqrt(np.sum(vars_)) / len(MODELS))
    return val, min(vals), max(vals), max(0.0, val - Z95 * se), min(1.0, val + Z95 * se)


def threat_analysis(n=20000, seed=20261207, min_share=0.01):
    """Blend model, Brann 0-2 v Braga and 0-2 at Gent: who finishes above Brann?"""
    import sim
    b = sim.IDX["Brann"]
    f5 = int(np.where((sim.FH == b) & (sim.FMD == 5))[0][0])
    f6 = int(np.where((sim.FA == b) & (sim.FMD == 6))[0][0])
    rng = np.random.default_rng(seed)
    hg, ag = sim.sample("blend", n, rng, fixed={f5: (0, 2), f6: (2, 0)})
    k, pts, gd, gf = sim.keys(hg, ag)
    above = (k > k[:, [b]]).mean(0)
    rank = 1 + (k > k[:, [b]]).sum(1)
    order = [i for i in np.argsort(-above) if i != b and above[i] >= min_share]
    return [(sim.TEAMS[i], float(above[i])) for i in order], float((rank <= 24).mean()), \
        int(pts[0, b]), int(gd[0, b]), n


def main():
    print("# UEFA Conference League 2026/27 — ligafasen: Branns sjanser\n")
    print("## 1. Om dataene\n")
    print("- Status: etter runde 4 (kamper spilt til og med 26. november 2026). "
          "Brann har 7 poeng og målforskjell +1 (8–7).")
    print("- Kilde: Wikipedia-siden for ligafasen (tabell og resultater).")
    print("- Gjenstående kamper: runde 5 torsdag 10. desember 2026 (Brann–Braga, hjemme) og "
          "runde 6 torsdag 17. desember 2026 (Gent–Brann, borte).")
    print(f"- Antall simuleringer: {nf(N_FULL)} av hele ligafasen per modell ({len(MODELS)} modeller), "
          f"pluss {nf(N_GRID)} per resultatkombinasjon i Brann-rutenettet (5 × 5 × 5 × 5 = 625 resultatkombinasjoner per modell).\n")

    print("## 2. Metode\n")
    print("Hver modell trekker mål for de gjenstående kampene fra Poisson-fordelinger og rangerer "
          "tabellen. Modellene:\n")
    for m in MODELS:
        print(f"- `{m}`: {MODEL_DESC.get(m, '')}")
    print("\nRangering ved poenglikhet (UEFA, ligafase): poeng, målforskjell, mål scoret, "
          "bortemål scoret, seiere, borteseiere, motstandernes samlede poeng, motstandernes samlede "
          "målforskjell, motstandernes samlede mål scoret, deretter (proxy) Elo-rangering "
          "(lag med lik Elo-verdi skilles etter lagrekkefølge i koden).\n")
    print("Videre: plassene 1–8 går til åttedelsfinale, 9–24 til sluttspillkamper "
          "(9–16 seedet), 25–36 er ute. «Ensemble» betyr snitt over alle modellene.\n")
    print("Scenariovektene (sannsynligheten for hver resultatkombinasjon) bruker uavhengige Poisson-rater "
          "fra `rates()`. De ignorerer derfor den ekstra korrelasjonen i `blend+draw`, spredningen i "
          "`elo-noise` og MD6-straffen i `blend+motiv`; effekten på hovedtallene er ubetydelig.\n")
    print("Elo-til-mål-oversettelsen er snittbevarende: for alle modeller unntatt `flat` skaleres "
          "hjemme- og bortratene slik at snittet over de 36 gjenstående kampene er likt det observerte "
          "hjemme-/bortesnittet fra de 72 spilte kampene.\n")
    print("**Forbehold:** Elo-rangeringene er estimert for hånd (omtrentlige verdier, ikke hentet "
          "fra en offisiell kilde). Modeller med Elo-andel (`elo`, `blend*`, `elo-noise`) er derfor "
          "bare så gode som disse anslagene; spennet mellom modellene viser noe av denne usikkerheten.\n")

    print("## 3. Hele tabellen (ensemble)\n")
    avg = {k: np.mean([R["models"][m][k] for m in MODELS], 0) for k in ("top8", "top24", "mean_pts", "mean_pos")}
    print("| # | Lag | Snittpoeng | Topp 8 % | 9-24 % | Ute % |")
    print("|---|---|---|---|---|---|")
    for r, i in enumerate(np.argsort(avg["mean_pos"]), 1):
        name = f"**{TEAMS[i]}**" if i == B else TEAMS[i]
        print(f"| {r} | {name} | {avg['mean_pts'][i]:.1f} | {pct(avg['top8'][i])} | "
              f"{pct(avg['top24'][i] - avg['top8'][i])} | {pct(1 - avg['top24'][i])} |")

    print("\n## 4. Brann per modell\n")
    print("| Modell | Topp 8 % | Topp 16 (seedet) % | Topp 24 % | Snittplass | Poeng 8.-plass (median) | Poeng 24.-plass (median) |")
    print("|---|---|---|---|---|---|---|")
    med = lambda h: int(np.searchsorted(np.cumsum(h) / np.sum(h), 0.5))
    for m in MODELS:
        d = R["models"][m]
        print(f"| {m} | {pct(d['top8'][B])} | {pct(d['top16'][B])} | {pct(d['top24'][B])} | "
              f"{d['mean_pos'][B]:.1f} | {med(d['pts8'])} | {med(d['pts24'])} |")

    print("\n## 5. Brann etter utfall (S = seier, U = uavgjort, T = tap)\n")
    print("Ensemble; scorelinjer vektet etter sannsynlighet. Sannsynlighet for utfallet fra hele simuleringen.\n")
    print("| Braga (hjemme) | Gent (borte) | Sanns. for utfallet % | Topp 8 % | Topp 16 % | Topp 24 % | Spenn topp 24 (min–maks modeller) |")
    print("|---|---|---|---|---|---|---|")
    for a in (1, 0, -1):
        for b in (1, 0, -1):
            mf = lambda G, a=a, b=b: (res(G["b5"], G["c5"]) == a) & (res(G["b6"], G["c6"]) == b)
            e8, e16, e24 = ensemble(mf, "t8"), ensemble(mf, "t16"), ensemble(mf, "t24")
            p = np.mean([R["models"][m]["brann_cat_full"][f"{a},{b}"][0] for m in MODELS])
            print(f"| {lab[a]} | {lab[b]} | {pct(p)} | {pct(e8[0])} | {pct(e16[0])} | {pct(e24[0])} | "
                  f"{pct(e24[1])}–{pct(e24[2])} |")

    print("\n## 6. To tap — etter samlet målforskjell i de to kampene\n")
    print("Brann taper begge kamper (0 poeng, 7 poeng totalt). Raden for samlet målforskjell -4 "
          "er svaret på eksempelet i spørsmålet.\n")
    print("**MC-støy (95 %), Monte Carlo-intervall:** for hver modell er verdien et vektet snitt over "
          "scorelinjer, `Σ w_i·p_i / W` med `W = Σ w_i` over kategoriens ruter, der hver rute har "
          f"binomial standardfeil `√(p_i(1−p_i)/n)` med n = {nf(N_GRID)}. Alle ruter med samme "
          "(Brann–Braga-score) deler de samme n trekkene (de 25 Gent-scorelinjene gjenbruker "
          "trekkene), så ruter i samme gruppe g behandles som perfekt korrelerte: "
          "`SD_g = Σ_{i∈g} (w_i/W)·√(p_i(1−p_i)/n)`. Grupper er uavhengige: "
          "`Var_modell = Σ_g SD_g²`. Modellene bruker separate trekk og antas uavhengige: "
          f"`Var_ensemble = (1/M²)·Σ_modeller Var_modell`, M = {len(MODELS)}. "
          "Intervall = verdi ± 1,96·√Var_ensemble, avgrenset til [0, 1]. "
          "Dette er en konservativ øvre grense for **Monte Carlo-støy**, ikke modellusikkerhet; "
          "spennet min–maks over modellene viser den reelle modellusikkerheten, og står derfor først.\n")
    print("| Samlet MF | Topp 24 % (ensemble) | Min–maks over modeller | MC-støy (95 %) | Topp 16 % |")
    print("|---|---|---|---|---|")
    for tgd in range(-2, -9, -1):
        mf = lambda G, tgd=tgd: (G["b5"] < G["c5"]) & (G["b6"] < G["c6"]) & (tgd_of(G) == tgd)
        v, lo, hi, ilo, ihi = ensemble(mf, "t24")
        v16 = ensemble(mf, "t16")[0]
        row = f"{tgd:+d} | {pct(v)} | {pct(lo)}–{pct(hi)} | {pct(ilo)}–{pct(ihi)} | {pct(v16)}"
        if tgd == -4:
            row = f"**{tgd:+d}** | **{pct(v).strip()}** | **{pct(lo).strip()}–{pct(hi).strip()}** | " \
                  f"**{pct(ilo).strip()}–{pct(ihi).strip()}** | **{pct(v16).strip()}** ◀ -4"
        print(f"| {row} |")

    print("\n### 6b. To tap med -4 totalt: hver resultatkombinasjon\n")
    print("| Brann–Braga | Gent–Brann | Brann sluttsum (poeng, MF, mål) | Topp 24 % (ensemble) | Min–maks |")
    print("|---|---|---|---|---|")
    G0 = GRIDS[MODELS[0]]
    mk0 = (G0["b5"] < G0["c5"]) & (G0["b6"] < G0["c6"]) & (tgd_of(G0) == -4)
    rows = []
    for idx in np.where(mk0)[0]:
        v = [GRIDS[m]["t24"][idx] for m in MODELS]
        b5, c5, b6, c6 = (int(G0[k][idx]) for k in ("b5", "c5", "b6", "c6"))
        rows.append((np.mean(v), b5, c5, b6, c6, min(v), max(v)))
    for mv, b5, c5, b6, c6, lo, hi in sorted(rows, key=lambda r: (r[1] + r[3]), reverse=True):
        print(f"| {b5}-{c5} | {c6}-{b6} | 7 p, MF -3, {8 + b5 + b6} mål | {pct(mv)} | {pct(lo)}–{pct(hi)} |")

    cols = list(range(-6, 7))
    for num, key, title in ((7, "t24", "topp 24 %"), (None, "t8", "topp 8 %, direkte til åttedelsfinale")):
        head = "## 7. Poeng × målforskjell" if num else "### 7b. Poeng × målforskjell"
        print(f"\n{head} → {title} (ensemble)\n")
        print("Poeng hentet og samlet målforskjell i de to kampene. «—» = umulig kombinasjon.\n")
        print("| Poeng \\ MF | " + " | ".join(f"{c:+d}" for c in cols) + " |")
        print("|---" * (len(cols) + 1) + "|")
        for p in (0, 1, 2, 3, 4, 6):
            row = []
            for c in cols:
                v = []
                for m in MODELS:
                    G = GRIDS[m]
                    mk = (pts_of(G["b5"], G["c5"]) + pts_of(G["b6"], G["c6"]) == p) & (tgd_of(G) == c)
                    if G["w"][mk].sum() > 0:  # wavg asserts on an empty category
                        v.append(wavg(G, mk, key))
                row.append(pct(np.mean(v)).strip() if len(v) == len(MODELS) else "—")
            print(f"| {p} | " + " | ".join(row) + " |")

    teams, p24, bp, bgd, n = threat_analysis()
    print("\n## 8. Hvem må Brann frykte? (to tap, samlet MF -4)\n")
    print(f"Modell `blend`, {nf(n)} simuleringer (fast seed) av de 34 andre kampene, med Brann–Braga 0–2 "
          f"og Gent–Brann 2–0. Brann ender da på {bp} poeng og målforskjell {bgd:+d}. "
          f"Sannsynlighet for topp 24 i denne kjøringen: **{pct(p24).strip()} %**.\n")
    print("Tabellen viser lag som ender over Brann i minst 1 % av simuleringene.\n")
    print("| Lag | Ender over Brann % |")
    print("|---|---|")
    for t, s in teams:
        print(f"| {t} | {pct(s)} |")


if __name__ == "__main__":
    main()
