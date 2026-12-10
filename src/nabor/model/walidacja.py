"""Walidacja prawna i powiązań (E1-D8): zwraca listę błędów, nie przerywa.

Walidacja fizyczna (zakresy wartości) jest w konstruktorach modeli. Tutaj: spójność faktów
z przepisami, powiązania między modelami w naborze i reguły wniosku.
Odesłania E1-…: docs/DECYZJE.md; opisy reguł: docs/etap-1/model-*.md.
"""

from collections import Counter
from dataclasses import dataclass

from nabor.model.kandydat import Kandydat, Osiagniecie
from nabor.model.katalogi import (
    Ocena,
    PodstawaZwolnienia,
    Przedmiot,
    PrzedmiotE8,
    RodzajKryteriumExAequo,
    RodzajZawodow,
    Runda,
    Szczebel,
    Tytul,
    Zakres,
)
from nabor.model.nabor import Nabor
from nabor.model.szkola import Oddzial
from nabor.model.wniosek import Wniosek

PRZEDMIOT_DLA_E8 = {
    PrzedmiotE8.JEZYK_POLSKI: Przedmiot.JEZYK_POLSKI,
    PrzedmiotE8.MATEMATYKA: Przedmiot.MATEMATYKA,
    PrzedmiotE8.JEZYK_OBCY: Przedmiot.JEZYK_OBCY,
}
PRZEDMIOTY_ZAWSZE_PUNKTOWANE = {Przedmiot.JEZYK_POLSKI, Przedmiot.MATEMATYKA}


@dataclass(frozen=True, slots=True)
class Blad:
    """Jeden błąd walidacji. kod: stały identyfikator reguły (do testów i filtrowania)."""

    kod: str
    obiekt: str
    opis: str


# --- Kandydat ---------------------------------------------------------------


def _daje_zwolnienie_44zx(kandydat: Kandydat, przedmiot: PrzedmiotE8) -> bool:
    """Czy kandydat ma tytuł, który zwalnia z E8 z danego przedmiotu (art. 44zx uso):
    laureat/finalista olimpiady albo laureat konkursu przedmiotowego kuratora (woj./ponadwoj.)."""
    dziedzina = PRZEDMIOT_DLA_E8[przedmiot]
    for o in kandydat.osiagniecia:
        if o.dziedzina is not dziedzina:
            continue
        if o.rodzaj is RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA and o.tytul in (Tytul.LAUREAT, Tytul.FINALISTA):
            return True
        if (
            o.rodzaj is RodzajZawodow.KONKURS_KURATORA
            and o.zakres is Zakres.PRZEDMIOTOWY
            and o.tytul is Tytul.LAUREAT
        ):
            return True
    return False


def daje_celujacy_44j(o: Osiagniecie) -> bool:
    """Art. 44j uso (E1-D35): najwyższą pozytywną ocenę z danych zajęć dostaje laureat konkursu
    przedmiotowego o zasięgu wojewódzkim lub ponadwojewódzkim oraz laureat lub finalista ogólnopolskiej
    olimpiady przedmiotowej. Nie obejmuje finalistów konkursów kuratora ani konkursów tematycznych."""
    if o.dziedzina is None or o.zakres is not Zakres.PRZEDMIOTOWY:
        return False
    if o.rodzaj is RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA:
        return o.szczebel is Szczebel.KRAJOWY and o.tytul in (Tytul.LAUREAT, Tytul.FINALISTA)
    if o.rodzaj is RodzajZawodow.KONKURS_KURATORA:
        return o.szczebel in (Szczebel.WOJEWODZKI, Szczebel.PONADWOJEWODZKI) and o.tytul is Tytul.LAUREAT
    return False


def waliduj_kandydata(k: Kandydat) -> list[Blad]:
    bledy: list[Blad] = []

    brakujace = [p.value for p in Przedmiot if p not in k.oceny]
    if brakujace:
        bledy.append(Blad("K_OCENY_NIEPELNE", k.id, f"brak ocen ze świadectwa: {', '.join(brakujace)} (E1-D3)"))

    zwolnione: dict[PrzedmiotE8, PodstawaZwolnienia] = {}
    for z in k.zwolnienia:
        if z.podstawa is PodstawaZwolnienia.CALY_EGZAMIN:
            if z.przedmiot is not None:
                bledy.append(Blad("K_ZWOLNIENIE_PRZEDMIOT", k.id, "zwolnienie z całego egzaminu nie wskazuje przedmiotu"))
            for p in PrzedmiotE8:
                zwolnione[p] = z.podstawa
        elif z.przedmiot is None:
            bledy.append(Blad("K_ZWOLNIENIE_PRZEDMIOT", k.id, f"zwolnienie {z.podstawa.value} musi wskazywać przedmiot"))
        else:
            zwolnione[z.przedmiot] = z.podstawa

    for p in PrzedmiotE8:
        ma_wynik = p in k.wyniki_e8
        if ma_wynik and p in zwolnione:
            bledy.append(Blad("K_E8_WYNIK_I_ZWOLNIENIE", k.id, f"{p.value}: jest wynik i zwolnienie"))
        if not ma_wynik and p not in zwolnione:
            bledy.append(Blad("K_E8_BRAK_BEZ_ZWOLNIENIA", k.id, f"{p.value}: brak wyniku i brak zwolnienia"))
        if zwolnione.get(p) is PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY and not _daje_zwolnienie_44zx(k, p):
            bledy.append(Blad("K_ZWOLNIENIE_BEZ_TYTULU", k.id, f"{p.value}: zwolnienie z art. 44zx bez pasującego tytułu (E1-D4)"))

    for o in k.osiagniecia:
        if o.rodzaj is RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA:
            if o.szczebel is not Szczebel.KRAJOWY or o.tytul not in (Tytul.LAUREAT, Tytul.FINALISTA) or o.dziedzina is None:
                bledy.append(Blad("K_OSIAGNIECIE_NIESPOJNE", k.id, f"{o.zawody_id}: olimpiada wymaga szczebla krajowego, tytułu laureata/finalisty i dziedziny"))
        if o.rodzaj is RodzajZawodow.KONKURS_KURATORA and o.szczebel not in (Szczebel.WOJEWODZKI, Szczebel.PONADWOJEWODZKI):
            bledy.append(Blad("K_OSIAGNIECIE_NIESPOJNE", k.id, f"{o.zawody_id}: konkurs kuratora jest wojewódzki albo ponadwojewódzki"))
        if daje_celujacy_44j(o) and k.oceny.get(o.dziedzina) is not Ocena.CELUJACY:
            bledy.append(Blad("K_44J_BRAK_CELUJACEJ", k.id, f"{o.zawody_id}: tytuł daje ocenę celującą z {o.dziedzina.value} (art. 44j uso, E1-D35)"))
    return bledy


# --- Oddział ----------------------------------------------------------------


def waliduj_oddzial(o: Oddzial) -> list[Blad]:
    bledy: list[Blad] = []
    wszystkie = [p for pozycja in o.przedmioty_punktowane for p in pozycja]
    if len(set(wszystkie)) != len(wszystkie) or set(wszystkie) & PRZEDMIOTY_ZAWSZE_PUNKTOWANE:
        bledy.append(Blad("O_PRZEDMIOTY", o.id, "pozycje punktowane: rozłączne, bez powtórzeń, bez polskiego i matematyki (art. 134 ust. 2 pkt 2; E1-D38)"))

    for kr in o.kryteria_ex_aequo:
        z_przedmiotem = kr.rodzaj is RodzajKryteriumExAequo.OCENA_Z_PRZEDMIOTU
        if z_przedmiotem != (kr.przedmiot is not None):
            bledy.append(Blad("O_KRYTERIUM", o.id, f"{kr.rodzaj.value}: przedmiot podaje się tylko dla oceny z przedmiotu"))
    if len(set(o.kryteria_ex_aequo)) != len(o.kryteria_ex_aequo):
        bledy.append(Blad("O_KRYTERIUM_DUPLIKAT", o.id, "powtórzone kryterium ex-aequo"))
    return bledy


# --- Wniosek (w kontekście naboru) -------------------------------------------


def waliduj_wniosek(w: Wniosek, nabor: Nabor, wymagaj_ciaglosci_szkol: bool = True) -> list[Blad]:
    obiekt = f"wniosek {w.kandydat_id} {w.runda.value} v{w.wersja}"
    bledy: list[Blad] = []
    if not w.oddzialy:
        return [Blad("W_PUSTY", obiekt, "wniosek bez oddziałów")]
    if len(set(w.oddzialy)) != len(w.oddzialy):
        bledy.append(Blad("W_POWTORZENIE", obiekt, "powtórzony oddział"))

    szkola_oddzialu = {o.id: o.szkola_id for o in nabor.oddzialy}
    nieznane = [oid for oid in w.oddzialy if oid not in szkola_oddzialu]
    if nieznane:
        bledy.append(Blad("N_WNIOSEK_BRAK_ODDZIALU", obiekt, f"nieistniejące oddziały: {', '.join(nieznane)}"))
    szkoly = [szkola_oddzialu[oid] for oid in w.oddzialy if oid in szkola_oddzialu]

    if len(set(szkoly)) > nabor.parametry.max_szkol:
        bledy.append(Blad("W_LIMIT_SZKOL", obiekt, f"{len(set(szkoly))} szkół > max_szkol={nabor.parametry.max_szkol} (art. 156 ust. 1)"))
    limit = nabor.parametry.max_oddzialow_w_szkole
    if limit is not None:
        for szkola, ile in Counter(szkoly).items():
            if ile > limit:
                bledy.append(Blad("W_LIMIT_ODDZIALOW", obiekt, f"szkoła {szkola}: {ile} oddziałów > {limit}"))
    if wymagaj_ciaglosci_szkol:
        bloki = [s for i, s in enumerate(szkoly) if i == 0 or s != szkoly[i - 1]]
        if len(bloki) != len(set(bloki)):
            bledy.append(Blad("W_SZKOLY_NIECIAGLE", obiekt, "oddziały jednej szkoły nie stoją obok siebie (E1-D16)"))
    return bledy


# --- Nabór ------------------------------------------------------------------


def _duplikaty(ids: list[str]) -> list[str]:
    return [i for i, n in Counter(ids).items() if n > 1]


def waliduj(nabor: Nabor, wymagaj_ciaglosci_szkol: bool = True) -> list[Blad]:
    """Pełna walidacja naboru: modele, powiązania, wnioski. Pusta lista = poprawny nabór."""
    bledy: list[Blad] = []

    for rodzaj, ids in (
        ("szkoła", [s.id for s in nabor.szkoly]),
        ("oddział", [o.id for o in nabor.oddzialy]),
        ("kandydat", [k.id for k in nabor.kandydaci]),
    ):
        for d in _duplikaty(ids):
            bledy.append(Blad("N_ID_DUPLIKAT", d, f"powtórzone id ({rodzaj})"))

    id_szkol = {s.id for s in nabor.szkoly}
    for o in nabor.oddzialy:
        if o.szkola_id not in id_szkol:
            bledy.append(Blad("N_BRAK_SZKOLY", o.id, f"nieistniejąca szkoła {o.szkola_id}"))
        bledy.extend(waliduj_oddzial(o))

    for k in nabor.kandydaci:
        bledy.extend(waliduj_kandydata(k))

    id_kandydatow = {k.id for k in nabor.kandydaci}
    klucze = [(w.kandydat_id, w.runda, w.wersja) for w in nabor.wnioski]
    for kid, runda, wersja in [k for k, n in Counter(klucze).items() if n > 1]:
        bledy.append(Blad("N_WNIOSEK_DUPLIKAT_WERSJI", kid, f"dwa wnioski {runda.value} v{wersja}"))
    for w in nabor.wnioski:
        if w.kandydat_id not in id_kandydatow:
            bledy.append(Blad("N_WNIOSEK_BRAK_KANDYDATA", w.kandydat_id, "wniosek nieistniejącego kandydata"))
        bledy.extend(waliduj_wniosek(w, nabor, wymagaj_ciaglosci_szkol))

    z_wnioskiem = {w.kandydat_id for w in nabor.wnioski if w.runda is Runda.GLOWNA}
    for k in nabor.kandydaci:
        if k.id not in z_wnioskiem:
            bledy.append(Blad("N_KANDYDAT_BEZ_WNIOSKU", k.id, "brak wniosku w rundzie głównej"))
    return bledy
