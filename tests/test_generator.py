"""Testy generatora v0: poprawność, determinizm, zapis JSON, podstawowe proporcje."""

from collections import Counter

import pytest

from nabor.generator.generuj import ParametryScenariusza, generuj
from nabor.io_json import nabor_do_slownika, nabor_ze_slownika, wczytaj, zapisz
from nabor.model.katalogi import TypSzkoly
from nabor.model.walidacja import waliduj

MALY = ParametryScenariusza(seed=7, liczba_szkol={TypSzkoly.LICEUM: 3, TypSzkoly.TECHNIKUM: 3, TypSzkoly.BRANZOWA_I_STOPNIA: 1})


@pytest.fixture(scope="module")
def nabor():
    return generuj(MALY)


def test_wygenerowany_nabor_przechodzi_walidacje(nabor):
    assert waliduj(nabor) == []


def test_domyslny_scenariusz_przechodzi_walidacje():
    assert waliduj(generuj()) == []


def test_ten_sam_seed_daje_ten_sam_nabor(nabor):
    assert generuj(MALY) == nabor


def test_inny_seed_daje_inny_nabor(nabor):
    assert generuj(ParametryScenariusza(seed=8, liczba_szkol=MALY.liczba_szkol)) != nabor


def test_liczba_kandydatow_wynika_z_miejsc(nabor):
    miejsca = sum(o.pojemnosc for o in nabor.oddzialy)
    assert len(nabor.kandydaci) == round(MALY.kandydaci_na_miejsce * miejsca)
    assert len(nabor.wnioski) == len(nabor.kandydaci)


def test_wniosek_ma_najwyzej_max_szkol(nabor):
    szkola = {o.id: o.szkola_id for o in nabor.oddzialy}
    assert all(len({szkola[o] for o in w.oddzialy}) <= MALY.max_szkol for w in nabor.wnioski)


def test_zapis_i_odczyt_json_nie_zmienia_naboru(nabor, tmp_path):
    plik = tmp_path / "nabor.json"
    zapisz(nabor, plik, meta={"test": True})
    assert wczytaj(plik) == nabor
    assert nabor_ze_slownika(nabor_do_slownika(nabor)) == nabor


def test_odczyt_odrzuca_nieznany_format(nabor):
    d = nabor_do_slownika(nabor) | {"format": "inny/v9"}
    with pytest.raises(ValueError):
        nabor_ze_slownika(d)


def test_popyt_nie_skupia_sie_na_jednym_typie_szkoly():
    """Udział pierwszych wyborów każdego typu szkoły nie odbiega skrajnie od udziału miejsc."""
    n = generuj(ParametryScenariusza(seed=1))
    typ = {o.id: next(s.typ for s in n.szkoly if s.id == o.szkola_id) for o in n.oddzialy}
    miejsca = Counter()
    for o in n.oddzialy:
        miejsca[typ[o.id]] += o.pojemnosc
    pierwsze = Counter(typ[w.oddzialy[0]] for w in n.wnioski)
    for t in miejsca:
        udzial_popytu = pierwsze[t] / len(n.wnioski)
        udzial_miejsc = miejsca[t] / sum(miejsca.values())
        assert 0.4 * udzial_miejsc < udzial_popytu < 2.0 * udzial_miejsc


def test_transformacja_kwantylowa_odtwarza_parametry_krajowe_cke():
    """Bez przesunięcia (δ = 0) skala centylowa CKE 2026 ma dać krajowe średnie i mediany
    (polski 65/67, matematyka 55/57, angielski 73/85) z dokładnością do skoku skali."""
    import numpy as np
    from statistics import NormalDist

    from nabor.generator.generuj import _kwantyl, _skala_e8

    siatka = np.array([NormalDist().inv_cdf((i + 0.5) / 4000) for i in range(4000)])
    for przedmiot, (srednia, mediana) in {"jezyk_polski": (65, 67), "matematyka": (55, 57), "jezyk_obcy": (73, 85)}.items():
        wyniki, centyle, _ = _skala_e8(przedmiot)
        v = _kwantyl(siatka, wyniki, centyle)
        assert abs(v.mean() - srednia) < 2.5, przedmiot
        assert abs(np.median(v) - mediana) <= 4, przedmiot
