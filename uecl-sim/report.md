# UEFA Conference League 2026/27 — ligafasen: Branns sjanser

## 1. Om dataene

- Status: etter runde 4 (kamper spilt til og med 26. november 2026). Brann har 7 poeng og målforskjell +1 (8–7).
- Kilde: Wikipedia-siden for ligafasen (tabell og resultater).
- Gjenstående kamper: runde 5 torsdag 10. desember 2026 (Brann–Braga, hjemme) og runde 6 torsdag 17. desember 2026 (Gent–Brann, borte).
- Antall simuleringer: 200 000 av hele ligafasen per modell (8 modeller), pluss 10 000 per resultatkombinasjon i Brann-rutenettet (5 × 5 × 5 × 5 = 625 resultatkombinasjoner per modell).

## 2. Metode

Hver modell trekker mål for de gjenstående kampene fra Poisson-fordelinger og rangerer tabellen. Modellene:

- `flat`: like lag; hjemme-/bortesnitt fra de 72 spilte kampene
- `form`: angreps-/forsvarsstyrke tilpasset de 72 spilte kampene (ridge-skrumpet)
- `elo`: forhåndsstyrke fra omtrentlige Elo-rangeringer (`data.ELO`)
- `blend`: 50/50 log-rate-miks av form og elo
- `blend+draw`: blend med bivariat Poisson (korrelerte mål, flere uavgjorte/lavscorede kamper)
- `blend+motiv`: blend; i runde 6 -25 % angrep for lag uten noe å spille for etter runde 5 (heuristikk: <=3 poeng, dvs. høyst 6 sluttpoeng og nesten sikkert ute, eller >=13 poeng, dvs. topp 8 nær sikret)
- `blend+home`: blend med doblet hjemmefordel
- `elo-noise`: blend, men hver simulering forstyrrer hvert lags Elo med Normal(0, 75) (modellusikkerhet i styrke)

Rangering ved poenglikhet (UEFA, ligafase): poeng, målforskjell, mål scoret, bortemål scoret, seiere, borteseiere, motstandernes samlede poeng, motstandernes samlede målforskjell, motstandernes samlede mål scoret, deretter (proxy) Elo-rangering (lag med lik Elo-verdi skilles etter lagrekkefølge i koden).

Videre: plassene 1–8 går til åttedelsfinale, 9–24 til sluttspillkamper (9–16 seedet), 25–36 er ute. «Ensemble» betyr snitt over alle modellene.

Scenariovektene (sannsynligheten for hver resultatkombinasjon) bruker uavhengige Poisson-rater fra `rates()`. De ignorerer derfor den ekstra korrelasjonen i `blend+draw`, spredningen i `elo-noise` og MD6-straffen i `blend+motiv`; effekten på hovedtallene er ubetydelig.

Elo-til-mål-oversettelsen er snittbevarende: for alle modeller unntatt `flat` skaleres hjemme- og bortratene slik at snittet over de 36 gjenstående kampene er likt det observerte hjemme-/bortesnittet fra de 72 spilte kampene.

**Forbehold:** Elo-rangeringene er estimert for hånd (omtrentlige verdier, ikke hentet fra en offisiell kilde). Modeller med Elo-andel (`elo`, `blend*`, `elo-noise`) er derfor bare så gode som disse anslagene; spennet mellom modellene viser noe av denne usikkerheten.

## 3. Hele tabellen (ensemble)

| # | Lag | Snittpoeng | Topp 8 % | 9-24 % | Ute % |
|---|---|---|---|---|---|
| 1 | Monaco | 15.4 |  99.5 |   0.5 |   0.0 |
| 2 | Brighton | 13.4 |  87.1 |  12.9 |   0.0 |
| 3 | Ajax | 12.5 |  78.7 |  21.3 |   0.0 |
| 4 | Twente | 12.3 |  74.6 |  25.4 |   0.0 |
| 5 | Sint-Truiden | 12.4 |  62.1 |  37.9 |   0.0 |
| 6 | Freiburg | 12.7 |  70.0 |  30.0 |   0.0 |
| 7 | Trabzonspor | 12.1 |  65.9 |  34.1 |   0.0 |
| 8 | Lugano | 11.7 |  58.5 |  41.5 |   0.0 |
| 9 | Panathinaikos | 11.1 |  45.7 |  54.3 |   0.0 |
| 10 | Atalanta | 10.9 |  39.1 |  60.2 |   0.7 |
| 11 | Braga | 10.6 |  32.3 |  67.4 |   0.3 |
| 12 | Copenhagen | 10.1 |  22.7 |  76.6 |   0.6 |
| 13 | Mjallby | 9.5 |  12.5 |  86.6 |   0.9 |
| 14 | **Brann** | 9.5 |  13.2 |  84.9 |   1.9 |
| 15 | Craiova | 9.7 |  14.1 |  82.6 |   3.2 |
| 16 | AGF | 8.4 |   7.0 |  80.0 |  13.1 |
| 17 | Hajduk | 8.6 |   6.0 |  76.9 |  17.1 |
| 18 | Red Star | 8.1 |   3.3 |  78.0 |  18.8 |
| 19 | Nordsjaelland | 8.1 |   1.8 |  80.4 |  17.8 |
| 20 | Jablonec | 7.7 |   3.1 |  75.9 |  21.0 |
| 21 | Gent | 8.0 |   1.3 |  74.9 |  23.8 |
| 22 | Midtjylland | 7.6 |   0.0 |  70.6 |  29.4 |
| 23 | Egnatia | 7.2 |   0.8 |  63.0 |  36.2 |
| 24 | Kairat | 7.2 |   0.7 |  56.3 |  43.0 |
| 25 | Iberia | 6.2 |   0.0 |  45.0 |  55.0 |
| 26 | Borac | 5.6 |   0.0 |  37.0 |  63.0 |
| 27 | Thun | 5.5 |   0.0 |  28.7 |  71.3 |
| 28 | Riga | 5.0 |   0.0 |  25.0 |  75.0 |
| 29 | Zalgiris | 5.0 |   0.0 |  14.3 |  85.7 |
| 30 | CSKA | 3.9 |   0.0 |  15.8 |  84.2 |
| 31 | Escaldes | 4.5 |   0.0 |  13.4 |  86.6 |
| 32 | Getafe | 4.1 |   0.0 |  11.6 |  88.4 |
| 33 | Hearts | 4.0 |   0.0 |  14.1 |  85.9 |
| 34 | Lincoln | 4.4 |   0.0 |   9.6 |  90.4 |
| 35 | Pafos | 3.6 |   0.0 |   8.3 |  91.7 |
| 36 | KuPS | 3.2 |   0.0 |   5.0 |  95.0 |

## 4. Brann per modell

| Modell | Topp 8 % | Topp 16 (seedet) % | Topp 24 % | Snittplass | Poeng 8.-plass (median) | Poeng 24.-plass (median) |
|---|---|---|---|---|---|---|
| flat |  19.0 |  68.0 |  97.4 | 13.7 | 11 | 7 |
| form |  17.0 |  67.1 |  98.0 | 13.9 | 11 | 7 |
| elo |   8.6 |  53.5 |  98.4 | 15.8 | 12 | 6 |
| blend |  12.4 |  60.2 |  98.3 | 15.0 | 12 | 7 |
| blend+draw |  11.9 |  59.8 |  98.5 | 15.0 | 12 | 7 |
| blend+motiv |  12.1 |  59.9 |  97.9 | 15.1 | 12 | 7 |
| blend+home |  11.5 |  63.3 |  98.2 | 14.8 | 12 | 7 |
| elo-noise |  12.9 |  60.4 |  98.1 | 14.9 | 12 | 7 |

## 5. Brann etter utfall (S = seier, U = uavgjort, T = tap)

Ensemble; scorelinjer vektet etter sannsynlighet. Sannsynlighet for utfallet fra hele simuleringen.

| Braga (hjemme) | Gent (borte) | Sanns. for utfallet % | Topp 8 % | Topp 16 % | Topp 24 % | Spenn topp 24 (min–maks modeller) |
|---|---|---|---|---|---|---|
| S | S |  10.8 |  98.9 | 100.0 | 100.0 | 100.0–100.0 |
| S | U |  10.3 |  16.8 | 100.0 | 100.0 | 100.0–100.0 |
| S | T |  20.2 |   0.2 |  97.9 | 100.0 | 100.0–100.0 |
| U | S |   6.6 |   8.2 | 100.0 | 100.0 | 100.0–100.0 |
| U | U |   6.4 |   0.0 |  72.4 | 100.0 | 100.0–100.0 |
| U | T |  12.4 |   0.0 |   3.5 | 100.0 |  99.9–100.0 |
| T | S |   8.7 |   0.0 |  98.8 | 100.0 | 100.0–100.0 |
| T | U |   8.4 |   0.0 |   6.2 | 100.0 | 100.0–100.0 |
| T | T |  16.3 |   0.0 |   0.0 |  89.2 |  82.6– 92.7 |

## 6. To tap — etter samlet målforskjell i de to kampene

Brann taper begge kamper (0 poeng, 7 poeng totalt). Raden for samlet målforskjell -4 er svaret på eksempelet i spørsmålet.

**MC-støy (95 %), Monte Carlo-intervall:** for hver modell er verdien et vektet snitt over scorelinjer, `Σ w_i·p_i / W` med `W = Σ w_i` over kategoriens ruter, der hver rute har binomial standardfeil `√(p_i(1−p_i)/n)` med n = 10 000. Alle ruter med samme (Brann–Braga-score) deler de samme n trekkene (de 25 Gent-scorelinjene gjenbruker trekkene), så ruter i samme gruppe g behandles som perfekt korrelerte: `SD_g = Σ_{i∈g} (w_i/W)·√(p_i(1−p_i)/n)`. Grupper er uavhengige: `Var_modell = Σ_g SD_g²`. Modellene bruker separate trekk og antas uavhengige: `Var_ensemble = (1/M²)·Σ_modeller Var_modell`, M = 8. Intervall = verdi ± 1,96·√Var_ensemble, avgrenset til [0, 1]. Dette er en konservativ øvre grense for **Monte Carlo-støy**, ikke modellusikkerhet; spennet min–maks over modellene viser den reelle modellusikkerheten, og står derfor først.

| Samlet MF | Topp 24 % (ensemble) | Min–maks over modeller | MC-støy (95 %) | Topp 16 % |
|---|---|---|---|---|
| -2 |  96.7 |  94.3– 97.9 |  96.6– 96.7 |   0.0 |
| -3 |  92.4 |  87.2– 95.3 |  92.4– 92.5 |   0.0 |
| **-4** | **85.1** | **75.2–90.6** | **85.0–85.2** | **0.0** ◀ -4 |
| -5 |  74.8 |  60.1– 82.9 |  74.7– 74.9 |   0.0 |
| -6 |  69.6 |  53.1– 78.9 |  69.5– 69.7 |   0.0 |
| -7 |  66.9 |  49.1– 77.3 |  66.7– 67.1 |   0.0 |
| -8 |  64.7 |  45.6– 76.1 |  64.4– 65.1 |   0.0 |

### 6b. To tap med -4 totalt: hver resultatkombinasjon

| Brann–Braga | Gent–Brann | Brann sluttsum (poeng, MF, mål) | Topp 24 % (ensemble) | Min–maks |
|---|---|---|---|---|
| 1-4 | 4-3 | 7 p, MF -3, 12 mål |  85.8 |  76.2– 91.0 |
| 2-4 | 4-2 | 7 p, MF -3, 12 mål |  85.6 |  76.0– 90.6 |
| 3-4 | 4-1 | 7 p, MF -3, 12 mål |  85.4 |  76.0– 90.9 |
| 0-3 | 4-3 | 7 p, MF -3, 11 mål |  85.5 |  76.3– 91.1 |
| 1-3 | 4-2 | 7 p, MF -3, 11 mål |  85.4 |  75.9– 90.8 |
| 1-4 | 3-2 | 7 p, MF -3, 11 mål |  85.8 |  76.1– 91.0 |
| 2-3 | 4-1 | 7 p, MF -3, 11 mål |  85.5 |  75.8– 91.2 |
| 2-4 | 3-1 | 7 p, MF -3, 11 mål |  85.6 |  76.0– 90.6 |
| 3-4 | 3-0 | 7 p, MF -3, 11 mål |  85.4 |  75.9– 90.9 |
| 0-2 | 4-2 | 7 p, MF -3, 10 mål |  85.5 |  75.8– 90.2 |
| 0-3 | 3-2 | 7 p, MF -3, 10 mål |  85.4 |  76.3– 91.1 |
| 1-2 | 4-1 | 7 p, MF -3, 10 mål |  85.4 |  75.4– 91.0 |
| 1-3 | 3-1 | 7 p, MF -3, 10 mål |  85.4 |  75.8– 90.8 |
| 1-4 | 2-1 | 7 p, MF -3, 10 mål |  85.8 |  76.1– 91.0 |
| 2-3 | 3-0 | 7 p, MF -3, 10 mål |  85.5 |  75.6– 91.2 |
| 2-4 | 2-0 | 7 p, MF -3, 10 mål |  85.5 |  75.9– 90.6 |
| 0-1 | 4-1 | 7 p, MF -3, 9 mål |  85.1 |  75.0– 90.7 |
| 0-2 | 3-1 | 7 p, MF -3, 9 mål |  85.3 |  75.5– 90.1 |
| 0-3 | 2-1 | 7 p, MF -3, 9 mål |  85.3 |  76.0– 91.0 |
| 1-2 | 3-0 | 7 p, MF -3, 9 mål |  85.2 |  75.0– 90.9 |
| 1-3 | 2-0 | 7 p, MF -3, 9 mål |  85.1 |  75.3– 90.7 |
| 1-4 | 1-0 | 7 p, MF -3, 9 mål |  85.6 |  75.7– 90.9 |
| 0-1 | 3-0 | 7 p, MF -3, 8 mål |  84.4 |  73.8– 90.3 |
| 0-2 | 2-0 | 7 p, MF -3, 8 mål |  84.7 |  74.4– 89.8 |
| 0-3 | 1-0 | 7 p, MF -3, 8 mål |  84.6 |  74.9– 90.7 |

## 7. Poeng × målforskjell → topp 24 % (ensemble)

Poeng hentet og samlet målforskjell i de to kampene. «—» = umulig kombinasjon.

| Poeng \ MF | -6 | -5 | -4 | -3 | -2 | -1 | +0 | +1 | +2 | +3 | +4 | +5 | +6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 69.6 | 74.8 | 85.1 | 92.4 | 96.7 | — | — | — | — | — | — | — | — |
| 1 | — | — | 99.8 | 99.9 | 100.0 | 100.0 | — | — | — | — | — | — | — |
| 2 | — | — | — | — | — | — | 100.0 | — | — | — | — | — | — |
| 3 | — | — | — | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | — | — | — |
| 4 | — | — | — | — | — | — | — | 100.0 | 100.0 | 100.0 | 100.0 | — | — |
| 6 | — | — | — | — | — | — | — | — | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

### 7b. Poeng × målforskjell → topp 8 %, direkte til åttedelsfinale (ensemble)

Poeng hentet og samlet målforskjell i de to kampene. «—» = umulig kombinasjon.

| Poeng \ MF | -6 | -5 | -4 | -3 | -2 | -1 | +0 | +1 | +2 | +3 | +4 | +5 | +6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | — | — | — | — | — | — | — | — |
| 1 | — | — | 0.0 | 0.0 | 0.0 | 0.0 | — | — | — | — | — | — | — |
| 2 | — | — | — | — | — | — | 0.0 | — | — | — | — | — | — |
| 3 | — | — | — | 0.0 | 0.0 | 0.0 | 0.0 | 0.2 | 0.8 | 1.6 | — | — | — |
| 4 | — | — | — | — | — | — | — | 8.9 | 14.8 | 27.3 | 37.8 | — | — |
| 6 | — | — | — | — | — | — | — | — | 98.1 | 98.9 | 99.6 | 99.9 | 100.0 |

## 8. Hvem må Brann frykte? (to tap, samlet MF -4)

Modell `blend`, 20 000 simuleringer (fast seed) av de 34 andre kampene, med Brann–Braga 0–2 og Gent–Brann 2–0. Brann ender da på 7 poeng og målforskjell -3. Sannsynlighet for topp 24 i denne kjøringen: **87.2 %**.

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
| Copenhagen |  99.0 |
| Mjallby |  98.2 |
| Craiova |  89.9 |
| AGF |  80.5 |
| Nordsjaelland |  78.3 |
| Red Star |  74.3 |
| Hajduk |  74.2 |
| Jablonec |  69.0 |
| Midtjylland |  61.2 |
| Egnatia |  57.1 |
| Kairat |  49.3 |
| Iberia |  36.1 |
| Borac |  27.0 |
| Thun |  18.3 |
| CSKA |  16.7 |
| Riga |  16.5 |
| Hearts |  12.6 |
| Getafe |  11.1 |
| Escaldes |   6.0 |
| Zalgiris |   5.4 |
| Pafos |   4.3 |
| Lincoln |   1.9 |
