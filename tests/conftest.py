"""Budowniczowie małych, ręcznie sprawdzalnych danych testowych."""

from datetime import datetime

import pytest

from nabor.model.kandydat import Kandydat
from nabor.model.katalogi import Ocena, Przedmiot, PrzedmiotE8, TypSzkoly, Zachowanie
from nabor.model.nabor import Nabor, ParametryNaboru
from nabor.model.szkola import Oddzial, Szkola
from nabor.model.wniosek import Wniosek

DATA = datetime(2026, 5, 20, 10, 0)


def kandydat(id: str = "k1", **zmiany) -> Kandydat:
    """Poprawny kandydat: pełne świadectwo (same oceny dobre), wyniki E8, bez zwolnień."""
    pola = dict(
        id=id,
        imie="Anna",
        nazwisko="Nowak",
        wyniki_e8={PrzedmiotE8.JEZYK_POLSKI: 80, PrzedmiotE8.MATEMATYKA: 70, PrzedmiotE8.JEZYK_OBCY: 90},
        oceny={p: Ocena.DOBRY for p in Przedmiot},
        zachowanie=Zachowanie.BARDZO_DOBRE,
    )
    pola.update(zmiany)
    return Kandydat(**pola)


def oddzial(id: str, szkola_id: str, **zmiany) -> Oddzial:
    pola = dict(
        id=id,
        szkola_id=szkola_id,
        profil="mat-fiz",
        pojemnosc=30,
        przedmioty_punktowane=(Przedmiot.FIZYKA, Przedmiot.JEZYK_OBCY),
    )
    pola.update(zmiany)
    return Oddzial(**pola)


def wniosek(kandydat_id: str, *oddzialy: str, **zmiany) -> Wniosek:
    pola = dict(kandydat_id=kandydat_id, oddzialy=oddzialy, zlozono=DATA)
    pola.update(zmiany)
    return Wniosek(**pola)


@pytest.fixture
def nabor() -> Nabor:
    """4 szkoły po 2 oddziały (s1-a, s1-b, …), 2 kandydatów z poprawnymi wnioskami."""
    szkoly = tuple(Szkola(f"s{i}", f"Szkoła {i}", TypSzkoly.LICEUM) for i in range(1, 5))
    oddzialy = tuple(oddzial(f"s{i}-{x}", f"s{i}") for i in range(1, 5) for x in "ab")
    return Nabor(
        szkoly=szkoly,
        oddzialy=oddzialy,
        kandydaci=(kandydat("k1"), kandydat("k2")),
        wnioski=(wniosek("k1", "s1-a", "s1-b", "s2-a"), wniosek("k2", "s3-a")),
        parametry=ParametryNaboru(),
    )
