"""Odczyt danych VULCAN Rzeszów (moduł statystyk naboru) — wspólny dla generatora i porównań.

Źródło: data/zrodla/vulcan-rzeszow-stat-2024-2026.json; filtr oddziałów: generator.md,
„Jak wybrano szkoły do kalibracji” (E1-D24). Przedmioty punktowane w formacie modelu (E1-D38, E1-Z10).
"""

import json
import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import numpy as np

from nabor.model.katalogi import Przedmiot, RodzajKryteriumExAequo as R, TypSzkoly
from nabor.model.szkola import KRYTERIA_USTAWOWE, KryteriumExAequo, PozycjaPunktowana

PLIK = Path(__file__).resolve().parents[3] / "data" / "zrodla" / "vulcan-rzeszow-stat-2024-2026.json"
TYPY = {"liceum": TypSzkoly.LICEUM, "technikum": TypSzkoly.TECHNIKUM, "branżowa": TypSzkoly.BRANZOWA_I_STOPNIA}

# Nazwy przedmiotów w VULCAN → model. „Język angielski” = pierwszy język obcy (E1-Z10).
PRZEDMIOTY = {
    "język polski": Przedmiot.JEZYK_POLSKI, "matematyka": Przedmiot.MATEMATYKA,
    "język angielski": Przedmiot.JEZYK_OBCY, "historia": Przedmiot.HISTORIA,
    "wiedza o społeczeństwie": Przedmiot.WOS, "biologia": Przedmiot.BIOLOGIA, "chemia": Przedmiot.CHEMIA,
    "fizyka": Przedmiot.FIZYKA, "geografia": Przedmiot.GEOGRAFIA, "informatyka": Przedmiot.INFORMATYKA,
    "technika": Przedmiot.TECHNIKA, "wychowanie fizyczne": Przedmiot.WYCHOWANIE_FIZYCZNE,
    "plastyka": Przedmiot.PLASTYKA, "muzyka": Przedmiot.MUZYKA,
}
JEZYK_NAJWYZSZA_OCENA = "język obcy nowożytny - najwyższa ocena"


def typ_z_nazwy(nazwa: str) -> TypSzkoly:
    n = nazwa.lower()
    return next(t for klucz, t in TYPY.items() if klucz in n)


def rekordy(rok: int = 2026) -> list[dict]:
    """Oddziały ogólnodostępne z miejscami w danym roku (filtr E1-D24, E1-O6)."""
    return [r for r in json.loads(PLIK.read_text(encoding="utf-8"))
            if r["_year"] == rok and r["specificType"] == "GENERAL_AVAILABILITY" and r["numberOfOfferedPlaces"]]


def pozycja_punktowana(nazwa: str) -> PozycjaPunktowana:
    """„biologia” → (BIOLOGIA,); „max(biologia, chemia)” → (BIOLOGIA, CHEMIA);
    „język obcy nowożytny - najwyższa ocena” → (JEZYK_OBCY, DRUGI_JEZYK_OBCY)."""
    if nazwa == JEZYK_NAJWYZSZA_OCENA:
        return (Przedmiot.JEZYK_OBCY, Przedmiot.DRUGI_JEZYK_OBCY)
    if nazwa.startswith("max(") and nazwa.endswith(")"):
        return tuple(PRZEDMIOTY[x.strip()] for x in nazwa[4:-1].split(","))
    return (PRZEDMIOTY[nazwa],)


@dataclass(frozen=True)
class OddzialVulcan:
    szkola: str
    oznaczenie: str  # np. „1A”, „1at” — pierwszy człon nazwy oddziału w VULCAN
    typ: TypSzkoly
    profil: str
    pojemnosc: int
    przedmioty_punktowane: tuple[PozycjaPunktowana, PozycjaPunktowana]
    rozszerzenia: tuple[Przedmiot, ...]
    srednia_punktow: float | None


def _profil(r: dict) -> str:
    if r["profession"]:
        return r["profession"].lower()
    m = re.search(r"\]\s*(.+?)\s*\(", r["name"])
    return m.group(1) if m else r["name"].split(" ", 1)[-1].lower()


@cache
def oddzialy(rok: int = 2026) -> tuple[OddzialVulcan, ...]:
    wynik = []
    for r in rekordy(rok):
        dodatkowe = [s for s in r["scoredSubjects"] if s not in ("język polski", "matematyka")]
        wynik.append(OddzialVulcan(
            szkola=r["_school"],
            oznaczenie=r["name"].split(" ", 1)[0],
            typ=typ_z_nazwy(r["_school"]),
            profil=_profil(r),
            pojemnosc=r["numberOfOfferedPlaces"],
            przedmioty_punktowane=tuple(pozycja_punktowana(s) for s in dodatkowe),
            rozszerzenia=tuple(PRZEDMIOTY[s] for s in (r["obligatoryExtendedSubjects"] or ()) if s in PRZEDMIOTY),
            srednia_punktow=r["averageScore"],
        ))
    return tuple(wynik)


def orientacja(od: OddzialVulcan, orientacja_przedmiotu: dict) -> np.ndarray:
    """Orientacja oddziału (ścisła, przyrodnicza, humanistyczna) = średnia wektorów rozszerzeń
    i przedmiotów punktowanych (bez języków obcych); znormalizowana. Brak sygnału → (1, 1, 1)/√3."""
    przedmioty = set(od.rozszerzenia) | {p for poz in od.przedmioty_punktowane for p in poz}
    przedmioty -= {Przedmiot.JEZYK_OBCY, Przedmiot.DRUGI_JEZYK_OBCY}
    wektor = np.sum([np.array(orientacja_przedmiotu[p], dtype=float) for p in przedmioty], axis=0) if przedmioty else np.zeros(3)
    norma = np.linalg.norm(wektor)
    return wektor / norma if norma else np.ones(3) / np.sqrt(3)


# --- Kryteria ex-aequo oddziałów w Rzeszowie 2026 (E1-D40, E1-Z11) ------------------------------
# Źródło: konfiguracja „Kryteria ex-aequo” na portalu naboru (rzeszowprojekt.edu.com.pl), zestawiona
# w agent-outputs/fact-check/2026-12-09-remisy-progi-rzeszow.md, poz. C2. Po etapach ustawowych
# (zdrowie, art. 131) szkoły dopisują kryteria spoza ustawy. Pozostałe szkoły: tylko ustawowe.
_SUMA = KryteriumExAequo(R.SUMA_PROCENT_E8)
_OSIAGNIECIA = KryteriumExAequo(R.PUNKTY_OSIAGNIECIA)


def kryteria_ex_aequo(od: OddzialVulcan, nr_w_szkole: int) -> tuple[KryteriumExAequo, ...]:
    """Lista kryteriów ex-aequo oddziału. nr_w_szkole: pozycja oddziału w kolejności danych VULCAN (0…).
    Przybliżenia (E1-Z11): VIII LO i Technikum nr 8 — kryterium w 4 pierwszych oddziałach („4 z 5”,
    nie wiadomo których); Technikum nr 7 — biologia, gdy oddział punktuje biologię, inaczej matematyka;
    Technikum nr 9 — suma % E8 dla wszystkich („lub % E8 z matematyki” — kryterium spoza modelu)."""
    s = od.szkola
    dodatkowe: tuple[KryteriumExAequo, ...] = ()
    if s == "I Liceum Ogólnokształcące" and od.oznaczenie == "1A":
        dodatkowe = (_OSIAGNIECIA,)
    elif s == "II Liceum Ogólnokształcące":
        dodatkowe = (_SUMA, _OSIAGNIECIA)
    elif s.startswith(("VI Liceum", "IX Liceum", "Technikum Nr 1 ", "Technikum Nr 9 ")):
        dodatkowe = (_SUMA,)
    elif s.startswith("VIII Liceum") and nr_w_szkole < 4:
        dodatkowe = (_SUMA,)
    elif s.startswith("Technikum Nr 8 ") and nr_w_szkole < 4:
        dodatkowe = (KryteriumExAequo(R.OCENA_Z_PRZEDMIOTU, Przedmiot.WYCHOWANIE_FIZYCZNE),)
    elif s.startswith("Technikum Nr 7 "):
        biologia = any(Przedmiot.BIOLOGIA in poz for poz in od.przedmioty_punktowane)
        dodatkowe = (KryteriumExAequo(R.OCENA_Z_PRZEDMIOTU, Przedmiot.BIOLOGIA if biologia else Przedmiot.MATEMATYKA),
                     KryteriumExAequo(R.OCENA_Z_PRZEDMIOTU, Przedmiot.JEZYK_OBCY))
    return KRYTERIA_USTAWOWE + dodatkowe
