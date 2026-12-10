"""Generator syntetycznego naboru (prototyp v0): szkoły → kandydaci → wnioski → Nabor.

Deterministyczny: ten sam seed i te same parametry dają identyczny nabór.
Opis, stan i lista rzeczy do dodania: docs/etap-1/generator.md. Kalibracja: kalibracja.py.
"""

import json
import warnings
from dataclasses import asdict, dataclass, field
from functools import cache
from datetime import datetime, timedelta
from statistics import NormalDist

import numpy as np

from nabor.generator import kalibracja as K
from nabor.generator import vulcan as V
from nabor.model.kandydat import Kandydat, Osiagniecie, Zwolnienie
from nabor.model.katalogi import (
    KryteriumRemisowe,
    Ocena,
    PodstawaZwolnienia,
    Przedmiot,
    PrzedmiotE8,
    RodzajKryteriumExAequo,
    RodzajZawodow,
    Szczebel,
    Tytul,
    TypSzkoly,
    Zachowanie,
    Zakres,
)
from nabor.model.nabor import Nabor, ParametryNaboru
from nabor.model.walidacja import daje_celujacy_44j
from nabor.model.szkola import KRYTERIA_USTAWOWE, KryteriumExAequo, Oddzial, Szkola
from nabor.model.wniosek import Wniosek

WERSJA_GENERATORA = "0.9"
TRYBY_SZKOL = ("rzeszow2026", "losowe")
NAZWA_TYPU = {
    TypSzkoly.LICEUM: "Liceum Ogólnokształcące",
    TypSzkoly.TECHNIKUM: "Technikum",
    TypSzkoly.BRANZOWA_I_STOPNIA: "Branżowa Szkoła I stopnia",
}


@dataclass(frozen=True, slots=True)
class ParametryScenariusza:
    """Wejście generatora. Wartości domyślne: skala Rzeszowa 2026 (E1-D24) i założenia (E1-Z7).

    szkoly: "rzeszow2026" (domyślnie) = wierna kopia 25 szkół / 111 oddziałów VULCAN 2026 (E1-D40);
        "losowe" = szkoły i oddziały losowane z list empirycznych (do testów wrażliwości i skalowania).
    premia_popularnosci: tylko wierna kopia — dodaje do użyteczności oddziału premię α z pliku kalibracji,
        dopasowaną do liczby chętnych w VULCAN 2026 (E1-D41). False = sam model preferencji.
    liczba_szkol: tylko dla szkoly="losowe": liczba szkół każdego typu; None = jak w Rzeszowie 2026 (9 LO, 12 T, 4 BS).
    kandydaci_na_miejsce: liczba kandydatów / liczba miejsc.
    max_szkol: ile szkół wpisuje każdy kandydat (i limit prawny w naborze, art. 156 ust. 1).
    srednio_oddzialow_na_szkole: średnia liczba najlepszych oddziałów, które kandydat wpisuje w jednej
        szkole; liczba losowana per kandydat: 1 + Poisson(średnio − 1) (E1-D30).
    max_oddzialow_we_wniosku: górny limit tej liczby (zachowanie generatora, nie limit prawny).
    waga_prestizu, waga_profilu, waga_poziomu, szum_preferencji: model preferencji (E1-D26).
    seed_losowania: ziarno losowania remisów w silniku (E1-O7, E1-D31); None = równe seed.
    waga_zdolnosci_w_ocenach: jak mocno oceny z przedmiotów zależą od wspólnej zdolności (0–1, E1-D39);
        mniej = oceny ucznia bardziej zróżnicowane między przedmiotami = rankingi oddziałów mniej podobne.
    oszczednosc_szostek: kształt rozkładu ocen (0–1, E1-D43): 0 = szeroki (ok. 27% szóstek, v0.7),
        1 = oszczędny (mało szóstek w przedmiotach głównych); udział wyróżnień zawsze = K.UDZIAL_WYROZNIEN_DOCELOWY.
    zgodnosc_ocen_z_e8: związek ocen ze świadectwa ze zdolnością mierzoną E8 (0–1, E1-D44); 1 = pełny (v0.8),
        mniej = większy wpływ „łagodności oceniania” → więcej wyróżnień u kandydatów o średnich wynikach E8.
    udzial_tytulow_pierwszenstwa: odsetek kandydatów z tytułem dającym pierwszeństwo (art. 132 PO, E1-D32).
    udzial_zwolnien_innych: odsetek zwolnionych z E8 z przyczyn losowych/zdrowotnych (art. 44zw/44zz, E1-D33).
    """

    seed: int = 0
    seed_losowania: int | None = None
    szkoly: str = "rzeszow2026"
    premia_popularnosci: bool = True
    liczba_szkol: dict[TypSzkoly, int] | None = None
    kandydaci_na_miejsce: float = K.KANDYDACI_NA_MIEJSCE
    max_szkol: int = 3
    srednio_oddzialow_na_szkole: float = 2.3
    max_oddzialow_we_wniosku: int = 6
    waga_prestizu: float = 1.2
    waga_profilu: float = 1.0
    waga_poziomu: float = 1.0
    szum_preferencji: float = 0.5
    udzial_szkol_z_kryteriami_praktyki: float = K.UDZIAL_SZKOL_Z_KRYTERIAMI_PRAKTYKI
    waga_zdolnosci_w_ocenach: float = K.WAGA_ZDOLNOSCI_W_OCENACH
    oszczednosc_szostek: float = K.OSZCZEDNOSC_SZOSTEK
    zgodnosc_ocen_z_e8: float = K.ZGODNOSC_OCEN_Z_E8
    udzial_tytulow_pierwszenstwa: float = K.UDZIAL_TYTULOW_PIERWSZENSTWA
    udzial_zwolnien_innych: float = K.UDZIAL_ZWOLNIEN_INNYCH

    def __post_init__(self) -> None:
        if self.szkoly not in TRYBY_SZKOL:
            raise ValueError(f"szkoly: {self.szkoly!r} — dozwolone {TRYBY_SZKOL}")
        if not 0.0 <= self.zgodnosc_ocen_z_e8 <= 1.0:
            raise ValueError("zgodnosc_ocen_z_e8 musi być w [0, 1] (E1-D44)")
        if not 0.0 <= self.oszczednosc_szostek <= 1.0:
            raise ValueError("oszczednosc_szostek musi być w [0, 1] (E1-D43)")
        if self.liczba_szkol is not None and self.szkoly != "losowe":
            raise ValueError("liczba_szkol działa tylko z szkoly='losowe' (E1-D40)")

    def jako_slownik(self) -> dict:
        d = asdict(self)
        if self.liczba_szkol is not None:
            d["liczba_szkol"] = {t.value: n for t, n in self.liczba_szkol.items()}
        return d


@dataclass
class _Ukryte:
    """Cechy ukryte — używane tylko w generatorze, nie trafiają do Nabor (E1-D9)."""

    prestiz_szkoly: dict[str, float] = field(default_factory=dict)
    orientacja_oddzialu: dict[str, np.ndarray] = field(default_factory=dict)
    premia_oddzialu: dict[str, float] = field(default_factory=dict)  # E1-D41, tylko wierna kopia


def _losuj_z_wagami(rng: np.random.Generator, rozklad: dict):
    wartosci = list(rozklad)
    wagi = np.array([rozklad[w] for w in wartosci], dtype=float)
    return wartosci[rng.choice(len(wartosci), p=wagi / wagi.sum())]


def _progi(rozklad: dict[int, float]) -> tuple[list[int], np.ndarray]:
    """Progi na skali N(0,1) dające zadany rozkład kategorii (np. ocen)."""
    kategorie = sorted(rozklad)
    skumulowane = np.cumsum([rozklad[k] for k in kategorie])[:-1]
    return kategorie, np.array([NormalDist().inv_cdf(min(p, 1 - 1e-9)) for p in skumulowane])


# --- 1. Szkoły i oddziały ----------------------------------------------------


def _szkoly_rzeszow2026(ukryte: _Ukryte):
    """Wierna kopia Rzeszowa 2026 (E1-D40): szkoły i oddziały 1:1 z VULCAN, prestiż szkoły = średnia
    averageScore jej oddziałów (bez szumu), kryteria ex-aequo z konfiguracji portalu (E1-Z11). Bez losowania."""
    szkoly, oddzialy = [], []
    wg_szkoly: dict[str, list] = {}
    for od in V.oddzialy():
        wg_szkoly.setdefault(od.szkola, []).append(od)
    for nazwa, ods in wg_szkoly.items():
        sid = f"s{len(szkoly) + 1:03d}"
        szkoly.append(Szkola(sid, nazwa, ods[0].typ))
        ukryte.prestiz_szkoly[sid] = float(np.mean([od.srednia_punktow for od in ods]))
        for j, wzor in enumerate(ods):
            oid = f"{sid}-{wzor.oznaczenie.replace('/', '_')}"
            oddzialy.append(Oddzial(
                id=oid, szkola_id=sid, profil=wzor.profil, pojemnosc=wzor.pojemnosc,
                przedmioty_punktowane=wzor.przedmioty_punktowane,
                kryteria_ex_aequo=V.kryteria_ex_aequo(wzor, j),
            ))
            ukryte.orientacja_oddzialu[oid] = V.orientacja(wzor, K.ORIENTACJA_PRZEDMIOTU)
    return szkoly, oddzialy


def _generuj_szkoly(p: ParametryScenariusza, rng: np.random.Generator, ukryte: _Ukryte):
    if p.szkoly == "rzeszow2026":
        return _szkoly_rzeszow2026(ukryte)
    liczba = p.liczba_szkol or {t: len(v) for t, v in K.PRESTIZ.items()}
    szkoly, oddzialy = [], []
    for typ, n in liczba.items():
        for nr in range(1, n + 1):
            sid = f"s{len(szkoly) + 1:03d}"
            szkoly.append(Szkola(sid, f"{NAZWA_TYPU[typ]} nr {nr}", typ))
            ukryte.prestiz_szkoly[sid] = float(rng.choice(K.PRESTIZ[typ]) + rng.normal(0, 5))

            kryteria = KRYTERIA_USTAWOWE
            if rng.random() < p.udzial_szkol_z_kryteriami_praktyki:
                kryteria += (KryteriumExAequo(RodzajKryteriumExAequo.SUMA_PROCENT_E8),)
                if rng.random() < 0.5:
                    kryteria += (KryteriumExAequo(RodzajKryteriumExAequo.OCENA_Z_PRZEDMIOTU, Przedmiot.MATEMATYKA),)

            # Profil, przedmioty punktowane i orientacja: rzeczywiste oddziały VULCAN 2026 tego typu (E1-D38).
            pula = [od for od in V.oddzialy() if od.typ is typ]
            k = int(rng.choice(K.ODDZIALY_NA_SZKOLE[typ]))
            kolejnosc = [int(i) for i in rng.permutation(len(pula))]
            for j in range(k):
                wzor = pula[kolejnosc[j % len(pula)]]
                oid = f"{sid}-{chr(ord('a') + j)}"
                oddzialy.append(Oddzial(
                    id=oid,
                    szkola_id=sid,
                    profil=wzor.profil,
                    pojemnosc=int(_losuj_z_wagami(rng, K.POJEMNOSCI[typ])),
                    przedmioty_punktowane=wzor.przedmioty_punktowane,
                    kryteria_ex_aequo=kryteria,
                ))
                ukryte.orientacja_oddzialu[oid] = V.orientacja(wzor, K.ORIENTACJA_PRZEDMIOTU)
    return szkoly, oddzialy


# --- 2. Kandydaci ------------------------------------------------------------


@cache
def _skala_e8(przedmiot: str) -> tuple[np.ndarray, np.ndarray, float]:
    """Skala centylowa CKE dla przedmiotu: (wyniki %, centyle) oraz przesunięcie δ cechy ukrytej,
    przy którym średni wynik równa się średniej docelowej (Rzeszów). Wynik ucznia = najmniejszy
    wynik ze skali, którego centyl ≥ 100·Φ(cecha + δ) — transformacja kwantylowa (E1-D27)."""
    dane = json.loads(K.ZRODLO_CENTYLI_E8.read_text(encoding="utf-8"))["centyle"][K.KLUCZ_CENTYLI_E8[przedmiot]]
    wyniki = np.array([int(x) for x in dane], dtype=int)
    centyle = np.array(list(dane.values()), dtype=float)
    siatka = np.array([NormalDist().inv_cdf((i + 0.5) / 4000) for i in range(4000)])

    def srednia(delta: float) -> float:
        return float(_kwantyl(siatka + delta, wyniki, centyle).mean())

    lo, hi = -3.0, 3.0
    for _ in range(50):
        sr = (lo + hi) / 2
        lo, hi = (sr, hi) if srednia(sr) < K.E8_SREDNIA_DOCELOWA[przedmiot] else (lo, sr)
    return wyniki, centyle, (lo + hi) / 2


def _kwantyl(cecha: np.ndarray, wyniki: np.ndarray, centyle: np.ndarray) -> np.ndarray:
    q = 100 * np.array([NormalDist().cdf(float(c)) for c in cecha])
    return wyniki[np.minimum(np.searchsorted(centyle, q, side="left"), len(wyniki) - 1)]



def _cecha(z: np.ndarray, o: np.ndarray, rng: np.random.Generator, waga_z: float, kierunek) -> np.ndarray:
    """Cecha ukryta ~ N(0, 1): waga_z·z + wkład orientacji (0,3 w kierunku przedmiotu) + szum."""
    kier = np.array(kierunek, dtype=float)
    norma = np.linalg.norm(kier)
    wklad_o = (o @ (kier / norma)) * 0.3 if norma else 0.0
    waga_szumu = np.sqrt(max(1 - waga_z**2 - (0.09 if norma else 0.0), 0.05))
    return waga_z * z + wklad_o + waga_szumu * rng.normal(size=len(z))


def _cechy_swiadectwa(z, o, rng, waga_z: float = K.WAGA_ZDOLNOSCI_W_OCENACH) -> tuple[dict, np.ndarray]:
    """Cechy ukryte ocen (po jednej na przedmiot) i oceny zachowania (już jako kategorie 1–6)."""
    cechy_ocen = {p: _cecha(z, o, rng, K.WAGA_Z_LATWE if K.WAGA_Z_LATWE is not None and p.value in K.PRZEDMIOTY_LATWE
                            else waga_z, K.ORIENTACJA_PRZEDMIOTU[p]) for p in Przedmiot}
    kat_zach, progi_zach = _progi(K.ROZKLAD_ZACHOWANIA)
    zachowanie = np.array(kat_zach)[np.searchsorted(progi_zach, _cecha(z, o, rng, K.WAGA_Z_ZACHOWANIA, (0, 0, 0)))]
    return cechy_ocen, zachowanie


def ksztalt_ocen(oszczednosc: float) -> dict[int, float]:
    """Kształt rozkładu ocen (E1-D43): mieszanka (1 − t)·szeroki + t·oszczędny, t ∈ [0, 1]."""
    return {o: (1 - oszczednosc) * K.ROZKLAD_OCEN_SZEROKI[o] + oszczednosc * K.ROZKLAD_OCEN_OSZCZEDNY[o]
            for o in K.ROZKLAD_OCEN_SZEROKI}


def _oceny(cechy_ocen: dict, delta: float, oszczednosc: float = K.OSZCZEDNOSC_SZOSTEK) -> dict:
    """Oceny 2–6: cecha + przesunięcie przedmiotu (E1-Z12) + δ, pocięta progami kształtu (E1-D43)."""
    kat_ocen, progi_ocen = _progi(ksztalt_ocen(oszczednosc))
    latwe = K.ROZKLAD_OCEN_LATWE is not None
    if latwe:
        kat_l, progi_l = _progi(K.ROZKLAD_OCEN_LATWE)
    wynik = {}
    for p, c in cechy_ocen.items():
        if latwe and p.value in K.PRZEDMIOTY_LATWE:  # E1-Z14: własny kształt, bez przesunięcia przedmiotu
            wynik[p] = np.array(kat_l)[np.searchsorted(progi_l, c + delta)]
        else:
            wynik[p] = np.array(kat_ocen)[np.searchsorted(progi_ocen, c + delta + K.PRZESUNIECIE_PRZEDMIOTU.get(p.value, 0.0))]
    return wynik


def _udzial_wyroznien(oceny: dict, zachowanie: np.ndarray) -> float:
    """§19 rozp. o ocenianiu: średnia ocen ≥ 4,75 i zachowanie ≥ bardzo dobre (średnia ze wszystkich
    obowiązkowych zajęć ze świadectwa — uproszczenie do czasu modułu reguł)."""
    srednia = np.mean(np.stack(list(oceny.values())), axis=0)
    return float(np.mean((srednia >= K.PROG_SREDNIEJ_WYROZNIENIA - 1e-9) & (zachowanie >= K.MIN_ZACHOWANIE_WYROZNIENIA)))


@cache
def _przesuniecie_ocen(waga_z: float = K.WAGA_ZDOLNOSCI_W_OCENACH, oszczednosc: float = K.OSZCZEDNOSC_SZOSTEK) -> float:
    """δ ocen (E1-D28): bisekcja na stałej próbie (K.SEED_KALIBRACJI), tak by udział wyróżnień
    = K.UDZIAL_WYROZNIEN_DOCELOWY. Jak δ dla E8 — kształt rozkładu zostaje, przesuwa się poziom."""
    rng = np.random.default_rng(K.SEED_KALIBRACJI)
    z, o = rng.normal(size=K.PROBA_KALIBRACJI), rng.normal(size=(K.PROBA_KALIBRACJI, 3))
    cechy_ocen, zachowanie = _cechy_swiadectwa(z, o, rng, waga_z)
    lo, hi = -3.0, 3.0
    for _ in range(40):
        sr = (lo + hi) / 2
        lo, hi = (sr, hi) if _udzial_wyroznien(_oceny(cechy_ocen, sr, oszczednosc), zachowanie) < K.UDZIAL_WYROZNIEN_DOCELOWY else (lo, sr)
    return (lo + hi) / 2


E8_DLA_PRZEDMIOTU = {
    Przedmiot.JEZYK_POLSKI: PrzedmiotE8.JEZYK_POLSKI,
    Przedmiot.MATEMATYKA: PrzedmiotE8.MATEMATYKA,
    Przedmiot.JEZYK_OBCY: PrzedmiotE8.JEZYK_OBCY,
}


def _tytuly_pierwszenstwa(z, o, rng, udzial: float) -> dict[int, Osiagniecie]:
    """Tytuły dające pierwszeństwo (art. 132 PO, E1-D32). Dostaje je dokładnie round(udział·n) kandydatów
    o najwyższym talencie (zdolność z + szum), więc tytuł jest spójny z wynikami (E1-D13). Dziedzina:
    waga bazowa × exp(2·dopasowanie orientacji kandydata do przedmiotu)."""
    n = len(z)
    ile = round(udzial * n)
    if ile == 0:
        return {}
    talent = z + 0.5 * rng.normal(size=n)
    wybrani = np.argsort(-talent, kind="stable")[:ile]
    dziedziny = list(K.DZIEDZINY_TYTULOW)
    kierunki = np.array([K.ORIENTACJA_PRZEDMIOTU[d] for d in dziedziny], dtype=float)
    normy = np.linalg.norm(kierunki, axis=1, keepdims=True)
    kierunki = np.divide(kierunki, normy, out=np.zeros_like(kierunki), where=normy > 0)
    wagi_bazowe = np.array([K.DZIEDZINY_TYTULOW[d] for d in dziedziny])
    o_norm = o / np.linalg.norm(o, axis=1, keepdims=True)
    tytuly = {}
    for nr, i in enumerate(wybrani):
        w = wagi_bazowe * np.exp(2.0 * kierunki @ o_norm[i])
        dziedzina = dziedziny[rng.choice(len(dziedziny), p=w / w.sum())]
        if rng.random() < K.UDZIAL_OLIMPIAD_W_TYTULACH:
            tytul = Osiagniecie(
                zawody_id=f"olimpiada-{dziedzina.value}", rodzaj=RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA,
                zakres=Zakres.PRZEDMIOTOWY, szczebel=Szczebel.KRAJOWY, dziedzina=dziedzina,
                tytul=Tytul.LAUREAT if rng.random() < K.UDZIAL_LAUREATOW_W_OLIMPIADACH else Tytul.FINALISTA,
            )
        else:
            tytul = Osiagniecie(
                zawody_id=f"konkurs-przedmiotowy-{dziedzina.value}", rodzaj=RodzajZawodow.KONKURS_KURATORA,
                zakres=Zakres.PRZEDMIOTOWY, szczebel=Szczebel.WOJEWODZKI, dziedzina=dziedzina, tytul=Tytul.LAUREAT,
            )
        tytuly[int(i)] = tytul
    return tytuly


def _zwolnienia_inne(n: int, rng, udzial: float, wykluczeni: set[int]) -> dict[int, tuple[Zwolnienie, ...]]:
    """Zwolnienia z E8 z przyczyn losowych/zdrowotnych (E1-D33): połowa z całego egzaminu (art. 44zw),
    połowa z jednego przedmiotu (art. 44zz). Kandydaci z tytułem są pomijani."""
    wynik = {}
    for i in np.flatnonzero(rng.random(n) < udzial):
        if int(i) in wykluczeni:
            continue
        if rng.random() < 0.5:
            wynik[int(i)] = (Zwolnienie(PodstawaZwolnienia.CALY_EGZAMIN),)
        else:
            wynik[int(i)] = (Zwolnienie(PodstawaZwolnienia.PRZEDMIOT, list(PrzedmiotE8)[rng.integers(3)]),)
    return wynik


def _generuj_kandydatow(n: int, rng: np.random.Generator, p: "ParametryScenariusza"):
    """Spójni kandydaci (E1-D13): zdolność z i orientacja o (ścisła, przyrodnicza, humanistyczna)."""
    z = rng.normal(size=n)
    o = rng.normal(size=(n, 3))

    def cecha(waga_z: float, kierunek):
        return _cecha(z, o, rng, waga_z, kierunek)

    e8 = {}
    for przedmiot, kierunek in (
        (PrzedmiotE8.JEZYK_POLSKI, K.ORIENTACJA_PRZEDMIOTU[Przedmiot.JEZYK_POLSKI]),
        (PrzedmiotE8.MATEMATYKA, K.ORIENTACJA_PRZEDMIOTU[Przedmiot.MATEMATYKA]),
        (PrzedmiotE8.JEZYK_OBCY, K.ORIENTACJA_PRZEDMIOTU[Przedmiot.JEZYK_OBCY]),
    ):
        wyniki, centyle, delta = _skala_e8(przedmiot.value)
        e8[przedmiot] = _kwantyl(cecha(0.8, kierunek) + delta, wyniki, centyle)

    r = p.zgodnosc_ocen_z_e8  # E1-D44: zdolność „świadectwowa” = r·z + √(1 − r²)·łagodność oceniania
    z_sw = z if r >= 1 else r * z + np.sqrt(1 - r * r) * rng.normal(size=len(z))
    cechy_ocen, zachowanie = _cechy_swiadectwa(z_sw, o, rng, p.waga_zdolnosci_w_ocenach)
    oceny = _oceny(cechy_ocen, _przesuniecie_ocen(p.waga_zdolnosci_w_ocenach, p.oszczednosc_szostek), p.oszczednosc_szostek)

    logit = np.log(K.P_OSIAGNIECIE_SREDNIO / (1 - K.P_OSIAGNIECIE_SREDNIO))
    p_osiagniecia = 1 / (1 + np.exp(-(logit + 1.0 * z)))

    tytuly = _tytuly_pierwszenstwa(z, o, rng, p.udzial_tytulow_pierwszenstwa)
    zwolnienia_inne = _zwolnienia_inne(n, rng, p.udzial_zwolnien_innych, wykluczeni=set(tytuly))

    kandydaci = []
    for i in range(n):
        osiagniecia = ()
        if rng.random() < p_osiagniecia[i]:
            if rng.random() < 0.7:
                osiagniecia = (Osiagniecie(
                    zawody_id=f"zawody-{rng.integers(1, 40)}",
                    rodzaj=RodzajZawodow.INNE_ZAWODY,
                    zakres=[Zakres.WIEDZY, Zakres.SPORTOWY, Zakres.ARTYSTYCZNY][rng.integers(3)],
                    szczebel=_losuj_z_wagami(rng, {Szczebel.POWIATOWY: 0.5, Szczebel.WOJEWODZKI: 0.35, Szczebel.KRAJOWY: 0.15}),
                    tytul=Tytul.WYSOKIE_MIEJSCE,
                ),)
            else:
                osiagniecia = (Osiagniecie(
                    zawody_id=f"konkurs-kuratora-{rng.integers(1, 10)}",
                    rodzaj=RodzajZawodow.KONKURS_KURATORA,
                    zakres=Zakres.TEMATYCZNY,
                    szczebel=Szczebel.WOJEWODZKI,
                    tytul=Tytul.FINALISTA if rng.random() < 0.7 else Tytul.LAUREAT,
                ),)
        kryteria = frozenset(
            KryteriumRemisowe(nazwa) for nazwa, pr in K.P_KRYTERIA_REMISOWE.items() if rng.random() < pr
        )
        zwolnienia: tuple[Zwolnienie, ...] = ()
        if i in tytuly:
            tytul = tytuly[i]
            osiagniecia += (tytul,)
            przedmiot_e8 = E8_DLA_PRZEDMIOTU.get(tytul.dziedzina)
            if przedmiot_e8 is not None:  # art. 44zx ust. 1: zwolnienie z mocy prawa (E1-D34)
                zwolnienia = (Zwolnienie(PodstawaZwolnienia.TYTUL_LAUREATA_FINALISTY, przedmiot_e8),)
        zwolnienia += zwolnienia_inne.get(i, ())
        celujace = {o.dziedzina for o in osiagniecia if daje_celujacy_44j(o)}
        zwolnione_e8 = {pe for zw in zwolnienia for pe in ((zw.przedmiot,) if zw.przedmiot else PrzedmiotE8)}
        kandydaci.append(Kandydat(
            id=f"k{i + 1:05d}",
            imie=K.IMIONA[rng.integers(len(K.IMIONA))],
            nazwisko=K.NAZWISKA[rng.integers(len(K.NAZWISKA))],
            wyniki_e8={p: int(v[i]) for p, v in e8.items() if p not in zwolnione_e8},
            oceny={p: Ocena(6 if p in celujace else int(v[i])) for p, v in oceny.items()},
            zachowanie=Zachowanie(int(zachowanie[i])),
            osiagniecia=osiagniecia,
            zwolnienia=zwolnienia,
            wolontariat=bool(rng.random() < K.P_WOLONTARIAT),
            kryteria_remisowe=kryteria,
        ))
    return kandydaci, z, o


# --- 3. Wnioski --------------------------------------------------------------


def _prestiz_na_skali_miejsc(oddzialy, ukryte: _Ukryte) -> np.ndarray:
    """Prestiż oddziału jako pozycja na skali miejsc: kwantyl (ważony pojemnością) zamieniony na N(0,1).
    Dzięki temu jest porównywalny ze zdolnością z kandydata (też N(0,1)): uczeń z kwantylu q
    „pasuje” do oddziałów, nad którymi jest ok. q miejsc słabszych."""
    prestiz = np.array([ukryte.prestiz_szkoly[od.szkola_id] for od in oddzialy])
    pojemnosc = np.array([od.pojemnosc for od in oddzialy], dtype=float)
    kolejnosc = np.argsort(prestiz, kind="stable")
    srodek = (np.cumsum(pojemnosc[kolejnosc]) - pojemnosc[kolejnosc] / 2) / pojemnosc.sum()
    wynik = np.empty(len(oddzialy))
    wynik[kolejnosc] = [NormalDist().inv_cdf(q) for q in srodek]
    return wynik


def _generuj_wnioski(p, rng, kandydaci, z, o, oddzialy, ukryte: _Ukryte):
    """Użyteczność oddziału (E1-D26):
    u = waga_prestizu·prestiż − waga_poziomu·(prestiż − z)² + waga_profilu·dopasowanie profilu + szum.
    prestiż i z na wspólnej skali N(0,1); kwadratowa kara za poziom sprawia, że słaby uczeń nie celuje
    w szkoły elitarne, a mała premia za prestiż daje typową „ambicję” (cel nieco powyżej własnego poziomu)."""
    prestiz = _prestiz_na_skali_miejsc(oddzialy, ukryte)
    orientacja = np.stack([ukryte.orientacja_oddzialu[od.id] for od in oddzialy])  # m × 3
    o_norm = o / np.linalg.norm(o, axis=1, keepdims=True)
    u = (
        p.waga_prestizu * prestiz[None, :]
        - p.waga_poziomu * (prestiz[None, :] - z[:, None]) ** 2
        + p.waga_profilu * (o_norm @ orientacja.T)
        + p.szum_preferencji * rng.normal(size=(len(kandydaci), len(oddzialy)))
        + np.array([ukryte.premia_oddzialu.get(od.id, 0.0) for od in oddzialy])[None, :]  # E1-D41
    )

    szkola_oddzialu = np.array([od.szkola_id for od in oddzialy])
    szkoly = sorted(set(szkola_oddzialu))
    indeksy_szkoly = {s: np.flatnonzero(szkola_oddzialu == s) for s in szkoly}
    poczatek, okno = datetime(2026, 5, 18, 8, 0), datetime(2026, 6, 12, 15, 0) - datetime(2026, 5, 18, 8, 0)

    ile = np.minimum(1 + rng.poisson(max(p.srednio_oddzialow_na_szkole - 1, 0), size=len(kandydaci)),
                     p.max_oddzialow_we_wniosku)
    wnioski = []
    for i, k in enumerate(kandydaci):
        najlepsze = {s: idx[np.argsort(-u[i, idx])][: ile[i]] for s, idx in indeksy_szkoly.items()}
        wybrane = sorted(najlepsze, key=lambda s: -u[i, najlepsze[s][0]])[: p.max_szkol]
        lista = tuple(oddzialy[j].id for s in wybrane for j in najlepsze[s])
        zlozono = poczatek + timedelta(seconds=int(rng.integers(int(okno.total_seconds()))))
        wnioski.append(Wniosek(kandydat_id=k.id, oddzialy=lista, zlozono=zlozono))
    return wnioski


# --- Całość ------------------------------------------------------------------


def wczytaj_premie(p: ParametryScenariusza) -> dict[str, float]:
    """Premie za popularność oddziałów z pliku kalibracji (E1-D41). Ostrzega, gdy plik policzono
    dla innych parametrów scenariusza niż p (premie wtedy nie odtwarzają VULCAN)."""
    dane = _plik_premii()
    biezace = {k: v for k, v in p.jako_slownik().items() if k not in K.PARAMETRY_BEZ_WPLYWU_NA_PREMIE}
    rozne = sorted(k for k in biezace if dane["parametry"].get(k) != biezace[k])
    if rozne:
        warnings.warn(f"premie popularności policzono dla innych parametrów ({', '.join(rozne)}); "
                      "przelicz: uv run python -m nabor.generator.kalibruj_popularnosc", stacklevel=3)
    return dane["premie"]


@cache
def _plik_premii() -> dict:
    return json.loads(K.PLIK_PREMII_POPULARNOSCI.read_text(encoding="utf-8"))


def generuj(p: ParametryScenariusza | None = None, premie: dict[str, float] | None = None) -> Nabor:
    """Generuje kompletny nabór: szkoły, oddziały, kandydatów i ich wnioski (runda główna, wersja 1).

    premie: jawne premie za popularność oddziałów (używa ich skrypt kalibracji); None = z pliku
    (tylko szkoly="rzeszow2026" i premia_popularnosci=True)."""
    p = p or ParametryScenariusza()
    rng = np.random.default_rng(p.seed)
    ukryte = _Ukryte()
    szkoly, oddzialy = _generuj_szkoly(p, rng, ukryte)
    if p.szkoly == "rzeszow2026" and p.premia_popularnosci:
        ukryte.premia_oddzialu = dict(premie if premie is not None else wczytaj_premie(p))
    liczba_kandydatow = round(p.kandydaci_na_miejsce * sum(od.pojemnosc for od in oddzialy))
    kandydaci, z, o = _generuj_kandydatow(liczba_kandydatow, rng, p)
    wnioski = _generuj_wnioski(p, rng, kandydaci, z, o, oddzialy, ukryte)
    return Nabor(
        szkoly=tuple(szkoly),
        oddzialy=tuple(oddzialy),
        kandydaci=tuple(kandydaci),
        wnioski=tuple(wnioski),
        parametry=ParametryNaboru(
            max_szkol=p.max_szkol, seed_losowania=p.seed if p.seed_losowania is None else p.seed_losowania
        ),
    )
