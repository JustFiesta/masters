"""Testy generatora v0: poprawność, determinizm, zapis JSON, podstawowe proporcje."""

from collections import Counter

import pytest

from nabor.generator import kalibracja as K
from nabor.generator.generuj import ParametryScenariusza, generuj
from nabor.io_json import nabor_do_slownika, nabor_ze_slownika, wczytaj, zapisz
from nabor.model.katalogi import TypSzkoly
from nabor.model.walidacja import waliduj

MALY = ParametryScenariusza(seed=7, szkoly="losowe", liczba_szkol={TypSzkoly.LICEUM: 3, TypSzkoly.TECHNIKUM: 3, TypSzkoly.BRANZOWA_I_STOPNIA: 1})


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
    assert generuj(ParametryScenariusza(seed=8, szkoly="losowe", liczba_szkol=MALY.liczba_szkol)) != nabor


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


def test_odczyt_formatu_v0_z_pojedynczymi_przedmiotami(nabor):
    """Format v0 zapisywał przedmioty punktowane jako 2 nazwy — odczyt daje pozycje jednoelementowe."""
    from dataclasses import replace

    pojedyncze = replace(nabor, oddzialy=tuple(
        replace(o, przedmioty_punktowane=tuple(poz[:1] for poz in o.przedmioty_punktowane)) for o in nabor.oddzialy))
    d = nabor_do_slownika(pojedyncze)
    d["format"] = "nabor/v0"
    for o in d["oddzialy"]:
        o["przedmioty_punktowane"] = [pozycja[0] for pozycja in o["przedmioty_punktowane"]]
    assert nabor_ze_slownika(d) == pojedyncze


def test_odczyt_odrzuca_nieznany_format(nabor):
    d = nabor_do_slownika(nabor) | {"format": "inny/v9"}
    with pytest.raises(ValueError):
        nabor_ze_slownika(d)


def test_popyt_wg_typu_szkoly_zgodny_z_vulcan():
    """Chętni na miejsce wg typu szkoły (LO > technika > branżowe) w granicach ±35% od VULCAN 2026 (E1-D30)."""
    from nabor.generator import kalibracja as K

    n = generuj(ParametryScenariusza(seed=1))
    typ = {o.id: next(s.typ for s in n.szkoly if s.id == o.szkola_id) for o in n.oddzialy}
    miejsca, wpisy = Counter(), Counter()
    for o in n.oddzialy:
        miejsca[typ[o.id]] += o.pojemnosc
    for w in n.wnioski:
        for o in w.oddzialy:
            wpisy[typ[o]] += 1
    for t in miejsca:
        cel = K.CHETNI_NA_MIEJSCE_WG_TYPU_2026[t.value]
        assert 0.65 * cel < wpisy[t] / miejsca[t] < 1.35 * cel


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


def test_seed_losowania_domyslnie_rowny_seedowi_i_niezalezny_od_naboru():
    domyslny = generuj(MALY)
    inny = generuj(ParametryScenariusza(seed=MALY.seed, seed_losowania=99, szkoly="losowe", liczba_szkol=MALY.liczba_szkol))
    assert domyslny.parametry.seed_losowania == MALY.seed
    assert inny.parametry.seed_losowania == 99
    assert (inny.szkoly, inny.oddzialy, inny.kandydaci, inny.wnioski) == (
        domyslny.szkoly, domyslny.oddzialy, domyslny.kandydaci, domyslny.wnioski)


def test_udzial_wyroznien_bliski_celowi_kalibracji():
    from nabor.generator import kalibracja as K
    from nabor.generator.porownanie import _ma_wyroznienie

    n = generuj()
    udzial = sum(map(_ma_wyroznienie, n.kandydaci)) / len(n.kandydaci)
    assert abs(udzial - K.UDZIAL_WYROZNIEN_DOCELOWY) < 0.03


def _ma_tytul_pierwszenstwa(k) -> bool:
    from nabor.model.katalogi import RodzajZawodow, Tytul, Zakres

    return any(
        o.zakres is Zakres.PRZEDMIOTOWY
        and (o.rodzaj is RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA
             or (o.rodzaj is RodzajZawodow.KONKURS_KURATORA and o.tytul is Tytul.LAUREAT))
        for o in k.osiagniecia
    )


def test_udzial_tytulow_pierwszenstwa_rowny_parametrowi():
    n = generuj(ParametryScenariusza(seed=3, udzial_tytulow_pierwszenstwa=0.05, szkoly="losowe", liczba_szkol=MALY.liczba_szkol))
    assert sum(map(_ma_tytul_pierwszenstwa, n.kandydaci)) == round(0.05 * len(n.kandydaci))


def test_zwolnienie_44zx_dokladnie_dla_tytulow_z_przedmiotow_e8():
    """E1-D34: tytuł z polskiego/matematyki/języka obcego → zwolnienie z tego przedmiotu i brak wyniku; inne dziedziny → brak zwolnienia."""
    from nabor.generator.generuj import E8_DLA_PRZEDMIOTU
    from nabor.model.katalogi import PodstawaZwolnienia

    n = generuj(ParametryScenariusza(seed=4, udzial_tytulow_pierwszenstwa=0.2, szkoly="losowe", liczba_szkol=MALY.liczba_szkol))
    assert waliduj(n) == []
    for k in n.kandydaci:
        oczekiwane = {E8_DLA_PRZEDMIOTU[o.dziedzina] for o in k.osiagniecia
                      if o.zakres.value == "przedmiotowy" and o.dziedzina in E8_DLA_PRZEDMIOTU}
        zwolnione = {z.przedmiot for z in k.zwolnienia if z.podstawa is PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY}
        assert zwolnione == oczekiwane
        assert not (zwolnione & set(k.wyniki_e8))


def test_tytuly_maja_kandydaci_o_wysokich_wynikach():
    """Spójność (E1-D13): posiadacze tytułów mają wyraźnie wyższe wyniki E8 niż ogół."""
    import numpy as np

    n = generuj(ParametryScenariusza(seed=5))
    srednia = lambda ks: np.mean([v for k in ks for v in k.wyniki_e8.values()])
    z_tytulem = [k for k in n.kandydaci if _ma_tytul_pierwszenstwa(k)]
    assert len(z_tytulem) > 0
    assert srednia(z_tytulem) > srednia(n.kandydaci) + 10


def test_inne_zwolnienia_domyslnie_brak_a_wlaczone_przechodza_walidacje():
    from nabor.model.katalogi import PodstawaZwolnienia

    inne = {PodstawaZwolnienia.CALY_EGZAMIN, PodstawaZwolnienia.PRZEDMIOT}
    assert not any(z.podstawa in inne for k in generuj().kandydaci for z in k.zwolnienia)
    n = generuj(ParametryScenariusza(seed=6, udzial_zwolnien_innych=0.05, szkoly="losowe", liczba_szkol=MALY.liczba_szkol))
    assert waliduj(n) == []
    assert any(z.podstawa is PodstawaZwolnienia.CALY_EGZAMIN for k in n.kandydaci for z in k.zwolnienia)
    assert any(not k.wyniki_e8 for k in n.kandydaci)


def test_ocena_celujaca_44j_tylko_dla_tytulow_z_ustawy():
    """E1-D35: laureat konkursu przedmiotowego kuratora i laureat/finalista olimpiady mają 6 z przedmiotu tytułu."""
    from nabor.model.walidacja import daje_celujacy_44j
    from nabor.model.kandydat import Osiagniecie
    from nabor.model.katalogi import Przedmiot, RodzajZawodow, Szczebel, Tytul, Zakres

    n = generuj(ParametryScenariusza(seed=4, udzial_tytulow_pierwszenstwa=0.2, szkoly="losowe", liczba_szkol=MALY.liczba_szkol))
    objete = [(k, o) for k in n.kandydaci for o in k.osiagniecia if daje_celujacy_44j(o)]
    assert objete
    assert all(int(k.oceny[o.dziedzina]) == 6 for k, o in objete)

    def osiag(rodzaj, zakres, szczebel, tytul):
        return Osiagniecie("x", rodzaj, zakres, szczebel, tytul, dziedzina=Przedmiot.MATEMATYKA)

    K, O = RodzajZawodow.KONKURS_KURATORA, RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA
    assert daje_celujacy_44j(osiag(K, Zakres.PRZEDMIOTOWY, Szczebel.WOJEWODZKI, Tytul.LAUREAT))
    assert daje_celujacy_44j(osiag(K, Zakres.PRZEDMIOTOWY, Szczebel.PONADWOJEWODZKI, Tytul.LAUREAT))
    assert daje_celujacy_44j(osiag(O, Zakres.PRZEDMIOTOWY, Szczebel.KRAJOWY, Tytul.FINALISTA))
    assert not daje_celujacy_44j(osiag(K, Zakres.PRZEDMIOTOWY, Szczebel.WOJEWODZKI, Tytul.FINALISTA))
    assert not daje_celujacy_44j(osiag(K, Zakres.TEMATYCZNY, Szczebel.WOJEWODZKI, Tytul.LAUREAT))
    assert not daje_celujacy_44j(osiag(RodzajZawodow.INNE_ZAWODY, Zakres.PRZEDMIOTOWY, Szczebel.KRAJOWY, Tytul.LAUREAT))


def test_waga_zdolnosci_w_ocenach_steruje_zroznicowaniem_rankingow():
    """E1-D39: mniejsza waga zdolności w ocenach → rankingi oddziałów mniej podobne; udział wyróżnień nadal skalibrowany."""
    from nabor.generator import kalibracja as K
    from nabor.generator.porownanie import _ma_wyroznienie, zroznicowanie_rankingow

    silna = zroznicowanie_rankingow(generuj(ParametryScenariusza(seed=2)))
    n_slaba = generuj(ParametryScenariusza(seed=2, waga_zdolnosci_w_ocenach=0.0))
    slaba = zroznicowanie_rankingow(n_slaba)
    assert slaba["spearman_mediana"] < silna["spearman_mediana"]
    assert 0.5 < slaba["spearman_min"] <= 1.0
    udzial = sum(map(_ma_wyroznienie, n_slaba.kandydaci)) / len(n_slaba.kandydaci)
    assert abs(udzial - K.UDZIAL_WYROZNIEN_DOCELOWY) < 0.03


def test_tryb_rzeszow2026_to_wierna_kopia_vulcan():
    """E1-D40: domyślnie 25 szkół, 111 oddziałów, 3972 miejsca z VULCAN 2026, prawdziwe nazwy; szkoły niezależne od seeda."""
    a, b = generuj(ParametryScenariusza(seed=1)), generuj(ParametryScenariusza(seed=2))
    assert (len(a.szkoly), len(a.oddzialy), sum(o.pojemnosc for o in a.oddzialy)) == (25, 111, 3972)
    assert a.szkoly == b.szkoly and a.oddzialy == b.oddzialy
    assert "I Liceum Ogólnokształcące" in {s.nazwa for s in a.szkoly}
    assert waliduj(a) == []


def test_tryb_rzeszow2026_kryteria_ex_aequo_z_portalu():
    """E1-D40, E1-Z11: II LO — suma % E8, potem osiągnięcia; III LO — tylko ustawowe; I LO — osiągnięcia tylko w 1A."""
    from nabor.model.katalogi import RodzajKryteriumExAequo as R
    from nabor.model.szkola import KRYTERIA_USTAWOWE

    n = generuj()
    szkola = {s.id: s.nazwa for s in n.szkoly}
    def dodatkowe(nazwa):
        return {o.id: tuple(k.rodzaj for k in o.kryteria_ex_aequo[len(KRYTERIA_USTAWOWE):]) for o in n.oddzialy if szkola[o.szkola_id] == nazwa}
    assert set(dodatkowe("II Liceum Ogólnokształcące").values()) == {(R.SUMA_PROCENT_E8, R.PUNKTY_OSIAGNIECIA)}
    assert set(dodatkowe("III Liceum Ogólnokształcące").values()) == {()}
    pierwsze = dodatkowe("I Liceum Ogólnokształcące")
    assert [oid for oid, k in pierwsze.items() if k] == [next(oid for oid in pierwsze if oid.endswith("-1A"))]


def test_liczba_szkol_wymaga_trybu_losowego():
    with pytest.raises(ValueError):
        ParametryScenariusza(liczba_szkol={TypSzkoly.LICEUM: 2})
    with pytest.raises(ValueError):
        ParametryScenariusza(szkoly="warszawa")


def test_premie_popularnosci_plik_zgodny_z_domyslnymi_parametrami():
    """E1-D41: plik premii policzono dla bieżących parametrów domyślnych (inaczej trzeba przeliczyć skryptem)."""
    import warnings

    from nabor.generator.generuj import wczytaj_premie

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        premie = wczytaj_premie(ParametryScenariusza())
    assert set(premie) == {o.id for o in generuj().oddzialy}


def test_premie_popularnosci_zmieniaja_tylko_wnioski():
    """Premia zmienia popularność oddziałów, nie kandydatów ani szkół; w trybie losowym nie działa."""
    z, bez = generuj(ParametryScenariusza(seed=1)), generuj(ParametryScenariusza(seed=1, premia_popularnosci=False))
    assert (z.szkoly, z.oddzialy, z.kandydaci) == (bez.szkoly, bez.oddzialy, bez.kandydaci)
    assert z.wnioski != bez.wnioski


def test_premie_popularnosci_odtwarzaja_vulcan_oddzial_po_oddziale():
    from nabor.generator.porownanie import _chetni_per_oddzial_vs_vulcan

    n = generuj(ParametryScenariusza(seed=9))
    wpisy = Counter(o for w in n.wnioski for o in w.oddzialy)
    assert _chetni_per_oddzial_vs_vulcan(n, wpisy)["spearman"] > 0.9


def _udzial_szostek(n):
    """Udział szóstek w przedmiotach głównych (bez „łatwych”, które mają własny kształt — E1-Z14)."""
    from nabor.model.katalogi import Ocena

    oceny = [o for k in n.kandydaci for p, o in k.oceny.items() if isinstance(o, Ocena) and p.value not in K.PRZEDMIOTY_LATWE]
    return sum(o == Ocena.CELUJACY for o in oceny) / len(oceny)


def test_oszczednosc_szostek_steruje_szostkami_przy_stalych_wyroznieniach():
    """E1-D43: 0 = szeroki kształt (dużo szóstek), 1 = oszczędny; udział wyróżnień stały (cel kalibracji)."""
    from nabor.generator.porownanie import _ma_wyroznienie

    szeroki = generuj(ParametryScenariusza(seed=4, oszczednosc_szostek=0.0))
    oszczedny = generuj(ParametryScenariusza(seed=4, oszczednosc_szostek=1.0))
    assert _udzial_szostek(szeroki) > _udzial_szostek(oszczedny) + 0.1 and _udzial_szostek(oszczedny) < 0.12
    for n in (szeroki, oszczedny):
        assert abs(sum(map(_ma_wyroznienie, n.kandydaci)) / len(n.kandydaci) - K.UDZIAL_WYROZNIEN_DOCELOWY) < 0.04


def test_oszczednosc_szostek_poza_zakresem():
    with pytest.raises(ValueError):
        ParametryScenariusza(oszczednosc_szostek=1.5)


def test_przedmioty_artystyczne_i_wf_maja_wiecej_szostek_niz_scisle():
    """E1-Z12: przesunięcie cechy ocen wg przedmiotu."""
    from nabor.model.katalogi import Ocena, Przedmiot

    n = generuj(ParametryScenariusza(seed=4, oszczednosc_szostek=0.5))
    szostki = lambda p: sum(k.oceny[p] == Ocena.CELUJACY for k in n.kandydaci)
    assert szostki(Przedmiot.WYCHOWANIE_FIZYCZNE) > szostki(Przedmiot.HISTORIA) > szostki(Przedmiot.MATEMATYKA)


def test_raport_ocen_liczy_statystyki_i_buduje_strone():
    from nabor.generator.raport_ocen import statystyki, strona

    n = generuj(MALY)
    s = statystyki(n)
    assert abs(sum(s["ogolem"].values()) - 1) < 1e-9
    assert sum(s["szostki"].values()) == s["n"] == len(n.kandydaci)
    assert all(2 <= d["min"] <= d["srednia"] <= d["max"] <= 6 for d in s["per_przedmiot"].values())
    html = strona(s, "test", "opis")
    assert html.startswith("<!DOCTYPE html>") and "Rozkład ocen w przedmiotach" in html


def test_raport_ocen_porownuje_e8_ze_srednia_ocen():
    from nabor.generator.raport_ocen import statystyki, strona, tekst

    s = statystyki(generuj(MALY))
    assert len(s["e8"]) == 3
    for pe, d in s["e8"].items():
        assert 0 <= d["min"] <= d["q1"] <= d["mediana"] <= d["q3"] <= d["max"] <= 100
        assert "srednia" in d["kraj"] and d["rzeszow_srednia"] > 0
        # wyższa średnia ocen → wyższy średni wynik E8 (skrajne koszyki z danymi)
        wart = [v for v, n in s["e8_wg_sredniej"][pe] if v is not None and n >= 5]
        assert wart[-1] > wart[0]
        assert s["e8_korelacje"][pe]["srednia_ocen"] > 0.3
    assert "Egzamin ósmoklasisty a oceny" in strona(s, "t", "o") and "wg średniej ocen ucznia" in tekst(s)


def test_zgodnosc_ocen_z_e8_przesuwa_wyroznienia_do_technikow():
    """E1-D44: słabszy związek ocen z E8 → więcej wyróżnień wśród przyjętych do techników (przybliżony
    przydział); udział wyróżnień ogółem bez zmian; r = 1 odtwarza v0.8 (ten sam strumień losowy)."""
    from nabor.generator.przydzial_przyblizony import ma_wyroznienie, wg_typu
    from nabor.model.katalogi import TypSzkoly

    pelna, slaba = (generuj(ParametryScenariusza(seed=3, zgodnosc_ocen_z_e8=r)) for r in (1.0, 0.6))
    t = TypSzkoly.TECHNIKUM.value
    assert wg_typu(slaba)[t]["wyroznienia"] > wg_typu(pelna)[t]["wyroznienia"] + 0.05
    for n in (pelna, slaba):
        assert abs(sum(map(ma_wyroznienie, n.kandydaci)) / len(n.kandydaci) - K.UDZIAL_WYROZNIEN_DOCELOWY) < 0.04
    with pytest.raises(ValueError):
        ParametryScenariusza(zgodnosc_ocen_z_e8=-0.1)


def test_przydzial_przyblizony_respektuje_pojemnosci_i_wnioski():
    from nabor.generator.przydzial_przyblizony import przydziel

    n = generuj(MALY)
    przyjeci = przydziel(n)
    poj = {o.id: o.pojemnosc for o in n.oddzialy}
    wnioski = {w.kandydat_id: set(w.oddzialy) for w in n.wnioski}
    kto = [c for lista in przyjeci.values() for _, c in lista]
    assert len(kto) == len(set(kto))
    assert all(len(lista) <= poj[o] for o, lista in przyjeci.items())
    assert all(o in wnioski[c] for o, lista in przyjeci.items() for _, c in lista)



def test_szostki_z_latwych_przedmiotow_glownie_u_zdolniejszych():
    """E1-Z14, E1-D47: szóstki z WF/plastyki/muzyki/techniki trafiają głównie do uczniów z wyróżnieniem;
    przedmioty główne mają cięższy dolny ogon (więcej ocen 2–4 niż w łatwych)."""
    from nabor.generator.przydzial_przyblizony import ma_wyroznienie
    from nabor.model.katalogi import Ocena

    n = generuj(ParametryScenariusza(seed=6))
    latwa6 = lambda k: any(k.oceny[p] == Ocena.CELUJACY for p in k.oceny if p.value in K.PRZEDMIOTY_LATWE)
    z = [k for k in n.kandydaci if ma_wyroznienie(k)]
    bez = [k for k in n.kandydaci if not ma_wyroznienie(k)]
    assert sum(map(latwa6, z)) / len(z) > 3 * sum(map(latwa6, bez)) / len(bez)
    niskie = lambda latwe: sum(int(o) <= 4 for k in n.kandydaci for p, o in k.oceny.items()
                              if isinstance(o, Ocena) and (p.value in K.PRZEDMIOTY_LATWE) == latwe)
    assert niskie(False) / (len(n.kandydaci) * 13) > niskie(True) / (len(n.kandydaci) * 4)
