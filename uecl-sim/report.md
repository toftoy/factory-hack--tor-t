# UEFA Conference League 2026/27 — ligafasen: Branns sjanser

## 1. Om dataene

- Status: etter runde 4 (kamper spilt til og med 26. november 2026). Brann har 7 poeng og målforskjell +1 (8–7).
- Kilde: Wikipedia-siden for ligafasen (tabell og resultater).
- Gjenstående kamper: runde 5 torsdag 10. desember 2026 (Brann–Braga, hjemme) og runde 6 torsdag 17. desember 2026 (Gent–Brann, borte).
- Antall simuleringer: 200,000 av hele ligafasen per modell (8 modeller), pluss 10,000 per resultatkombinasjon i Brann-rutenettet (25 × 25 scorelinjer per modell).

## 2. Metode

Hver modell trekker mål for de gjenstående kampene fra Poisson-fordelinger og rangerer tabellen. Modellene:

- `flat`: like lag; hjemme-/bortesnitt fra de 72 spilte kampene
- `form`: angreps-/forsvarsstyrke tilpasset de 72 spilte kampene (ridge-skrumpet)
- `elo`: forhåndsstyrke fra omtrentlige Elo-rangeringer (`data.ELO`)
- `blend`: 50/50 log-rate-miks av form og elo
- `blend+draw`: blend med bivariat Poisson (korrelerte mål, flere uavgjorte/lavscorede kamper)
- `blend+motiv`: blend; i runde 6 -25 % angrep for lag uten noe å spille for etter runde 5 (>=16 eller <=4 poeng)
- `blend+home`: blend med doblet hjemmefordel
- `elo-noise`: blend, men hver simulering forstyrrer hvert lags Elo med Normal(0, 75) (modellusikkerhet i styrke)

Rangering ved poenglikhet (UEFA, ligafase): poeng, målforskjell, mål scoret, bortemål scoret, seiere, borteseiere, motstandernes samlede poeng, motstandernes samlede målforskjell, motstandernes samlede mål scoret, deretter (proxy) Elo-rangering.

Videre: plassene 1–8 går til åttedelsfinale, 9–24 til sluttspillkamper (9–16 seedet), 25–36 er ute. «Ensemble» betyr snitt over alle modellene.

**Forbehold:** Elo-rangeringene er estimert for hånd (omtrentlige verdier, ikke hentet fra en offisiell kilde). Modeller med Elo-andel (`elo`, `blend*`, `elo-noise`) er derfor bare så gode som disse anslagene; spennet mellom modellene viser noe av denne usikkerheten.

## 3. Hele tabellen (ensemble)

| # | Lag | Snittpoeng | Topp 8 % | 9-24 % | Ute % |
|---|---|---|---|---|---|
| 1 | Monaco | 15.5 |  99.5 |   0.5 |   0.0 |
| 2 | Brighton | 13.4 |  87.1 |  12.9 |   0.0 |
| 3 | Ajax | 12.5 |  79.1 |  20.9 |   0.0 |
| 4 | Twente | 12.3 |  74.7 |  25.3 |   0.0 |
| 5 | Sint-Truiden | 12.4 |  61.8 |  38.2 |   0.0 |
| 6 | Freiburg | 12.8 |  70.2 |  29.8 |   0.0 |
| 7 | Trabzonspor | 12.1 |  65.8 |  34.2 |   0.0 |
| 8 | Lugano | 11.6 |  58.0 |  42.0 |   0.0 |
| 9 | Panathinaikos | 11.1 |  44.9 |  55.1 |   0.0 |
| 10 | Atalanta | 11.0 |  40.0 |  59.4 |   0.7 |
| 11 | Braga | 10.6 |  32.4 |  67.3 |   0.3 |
| 12 | Copenhagen | 10.1 |  23.0 |  76.4 |   0.6 |
| 13 | Mjallby | 9.5 |  12.3 |  86.6 |   1.0 |
| 14 | **Brann** | 9.5 |  13.2 |  84.9 |   1.9 |
| 15 | Craiova | 9.7 |  14.2 |  82.5 |   3.3 |
| 16 | AGF | 8.4 |   6.9 |  80.3 |  12.9 |
| 17 | Hajduk | 8.6 |   6.0 |  77.0 |  17.0 |
| 18 | Red Star | 8.1 |   3.2 |  78.2 |  18.5 |
| 19 | Nordsjaelland | 8.2 |   1.8 |  80.8 |  17.4 |
| 20 | Jablonec | 7.7 |   3.1 |  76.4 |  20.6 |
| 21 | Gent | 8.0 |   1.3 |  75.1 |  23.6 |
| 22 | Midtjylland | 7.6 |   0.0 |  70.9 |  29.1 |
| 23 | Egnatia | 7.2 |   0.8 |  63.1 |  36.1 |
| 24 | Kairat | 7.2 |   0.7 |  56.3 |  43.0 |
| 25 | Iberia | 6.2 |   0.0 |  44.7 |  55.3 |
| 26 | Borac | 5.6 |   0.0 |  37.1 |  62.9 |
| 27 | Thun | 5.5 |   0.0 |  28.8 |  71.2 |
| 28 | Riga | 5.0 |   0.0 |  24.8 |  75.2 |
| 29 | Zalgiris | 5.0 |   0.0 |  14.2 |  85.8 |
| 30 | CSKA | 3.9 |   0.0 |  15.6 |  84.4 |
| 31 | Escaldes | 4.4 |   0.0 |  13.2 |  86.8 |
| 32 | Getafe | 4.1 |   0.0 |  11.2 |  88.8 |
| 33 | Hearts | 4.0 |   0.0 |  13.9 |  86.1 |
| 34 | Lincoln | 4.4 |   0.0 |   9.4 |  90.6 |
| 35 | Pafos | 3.6 |   0.0 |   8.3 |  91.7 |
| 36 | KuPS | 3.2 |   0.0 |   4.9 |  95.1 |

## 4. Brann per modell

| Modell | Topp 8 % | Topp 16 (seedet) % | Topp 24 % | Snittplass | Poeng 8.-plass (median) | Poeng 24.-plass (median) |
|---|---|---|---|---|---|---|
| flat |  19.0 |  68.0 |  97.4 | 13.7 | 11 | 7 |
| form |  17.0 |  67.3 |  98.0 | 13.9 | 12 | 7 |
| elo |   8.6 |  53.3 |  98.1 | 16.0 | 12 | 6 |
| blend |  12.4 |  60.2 |  98.2 | 15.0 | 12 | 7 |
| blend+draw |  11.8 |  59.7 |  98.4 | 15.0 | 12 | 7 |
| blend+motiv |  12.3 |  59.7 |  98.2 | 15.1 | 12 | 7 |
| blend+home |  11.3 |  63.1 |  98.1 | 14.9 | 12 | 7 |
| elo-noise |  12.8 |  60.1 |  98.0 | 15.0 | 12 | 7 |

## 5. Brann etter utfall (S = seier, U = uavgjort, T = tap)

Ensemble; scorelinjer vektet etter sannsynlighet. Sannsynlighet for utfallet fra hele simuleringen.

| Braga (hjemme) | Gent (borte) | Sanns. for utfallet % | Topp 8 % | Topp 16 % | Topp 24 % | Spenn topp 24 (min–maks modeller) |
|---|---|---|---|---|---|---|
| S | S |  10.9 |  98.8 | 100.0 | 100.0 | 100.0–100.0 |
| S | U |  10.1 |  16.3 | 100.0 | 100.0 | 100.0–100.0 |
| S | T |  20.6 |   0.2 |  97.7 | 100.0 | 100.0–100.0 |
| U | S |   6.4 |   8.0 | 100.0 | 100.0 | 100.0–100.0 |
| U | U |   6.1 |   0.0 |  71.6 | 100.0 | 100.0–100.0 |
| U | T |  12.3 |   0.0 |   3.4 | 100.0 |  99.9–100.0 |
| T | S |   8.8 |   0.0 |  98.8 | 100.0 | 100.0–100.0 |
| T | U |   8.2 |   0.0 |   6.0 | 100.0 | 100.0–100.0 |
| T | T |  16.6 |   0.0 |   0.0 |  89.0 |  82.6– 92.0 |

## 6. To tap — etter samlet målforskjell i de to kampene

Brann taper begge kamper (0 poeng, 7 poeng totalt). Raden for samlet målforskjell -4 er svaret på eksempelet i spørsmålet.

**95 % Monte Carlo-intervall:** for hver modell er verdien et vektet snitt over scorelinjer, `Σ w_i·p_i / W` med `W = Σ w_i` over kategoriens ruter, der hver rute har binomial standardfeil `√(p_i(1−p_i)/n)` med n = 10,000. Alle ruter med samme (Brann–Braga-score) deler de samme n trekkene (de 25 Gent-scorelinjene gjenbruker trekkene), så ruter i samme gruppe g behandles som perfekt korrelerte: `SD_g = Σ_{i∈g} (w_i/W)·√(p_i(1−p_i)/n)`. Grupper er uavhengige: `Var_modell = Σ_g SD_g²`. Modellene bruker separate trekk og antas uavhengige: `Var_ensemble = (1/M²)·Σ_modeller Var_modell`, M = 8. Intervall = verdi ± 1,96·√Var_ensemble, avgrenset til [0, 1]. Dette er en konservativ øvre grense for **Monte Carlo-støy**, ikke modellusikkerhet; spennet min–maks over modellene viser den reelle modellusikkerheten.

| Samlet MF | Topp 24 % (ensemble) | Min–maks over modeller | 95 % MC-intervall | Topp 16 % |
|---|---|---|---|---|
| -2 |  96.6 |  94.3– 97.6 |  96.5– 96.7 |   0.0 |
| -3 |  92.4 |  87.2– 94.9 |  92.3– 92.5 |   0.0 |
| **-4** | **85.2** | **75.2–90.2** | **85.1–85.3** | **0.0** ◀ -4 |
| -5 |  75.2 |  60.1– 82.7 |  75.1– 75.3 |   0.0 |
| -6 |  70.0 |  53.1– 78.8 |  69.8– 70.1 |   0.0 |
| -7 |  67.3 |  49.1– 76.7 |  67.1– 67.5 |   0.0 |
| -8 |  65.1 |  45.6– 75.1 |  64.7– 65.4 |   0.0 |

### 6b. To tap med -4 totalt: hver resultatkombinasjon

| Brann–Braga | Gent–Brann | Brann sluttsum (poeng, MF, mål) | Topp 24 % (ensemble) | Min–maks |
|---|---|---|---|---|
| 1-4 | 4-3 | 7 p, MF -3, 12 mål |  85.7 |  76.2– 91.0 |
| 2-4 | 4-2 | 7 p, MF -3, 12 mål |  85.7 |  76.0– 90.3 |
| 3-4 | 4-1 | 7 p, MF -3, 12 mål |  85.6 |  76.0– 90.2 |
| 0-3 | 4-3 | 7 p, MF -3, 11 mål |  85.6 |  76.3– 90.1 |
| 1-3 | 4-2 | 7 p, MF -3, 11 mål |  85.6 |  75.9– 90.8 |
| 1-4 | 3-2 | 7 p, MF -3, 11 mål |  85.7 |  76.1– 91.0 |
| 2-3 | 4-1 | 7 p, MF -3, 11 mål |  85.5 |  75.8– 90.5 |
| 2-4 | 3-1 | 7 p, MF -3, 11 mål |  85.7 |  76.0– 90.3 |
| 3-4 | 3-0 | 7 p, MF -3, 11 mål |  85.6 |  75.9– 90.2 |
| 0-2 | 4-2 | 7 p, MF -3, 10 mål |  85.6 |  75.8– 90.4 |
| 0-3 | 3-2 | 7 p, MF -3, 10 mål |  85.6 |  76.3– 90.1 |
| 1-2 | 4-1 | 7 p, MF -3, 10 mål |  85.6 |  75.4– 90.4 |
| 1-3 | 3-1 | 7 p, MF -3, 10 mål |  85.6 |  75.8– 90.8 |
| 1-4 | 2-1 | 7 p, MF -3, 10 mål |  85.7 |  76.1– 91.0 |
| 2-3 | 3-0 | 7 p, MF -3, 10 mål |  85.4 |  75.6– 90.4 |
| 2-4 | 2-0 | 7 p, MF -3, 10 mål |  85.6 |  75.9– 90.3 |
| 0-1 | 4-1 | 7 p, MF -3, 9 mål |  85.2 |  75.0– 90.4 |
| 0-2 | 3-1 | 7 p, MF -3, 9 mål |  85.4 |  75.5– 90.2 |
| 0-3 | 2-1 | 7 p, MF -3, 9 mål |  85.4 |  76.0– 90.0 |
| 1-2 | 3-0 | 7 p, MF -3, 9 mål |  85.3 |  75.0– 90.3 |
| 1-3 | 2-0 | 7 p, MF -3, 9 mål |  85.3 |  75.3– 90.6 |
| 1-4 | 1-0 | 7 p, MF -3, 9 mål |  85.4 |  75.7– 90.9 |
| 0-1 | 3-0 | 7 p, MF -3, 8 mål |  84.5 |  73.8– 90.0 |
| 0-2 | 2-0 | 7 p, MF -3, 8 mål |  84.7 |  74.4– 89.7 |
| 0-3 | 1-0 | 7 p, MF -3, 8 mål |  84.7 |  74.9– 89.5 |

## 7. Poeng × målforskjell → topp 24 % (ensemble)

Poeng hentet og samlet målforskjell i de to kampene. «—» = umulig kombinasjon.

| Poeng \ MF | -6 | -5 | -4 | -3 | -2 | -1 | +0 | +1 | +2 | +3 | +4 | +5 | +6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 70.0 | 75.2 | 85.2 | 92.4 | 96.6 | — | — | — | — | — | — | — | — |
| 1 | — | — | 99.8 | 99.9 | 100.0 | 100.0 | — | — | — | — | — | — | — |
| 2 | — | — | — | — | — | — | 100.0 | — | — | — | — | — | — |
| 3 | — | — | — | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | — | — | — |
| 4 | — | — | — | — | — | — | — | 100.0 | 100.0 | 100.0 | 100.0 | — | — |
| 6 | — | — | — | — | — | — | — | — | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

### 7b. Poeng × målforskjell → topp 8 % (direkte til åttedelsfinale) (ensemble)

Poeng hentet og samlet målforskjell i de to kampene. «—» = umulig kombinasjon.

| Poeng \ MF | -6 | -5 | -4 | -3 | -2 | -1 | +0 | +1 | +2 | +3 | +4 | +5 | +6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | — | — | — | — | — | — | — | — |
| 1 | — | — | 0.0 | 0.0 | 0.0 | 0.0 | — | — | — | — | — | — | — |
| 2 | — | — | — | — | — | — | 0.0 | — | — | — | — | — | — |
| 3 | — | — | — | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 0.8 | 1.6 | — | — | — |
| 4 | — | — | — | — | — | — | — | 8.7 | 14.2 | 26.1 | 36.4 | — | — |
| 6 | — | — | — | — | — | — | — | — | 97.9 | 98.8 | 99.6 | 99.9 | 100.0 |

## 8. Hvem må Brann frykte? (to tap, samlet MF -4)

Modell `blend`, 20,000 simuleringer (fast seed) av de 34 andre kampene, med Brann–Braga 0–2 og Gent–Brann 2–0. Brann ender da på 7 poeng og målforskjell -3. Sannsynlighet for topp 24 i denne kjøringen: **87.0 %**.

Tabellen viser lag som ender over Brann i minst 1 % av simuleringene.

| Lag | Ender over Brann % |
|---|---|
| Ajax | 100.0 |
| Braga | 100.0 |
| Brighton | 100.0 |
| Gent | 100.0 |
| Freiburg | 100.0 |
| Panathinaikos | 100.0 |
| Sint-Truiden | 100.0 |
| Lugano | 100.0 |
| Monaco | 100.0 |
| Trabzonspor | 100.0 |
| Twente | 100.0 |
| Atalanta |  99.6 |
| Copenhagen |  98.8 |
| Mjallby |  98.1 |
| Craiova |  90.3 |
| AGF |  80.9 |
| Nordsjaelland |  78.6 |
| Red Star |  75.5 |
| Hajduk |  74.3 |
| Jablonec |  68.7 |
| Midtjylland |  61.7 |
| Egnatia |  56.6 |
| Kairat |  48.7 |
| Iberia |  35.4 |
| Borac |  25.9 |
| Thun |  18.0 |
| CSKA |  17.0 |
| Riga |  16.7 |
| Hearts |  13.1 |
| Getafe |  11.7 |
| Escaldes |   5.7 |
| Zalgiris |   5.3 |
| Pafos |   4.8 |
| Lincoln |   1.9 |
