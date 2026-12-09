"""Modele: walidacja fizyczna w konstruktorach, niezmienność, wybór obowiązującego wniosku."""

from dataclasses import FrozenInstanceError, replace
from datetime import datetime

import pytest

from conftest import kandydat, oddzial, wniosek
from nabor.model.katalogi import PrzedmiotE8, Runda
from nabor.model.nabor import Nabor, ParametryNaboru


@pytest.mark.parametrize("wynik", [-1, 101, 50.5, True])
def test_wynik_e8_poza_zakresem_odrzucony(wynik):
    with pytest.raises(ValueError):
        kandydat(wyniki_e8={PrzedmiotE8.MATEMATYKA: wynik})


@pytest.mark.parametrize("wynik", [0, 100])
def test_wynik_e8_na_granicach_przyjety(wynik):
    kandydat(wyniki_e8={PrzedmiotE8.MATEMATYKA: wynik})


@pytest.mark.parametrize("pojemnosc", [0, -5])
def test_pojemnosc_niedodatnia_odrzucona(pojemnosc):
    with pytest.raises(ValueError):
        oddzial("s1-a", "s1", pojemnosc=pojemnosc)


def test_wersja_wniosku_od_1():
    with pytest.raises(ValueError):
        wniosek("k1", "s1-a", wersja=0)


@pytest.mark.parametrize("pola", [dict(max_szkol=0), dict(max_oddzialow_w_szkole=0)])
def test_parametry_naboru_dodatnie(pola):
    with pytest.raises(ValueError):
        ParametryNaboru(**pola)


def test_replace_tworzy_kopie_bez_zmiany_oryginalu():
    k = kandydat()
    k2 = replace(k, wolontariat=True)
    assert k.wolontariat is False and k2.wolontariat is True


def test_obiekty_niezmienne():
    with pytest.raises(FrozenInstanceError):
        kandydat().wolontariat = True  # type: ignore[misc]


def test_obowiazujacy_wniosek_to_najwyzsza_wersja_w_rundzie():
    v1 = wniosek("k1", "s1-a")
    v3 = wniosek("k1", "s2-a", wersja=3, zlozono=datetime(2026, 7, 5))
    v2 = wniosek("k1", "s3-a", wersja=2, zlozono=datetime(2026, 7, 4))
    uzup = wniosek("k1", "s4-a", runda=Runda.UZUPELNIAJACA, zlozono=datetime(2026, 7, 28))
    n = Nabor((), (), (), (v1, v3, v2, uzup))
    assert n.obowiazujace_wnioski()["k1"] is v3
    assert n.obowiazujace_wnioski(Runda.UZUPELNIAJACA)["k1"] is uzup


def test_brak_wniosku_w_rundzie_to_brak_wpisu():
    n = Nabor((), (), (), (wniosek("k1", "s1-a"),))
    assert n.obowiazujace_wnioski(Runda.UZUPELNIAJACA) == {}
