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

from nabor.model.katalogi import Przedmiot, TypSzkoly
from nabor.model.szkola import PozycjaPunktowana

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
