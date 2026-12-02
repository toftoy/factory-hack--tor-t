# Sandviken-kart: fortau, stier og trapper — design

Dato: 2026-12-02 · Status: til gjennomgang

## Mål

Et interaktivt nettkart over ytre Sandviken i Bergen som fremhever fortau,
stier/gangveier og trapper, med detaljer ved klikk. Data hentes **direkte fra
OpenStreetMap (Overpass API) hver gang kartet åpnes** (alternativ B), slik at
kartet alltid viser ferske data.

## Område

Avgrensningsboks (justerbar konstant `BBOX` øverst i scriptet):
sør ≈ 60.4040, vest ≈ 5.3060, nord ≈ 60.4200, øst ≈ 5.3330
— fra Sandviken kirke / Gamle Bergen til Hegreneset, fra sjøen opp til
Fjellveien. Grensen tegnes som en tynn stiplet ramme i kartet.

## Kategorier (OSM-tagger)

| Kategori | Tagger | Farge |
|---|---|---|
| Trapper | `highway=steps` | rød/oransje, kraftig |
| Stier og gangveier | `highway=path\|footway\|pedestrian\|track`, unntatt `footway=sidewalk\|crossing` | grønn |
| Fortau (egen linje) | `footway=sidewalk` | blå |
| Fortau (merket på gate) | gate med `sidewalk=both\|left\|right\|yes` (også `sidewalk:left/right/both=yes\|separate` ignoreres for `separate`) | blå, tynn forskjøvet linje |

## Arkitektur

Én selvstendig fil, `sandviken-kart/index.html`, ingen byggesteg:

1. **Kart:** Leaflet (CDN, låst versjon), dempet bakgrunnskart (CARTO Positron
   / Dark Matter etter tema, OSM-attribusjon).
2. **Datahenting:** én Overpass QL-spørring (`[out:json][timeout:60]`, `out geom`)
   for alle kategorier innenfor `BBOX`. Prøver endepunkter i rekkefølge:
   `overpass-api.de` → `overpass.kumi.systems` → `overpass.private.coffee`.
3. **Klassifisering:** ren JS-funksjon `classify(tags) → 'steps' | 'path' |
   'sidewalk' | 'street-sidewalk' | null`, testbar isolert.
4. **Lengde:** haversine-sum over geometrien, i meter (ingen ekstra bibliotek).
5. **Visning:** ett Leaflet-lag per kategori; tegnforklaring med av/på,
   antall og samlet km. Gater med fortau tegnes med Leaflet-offset
   (eller som tynn linje oppå gaten om offset ikke er tilgjengelig).
6. **Popup ved klikk:** navn, kategori, lengde (m); for trapper antall trinn
   (`step_count`), rekkverk (`handrail*`), sykkelrenne (`ramp:bicycle`/
   `ramp:stroller`); for alle underlag (`surface`) og belysning (`lit`).
   Manglende verdier vises som «ukjent».

## Feilhåndtering og lasting

- Synlig lasteindikator («Henter data fra OpenStreetMap…»).
- Ved feil/tidsavbrudd: neste endepunkt; hvis alle feiler, melding med
  «Prøv igjen»-knapp. Bakgrunnskartet vises uansett.
- Siste vellykkede svar lagres i `localStorage` (try/catch) og vises
  umiddelbart som reserve mens nye data hentes — kun bekvemmelighet, kartet
  virker uten.

## Kjent risiko

Publisert som Claude-artifact kan sidens sikkerhetsregler blokkere kall til
Overpass eller kartfliser. Det sjekkes tidlig; hvis blokkert, leveres
`index.html` til å åpnes lokalt / via GitHub Pages, og brukeren får beskjed.

## Testing

- Node-test av `classify()` og lengdeberegning med kjente tagg-eksempler.
- Playwright: åpne siden, vent på data, sjekk at alle tre kategorier har
  > 0 objekter, ta skjermbilde (lys og mørk, desktop og mobil-bredde).

## Leveranse

`sandviken-kart/` (index.html, README.md, test), commit på
`claude/funny-bell-1xfnzz`, publisering som privat artifact.

## Utenfor omfang

Ruteplanlegging, høydeprofil, redigering av data, utskriftseksport.
