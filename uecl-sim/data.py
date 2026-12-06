"""UEFA Conference League 2026/27 league phase - state after matchday 4 (26 Nov 2026).
Source: en.wikipedia.org/wiki/2026-27_UEFA_Conference_League_league_phase (fetched 6 Dec 2026).
"""

PLAYED = """
Lugano 3-2 Red Star
Hajduk 2-1 Ajax
Gent 1-0 AGF
Egnatia 1-1 Midtjylland
KuPS 2-4 Trabzonspor
Mjallby 2-0 Escaldes
Panathinaikos 2-1 Borac
CSKA 1-2 Monaco
Riga 1-1 Kairat
Craiova 1-1 Getafe
Atalanta 3-1 Pafos
Brighton 4-0 Zalgiris
Copenhagen 3-0 Braga
Twente 1-0 Thun
Hearts 1-1 Nordsjaelland
Sint-Truiden 2-0 Iberia
Freiburg 3-2 Jablonec
Brann 2-1 Lincoln
Kairat 1-5 Panathinaikos
Iberia 1-1 Mjallby
Nordsjaelland 2-2 CSKA
Red Star 2-2 Copenhagen
Jablonec 0-0 Brighton
Zalgiris 1-4 Brann
Getafe 2-5 Lugano
Escaldes 1-3 Craiova
Pafos 1-1 Riga
Trabzonspor 2-0 Hearts
Ajax 2-0 Atalanta
AGF 1-1 Egnatia
Monaco 3-0 Freiburg
Midtjylland 0-1 Sint-Truiden
Thun 0-1 Hajduk
Borac 2-0 KuPS
Lincoln 1-4 Twente
Braga 2-0 Gent
AGF 0-0 Braga
Atalanta 1-1 Kairat
Midtjylland 1-6 Ajax
Thun 3-1 Hearts
Red Star 2-1 Escaldes
KuPS 0-0 Gent
Lincoln 1-0 Hajduk
Mjallby 2-0 Borac
Trabzonspor 0-1 Freiburg
Monaco 2-0 Nordsjaelland
Copenhagen 2-1 Iberia
Lugano 3-0 Zalgiris
Twente 3-1 Pafos
Getafe 0-1 Brighton
Sint-Truiden 1-1 Brann
Panathinaikos 2-1 CSKA
Riga 1-1 Jablonec
Craiova 2-0 Egnatia
Kairat 1-0 Mjallby
Ajax 4-0 Thun
Brighton 4-0 Craiova
Iberia 1-0 Getafe
Jablonec 2-0 Lugano
Zalgiris 2-0 Riga
Hearts 2-3 Monaco
Egnatia 2-1 Lincoln
Pafos 0-2 Midtjylland
Brann 1-4 AGF
Nordsjaelland 3-2 Panathinaikos
Borac 2-3 Atalanta
Hajduk 0-2 Sint-Truiden
Escaldes 2-0 Copenhagen
Gent 1-1 Red Star
CSKA 1-2 Trabzonspor
Braga 4-0 KuPS
Freiburg 2-1 Twente
"""

MD5 = """
AGF v Twente
Brighton v Monaco
Thun v Gent
Hearts v Borac
Hajduk v Nordsjaelland
Sint-Truiden v Ajax
Egnatia v Zalgiris
Mjallby v Pafos
Riga v Atalanta
Brann v Braga
Lincoln v Midtjylland
Copenhagen v Lugano
Iberia v Red Star
Getafe v Escaldes
KuPS v CSKA
Freiburg v Panathinaikos
Trabzonspor v Jablonec
Kairat v Craiova
"""

MD6 = """
Ajax v Getafe
Monaco v Lincoln
Atalanta v Mjallby
Lugano v Sint-Truiden
Midtjylland v Hajduk
Nordsjaelland v KuPS
Twente v Kairat
Borac v Riga
Red Star v Trabzonspor
Jablonec v Iberia
Zalgiris v Freiburg
Escaldes v AGF
Gent v Brann
Pafos v Hearts
Panathinaikos v Brighton
CSKA v Thun
Braga v Egnatia
Craiova v Copenhagen
"""

# Published table (for validation): team -> (P, W, D, L, GF, GA, Pts)
TABLE = {
    "Monaco": (4, 4, 0, 0, 10, 3, 12), "Brighton": (4, 3, 1, 0, 9, 0, 10),
    "Sint-Truiden": (4, 3, 1, 0, 6, 1, 10), "Ajax": (4, 3, 0, 1, 13, 3, 9),
    "Panathinaikos": (4, 3, 0, 1, 11, 6, 9), "Lugano": (4, 3, 0, 1, 11, 6, 9),
    "Twente": (4, 3, 0, 1, 9, 4, 9), "Trabzonspor": (4, 3, 0, 1, 8, 4, 9),
    "Freiburg": (4, 3, 0, 1, 6, 6, 9), "Braga": (4, 2, 1, 1, 6, 3, 7),
    "Mjallby": (4, 2, 1, 1, 5, 2, 7), "Copenhagen": (4, 2, 1, 1, 7, 5, 7),
    "Brann": (4, 2, 1, 1, 8, 7, 7), "Atalanta": (4, 2, 1, 1, 7, 6, 7),
    "Craiova": (4, 2, 1, 1, 6, 6, 7), "Hajduk": (4, 2, 0, 2, 3, 4, 6),
    "AGF": (4, 1, 2, 1, 5, 3, 5), "Jablonec": (4, 1, 2, 1, 5, 4, 5),
    "Red Star": (4, 1, 2, 1, 7, 7, 5), "Nordsjaelland": (4, 1, 2, 1, 6, 7, 5),
    "Egnatia": (4, 1, 2, 1, 4, 5, 5), "Gent": (4, 1, 2, 1, 2, 3, 5),
    "Kairat": (4, 1, 2, 1, 4, 7, 5), "Iberia": (4, 1, 1, 2, 3, 5, 4),
    "Midtjylland": (4, 1, 1, 2, 4, 8, 4), "Borac": (4, 1, 0, 3, 5, 7, 3),
    "Riga": (4, 0, 3, 1, 3, 5, 3), "Escaldes": (4, 1, 0, 3, 4, 7, 3),
    "Lincoln": (4, 1, 0, 3, 4, 8, 3), "Thun": (4, 1, 0, 3, 3, 7, 3),
    "Zalgiris": (4, 1, 0, 3, 3, 11, 3), "CSKA": (4, 0, 1, 3, 5, 8, 1),
    "Hearts": (4, 0, 1, 3, 4, 9, 1), "Getafe": (4, 0, 1, 3, 3, 8, 1),
    "Pafos": (4, 0, 1, 3, 3, 9, 1), "KuPS": (4, 0, 1, 3, 2, 10, 1),
}

# Prior strength: approximate Elo-style ratings (my own estimate, ClubElo-like scale).
# NOT an official source - used only for the "prior" model.
ELO = {
    "Brighton": 1830, "Atalanta": 1820, "Monaco": 1760, "Freiburg": 1740, "Ajax": 1720,
    "Braga": 1690, "Getafe": 1680, "Twente": 1640, "Copenhagen": 1640, "Midtjylland": 1640,
    "Trabzonspor": 1620, "Red Star": 1610, "Panathinaikos": 1600, "Gent": 1600,
    "Brann": 1580, "AGF": 1580, "Sint-Truiden": 1560, "Lugano": 1560, "Hearts": 1550,
    "Nordsjaelland": 1540, "Pafos": 1540, "Craiova": 1530, "Mjallby": 1520, "Hajduk": 1520,
    "Thun": 1500, "Jablonec": 1480, "CSKA": 1480, "Kairat": 1450, "Riga": 1430,
    "Borac": 1420, "KuPS": 1420, "Iberia": 1400, "Zalgiris": 1390, "Egnatia": 1330,
    "Lincoln": 1250, "Escaldes": 1200,
}


import re


def parse():
    played = []
    for line in PLAYED.strip().splitlines():
        m = re.match(r"^(.+?) (\d+)-(\d+) (.+)$", line.strip())
        h, hg, ag, a = m.groups()
        played.append((h, a, int(hg), int(ag)))
    fixtures = []
    for md, block in ((5, MD5), (6, MD6)):
        for line in block.strip().splitlines():
            h, a = line.split(" v ")
            fixtures.append((md, h.strip(), a.strip()))
    return played, fixtures
