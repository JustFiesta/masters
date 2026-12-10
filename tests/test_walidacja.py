"""Walidacja prawna i powiązań: poprawne dane → 0 błędów; jedna celowa usterka → dokładnie jej kod."""

from dataclasses import replace

import pytest

from conftest import kandydat, oddzial, wniosek
from nabor.model.kandydat import Osiagniecie, Zwolnienie
from nabor.model.katalogi import (
    Ocena,
    Adnotacja,
    PodstawaZwolnienia,
    Przedmiot,
    PrzedmiotE8,
    RodzajKryteriumExAequo,
    RodzajZawodow,
    Szczebel,
    Tytul,
    Zakres,
)
from nabor.model.nabor import ParametryNaboru
from nabor.model.szkola import KRYTERIA_USTAWOWE, KryteriumExAequo
from nabor.model.walidacja import waliduj, waliduj_kandydata, waliduj_oddzial


def kody(bledy):
    return sorted(b.kod for b in bledy)


OLIMPIADA_MAT = Osiagniecie(
    "om-2026", RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA, Zakres.PRZEDMIOTOWY,
    Szczebel.KRAJOWY, Tytul.LAUREAT, Przedmiot.MATEMATYKA,
)


# --- nabór poprawny ----------------------------------------------------------


def test_poprawny_nabor_bez_bledow(nabor):
    assert waliduj(nabor) == []


# --- kandydat ----------------------------------------------------------------


def test_niepelne_swiadectwo():
    oceny = {p: o for p, o in kandydat().oceny.items() if p is not Przedmiot.CHEMIA}
    assert kody(waliduj_kandydata(kandydat(oceny=oceny))) == ["K_OCENY_NIEPELNE"]


def test_wpis_zwolniony_na_swiadectwie_jest_poprawny():
    oceny = kandydat().oceny | {Przedmiot.DRUGI_JEZYK_OBCY: Adnotacja.ZWOLNIONY}
    assert waliduj_kandydata(kandydat(oceny=oceny)) == []


def test_brak_wyniku_e8_bez_zwolnienia():
    k = kandydat(wyniki_e8={PrzedmiotE8.JEZYK_POLSKI: 80, PrzedmiotE8.JEZYK_OBCY: 90})
    assert kody(waliduj_kandydata(k)) == ["K_E8_BRAK_BEZ_ZWOLNIENIA"]


def test_wynik_i_zwolnienie_jednoczesnie():
    k = kandydat(zwolnienia=(Zwolnienie(PodstawaZwolnienia.PRZEDMIOT, PrzedmiotE8.MATEMATYKA),))
    assert kody(waliduj_kandydata(k)) == ["K_E8_WYNIK_I_ZWOLNIENIE"]


def test_zwolnienie_z_calego_egzaminu_poprawne():
    k = kandydat(wyniki_e8={}, zwolnienia=(Zwolnienie(PodstawaZwolnienia.CALY_EGZAMIN),))
    assert waliduj_kandydata(k) == []


@pytest.mark.parametrize(
    "zwolnienie",
    [
        Zwolnienie(PodstawaZwolnienia.CALY_EGZAMIN, PrzedmiotE8.MATEMATYKA),
        Zwolnienie(PodstawaZwolnienia.PRZEDMIOT, None),
    ],
)
def test_zwolnienie_ze_zlym_przedmiotem(zwolnienie):
    k = kandydat(wyniki_e8={}, zwolnienia=(zwolnienie,))
    assert "K_ZWOLNIENIE_PRZEDMIOT" in kody(waliduj_kandydata(k))


def oceny_z(przedmiot, ocena):
    return {p: (ocena if p is przedmiot else Ocena.DOBRY) for p in Przedmiot}


def test_laureat_olimpiady_ze_zwolnieniem_poprawny():
    k = kandydat(
        wyniki_e8={PrzedmiotE8.JEZYK_POLSKI: 80, PrzedmiotE8.JEZYK_OBCY: 90},
        zwolnienia=(Zwolnienie(PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY, PrzedmiotE8.MATEMATYKA),),
        osiagniecia=(OLIMPIADA_MAT,),
        oceny=oceny_z(Przedmiot.MATEMATYKA, Ocena.CELUJACY),
    )
    assert waliduj_kandydata(k) == []


def test_44j_laureat_olimpiady_bez_oceny_celujacej():
    k = kandydat(
        wyniki_e8={PrzedmiotE8.JEZYK_POLSKI: 80, PrzedmiotE8.JEZYK_OBCY: 90},
        zwolnienia=(Zwolnienie(PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY, PrzedmiotE8.MATEMATYKA),),
        osiagniecia=(OLIMPIADA_MAT,),
        oceny=oceny_z(Przedmiot.MATEMATYKA, Ocena.BARDZO_DOBRY),
    )
    assert kody(waliduj_kandydata(k)) == ["K_44J_BRAK_CELUJACEJ"]


@pytest.mark.parametrize("osiagniecie, blad", [
    (Osiagniecie("kp", RodzajZawodow.KONKURS_KURATORA, Zakres.PRZEDMIOTOWY, Szczebel.WOJEWODZKI, Tytul.LAUREAT, Przedmiot.BIOLOGIA), True),
    (Osiagniecie("kp", RodzajZawodow.KONKURS_KURATORA, Zakres.PRZEDMIOTOWY, Szczebel.WOJEWODZKI, Tytul.FINALISTA, Przedmiot.BIOLOGIA), False),
    (Osiagniecie("kt", RodzajZawodow.KONKURS_KURATORA, Zakres.TEMATYCZNY, Szczebel.WOJEWODZKI, Tytul.LAUREAT, Przedmiot.BIOLOGIA), False),
])
def test_44j_tylko_tytuly_z_ustawy(osiagniecie, blad):
    """Laureat konkursu przedmiotowego bez 6 → błąd; finalista konkursu i konkurs tematyczny → brak wymogu."""
    k = kandydat(osiagniecia=(osiagniecie,))  # same oceny dobre
    assert ("K_44J_BRAK_CELUJACEJ" in kody(waliduj_kandydata(k))) is blad


def test_zwolnienie_44zx_bez_tytulu():
    k = kandydat(
        wyniki_e8={PrzedmiotE8.JEZYK_POLSKI: 80, PrzedmiotE8.JEZYK_OBCY: 90},
        zwolnienia=(Zwolnienie(PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY, PrzedmiotE8.MATEMATYKA),),
    )
    assert kody(waliduj_kandydata(k)) == ["K_ZWOLNIENIE_BEZ_TYTULU"]


def test_zwolnienie_44zx_z_tytulem_z_innego_przedmiotu():
    k = kandydat(
        wyniki_e8={PrzedmiotE8.MATEMATYKA: 70, PrzedmiotE8.JEZYK_OBCY: 90},
        zwolnienia=(Zwolnienie(PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY, PrzedmiotE8.JEZYK_POLSKI),),
        osiagniecia=(OLIMPIADA_MAT,),
        oceny=oceny_z(Przedmiot.MATEMATYKA, Ocena.CELUJACY),
    )
    assert kody(waliduj_kandydata(k)) == ["K_ZWOLNIENIE_BEZ_TYTULU"]


@pytest.mark.parametrize(
    "zmiana",
    [dict(szczebel=Szczebel.WOJEWODZKI), dict(tytul=Tytul.WYSOKIE_MIEJSCE), dict(dziedzina=None)],
)
def test_olimpiada_niespojna(zmiana):
    k = kandydat(osiagniecia=(replace(OLIMPIADA_MAT, **zmiana),))
    assert kody(waliduj_kandydata(k)) == ["K_OSIAGNIECIE_NIESPOJNE"]


def test_konkurs_kuratora_powiatowy_niespojny():
    o = Osiagniecie("kk-1", RodzajZawodow.KONKURS_KURATORA, Zakres.TEMATYCZNY, Szczebel.POWIATOWY, Tytul.LAUREAT)
    assert kody(waliduj_kandydata(kandydat(osiagniecia=(o,)))) == ["K_OSIAGNIECIE_NIESPOJNE"]


# --- oddział -----------------------------------------------------------------


@pytest.mark.parametrize(
    "przedmioty",
    [
        (Przedmiot.FIZYKA, Przedmiot.FIZYKA),
        (Przedmiot.MATEMATYKA, Przedmiot.FIZYKA),
        (Przedmiot.FIZYKA, Przedmiot.JEZYK_POLSKI),
    ],
)
def test_zle_przedmioty_punktowane(przedmioty):
    assert kody(waliduj_oddzial(oddzial("s1-a", "s1", przedmioty_punktowane=przedmioty))) == ["O_PRZEDMIOTY"]


def test_pozycja_max_i_najwyzsza_ocena_z_jezyka_poprawne():
    """E1-D38: „język obcy — najwyższa ocena” i max(biologia, chemia) — praktyka Rzeszowa."""
    od = oddzial("s1-a", "s1", przedmioty_punktowane=(
        (Przedmiot.JEZYK_OBCY, Przedmiot.DRUGI_JEZYK_OBCY), (Przedmiot.BIOLOGIA, Przedmiot.CHEMIA)))
    assert waliduj_oddzial(od) == []
    assert od.przedmioty_punktowane[1] == (Przedmiot.BIOLOGIA, Przedmiot.CHEMIA)


def test_pojedynczy_przedmiot_zamieniany_na_pozycje():
    od = oddzial("s1-a", "s1", przedmioty_punktowane=(Przedmiot.FIZYKA, Przedmiot.JEZYK_OBCY))
    assert od.przedmioty_punktowane == ((Przedmiot.FIZYKA,), (Przedmiot.JEZYK_OBCY,))


@pytest.mark.parametrize("przedmioty", [
    ((Przedmiot.BIOLOGIA, Przedmiot.CHEMIA), (Przedmiot.CHEMIA,)),          # ten sam przedmiot w obu pozycjach
    ((Przedmiot.BIOLOGIA, Przedmiot.MATEMATYKA), (Przedmiot.JEZYK_OBCY,)),  # matematyka liczy się zawsze
])
def test_zle_pozycje_max(przedmioty):
    assert kody(waliduj_oddzial(oddzial("s1-a", "s1", przedmioty_punktowane=przedmioty))) == ["O_PRZEDMIOTY"]


@pytest.mark.parametrize("przedmioty", [(Przedmiot.FIZYKA,), ((), (Przedmiot.FIZYKA,))])
def test_oddzial_wymaga_dwoch_niepustych_pozycji(przedmioty):
    with pytest.raises(ValueError):
        oddzial("s1-a", "s1", przedmioty_punktowane=przedmioty)


def test_kryteria_praktyki_rzeszowa_poprawne():
    kryteria = KRYTERIA_USTAWOWE + (
        KryteriumExAequo(RodzajKryteriumExAequo.SUMA_PROCENT_E8),
        KryteriumExAequo(RodzajKryteriumExAequo.OCENA_Z_PRZEDMIOTU, Przedmiot.MATEMATYKA),
    )
    assert waliduj_oddzial(oddzial("s1-a", "s1", kryteria_ex_aequo=kryteria)) == []


@pytest.mark.parametrize(
    "kryterium",
    [
        KryteriumExAequo(RodzajKryteriumExAequo.OCENA_Z_PRZEDMIOTU),
        KryteriumExAequo(RodzajKryteriumExAequo.SUMA_PROCENT_E8, Przedmiot.MATEMATYKA),
    ],
)
def test_kryterium_z_przedmiotem_tylko_dla_oceny(kryterium):
    o = oddzial("s1-a", "s1", kryteria_ex_aequo=(kryterium,))
    assert kody(waliduj_oddzial(o)) == ["O_KRYTERIUM"]


def test_powtorzone_kryterium():
    o = oddzial("s1-a", "s1", kryteria_ex_aequo=KRYTERIA_USTAWOWE + KRYTERIA_USTAWOWE[:1])
    assert kody(waliduj_oddzial(o)) == ["O_KRYTERIUM_DUPLIKAT"]


# --- powiązania w naborze ------------------------------------------------------


def test_powtorzone_id_kandydata(nabor):
    n = replace(nabor, kandydaci=nabor.kandydaci + (kandydat("k1"),))
    assert kody(waliduj(n)) == ["N_ID_DUPLIKAT"]


def test_oddzial_nieistniejacej_szkoly(nabor):
    n = replace(nabor, oddzialy=nabor.oddzialy + (oddzial("s9-a", "s9"),))
    assert kody(waliduj(n)) == ["N_BRAK_SZKOLY"]


def test_wniosek_do_nieistniejacego_oddzialu(nabor):
    n = replace(nabor, wnioski=(wniosek("k1", "s1-a", "s9-z"), nabor.wnioski[1]))
    assert kody(waliduj(n)) == ["N_WNIOSEK_BRAK_ODDZIALU"]


def test_wniosek_nieistniejacego_kandydata(nabor):
    n = replace(nabor, wnioski=nabor.wnioski + (wniosek("k9", "s1-a"),))
    assert kody(waliduj(n)) == ["N_WNIOSEK_BRAK_KANDYDATA"]


def test_kandydat_bez_wniosku(nabor):
    n = replace(nabor, wnioski=nabor.wnioski[:1])
    assert kody(waliduj(n)) == ["N_KANDYDAT_BEZ_WNIOSKU"]


def test_dwa_wnioski_o_tej_samej_wersji(nabor):
    n = replace(nabor, wnioski=nabor.wnioski + (wniosek("k2", "s4-a"),))
    assert kody(waliduj(n)) == ["N_WNIOSEK_DUPLIKAT_WERSJI"]


# --- reguły wniosku ----------------------------------------------------------


def test_pusty_wniosek(nabor):
    n = replace(nabor, wnioski=(wniosek("k1"), nabor.wnioski[1]))
    assert kody(waliduj(n)) == ["W_PUSTY"]


def test_powtorzony_oddzial(nabor):
    n = replace(nabor, wnioski=(wniosek("k1", "s1-a", "s1-a"), nabor.wnioski[1]))
    assert kody(waliduj(n)) == ["W_POWTORZENIE"]


def test_cztery_szkoly_przy_limicie_3(nabor):
    n = replace(nabor, wnioski=(wniosek("k1", "s1-a", "s2-a", "s3-a", "s4-a"), nabor.wnioski[1]))
    assert kody(waliduj(n)) == ["W_LIMIT_SZKOL"]


def test_cztery_szkoly_przy_limicie_4_poprawne(nabor):
    n = replace(
        nabor,
        wnioski=(wniosek("k1", "s1-a", "s2-a", "s3-a", "s4-a"), nabor.wnioski[1]),
        parametry=ParametryNaboru(max_szkol=4),
    )
    assert waliduj(n) == []


def test_limit_oddzialow_w_szkole(nabor):
    n = replace(nabor, parametry=ParametryNaboru(max_oddzialow_w_szkole=1))
    assert kody(waliduj(n)) == ["W_LIMIT_ODDZIALOW"]  # k1 ma s1-a i s1-b


def test_szkoly_nieciagle(nabor):
    n = replace(nabor, wnioski=(wniosek("k1", "s1-a", "s2-a", "s1-b"), nabor.wnioski[1]))
    assert kody(waliduj(n)) == ["W_SZKOLY_NIECIAGLE"]


def test_szkoly_nieciagle_dopuszczone_po_wylaczeniu_reguly(nabor):
    n = replace(nabor, wnioski=(wniosek("k1", "s1-a", "s2-a", "s1-b"), nabor.wnioski[1]))
    assert waliduj(n, wymagaj_ciaglosci_szkol=False) == []
