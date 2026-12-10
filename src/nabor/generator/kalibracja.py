"""Stałe kalibracji generatora: jedno miejsce na liczby wzięte z danych lub przyjęte jako założenie.

Szkoły — dane rzeczywiste: moduł statystyk VULCAN dla Rzeszowa, rok 2026, tylko oddziały
ogólnodostępne z miejscami (data/zrodla/vulcan-rzeszow-stat-2024-2026.json; E1-D24).
Kandydaci — E8 ze skali centylowej CKE 2026 (E1-D27); reszta TYMCZASOWA (E1-Z7).
Opis i stan kalibracji: docs/etap-1/generator.md.
"""

from pathlib import Path

from nabor.model.katalogi import Przedmiot, TypSzkoly

# --- Szkoły: Rzeszów 2026, oddziały ogólnodostępne (E1-D24) -------------------

# Liczba oddziałów w każdej szkole danego typu (empirycznie, 25 szkół, 111 oddziałów).
ODDZIALY_NA_SZKOLE: dict[TypSzkoly, list[int]] = {
    TypSzkoly.LICEUM: [1, 1, 3, 5, 6, 7, 7, 7, 9],
    TypSzkoly.TECHNIKUM: [3, 3, 3, 4, 4, 5, 5, 5, 6, 6, 6, 7],
    TypSzkoly.BRANZOWA_I_STOPNIA: [1, 2, 2, 3],
}

# Pojemności oddziałów (wartość: liczba wystąpień). 17 = pół klasy (dwa zawody), 68 = grupa dwóch klas.
POJEMNOSCI: dict[TypSzkoly, dict[int, int]] = {
    TypSzkoly.LICEUM: {35: 7, 34: 27, 68: 5, 69: 4, 32: 1, 16: 2},
    TypSzkoly.TECHNIKUM: {17: 14, 34: 23, 15: 2, 68: 2, 20: 3, 51: 3, 86: 1, 102: 1, 85: 1, 70: 1,
                          35: 2, 56: 1, 14: 1, 9: 1, 12: 1},
    TypSzkoly.BRANZOWA_I_STOPNIA: {15: 2, 30: 2, 85: 1, 17: 3},
}

# Prestiż szkoły = średnia punktów przyjętych w szkole (skala 0–200), po jednej wartości na szkołę.
PRESTIZ: dict[TypSzkoly, list[float]] = {
    TypSzkoly.LICEUM: [83, 124, 134, 159, 161, 162, 164, 170, 175],
    TypSzkoly.TECHNIKUM: [93, 97, 100, 101, 103, 106, 108, 108, 110, 113, 141, 143],
    TypSzkoly.BRANZOWA_I_STOPNIA: [51, 64, 64, 67],
}

# Udział miejsc zajętych przez zakwalifikowanych w 2026: 3358 / 3972 ≈ 0,85.
# Liczba kandydatów w scenariuszu domyślnym = 0,9 × liczba miejsc (założenie, E1-Z7).
KANDYDACI_NA_MIEJSCE = 0.9

# Chętni na miejsce wg typu szkoły, VULCAN Rzeszów 2026 (oddziały ogólnodostępne): punkt odniesienia
# dla kalibracji modelu preferencji (E1-D30); używane w testach i porównaniach, nie w generowaniu.
CHETNI_NA_MIEJSCE_WG_TYPU_2026 = {"liceum_ogolnoksztalcace": 8.86, "technikum": 3.90, "branzowa_szkola_i_stopnia": 1.63}

# Szkoły, które dopisują kryteria ex-aequo spoza ustawy (portal naboru 2026: ok. 9 z 25 szkół).
UDZIAL_SZKOL_Z_KRYTERIAMI_PRAKTYKI = 0.35

# --- Profile oddziałów ---------------------------------------------------------
# Profile, przedmioty punktowane i orientację oddziałów generator bierze z rzeczywistych oddziałów
# VULCAN 2026 (src/nabor/generator/vulcan.py, E1-D38). Orientacja = wektor (ścisła, przyrodnicza,
# humanistyczna) uśredniony z rozszerzeń i przedmiotów punktowanych.

# Orientacja przedmiotów ze świadectwa (ta sama przestrzeń co profile).
ORIENTACJA_PRZEDMIOTU: dict[Przedmiot, tuple[float, float, float]] = {
    Przedmiot.MATEMATYKA: (1, 0, 0), Przedmiot.FIZYKA: (1, 0, 0), Przedmiot.INFORMATYKA: (1, 0, 0),
    Przedmiot.TECHNIKA: (0.6, 0, 0), Przedmiot.CHEMIA: (0.4, 0.6, 0), Przedmiot.BIOLOGIA: (0, 1, 0),
    Przedmiot.GEOGRAFIA: (0, 0.7, 0.3), Przedmiot.PRZYRODA: (0, 1, 0),
    Przedmiot.JEZYK_POLSKI: (0, 0, 1), Przedmiot.HISTORIA: (0, 0, 1), Przedmiot.WOS: (0, 0, 1),
    Przedmiot.JEZYK_OBCY: (0, 0, 0.6), Przedmiot.DRUGI_JEZYK_OBCY: (0, 0, 0.6),
    Przedmiot.MUZYKA: (0, 0, 0.3), Przedmiot.PLASTYKA: (0, 0, 0.3),
    Przedmiot.WYCHOWANIE_FIZYCZNE: (0, 0, 0), Przedmiot.EDB: (0, 0, 0),
}

# --- Kandydaci: E8 (E1-D27) i pozostałe TYMCZASOWE (E1-Z7) ------------------------

# Egzamin ósmoklasisty 2026 (E1-D27): kształt rozkładu = krajowa skala centylowa CKE (źródło
# pierwotne, data/zrodla/cke-e8-2026-centyle.json; język obcy = angielski), przesunięta do średnich
# Rzeszowa 2026 (dane WTÓRNE, Mapa Wyników CIE przez portale: 72,4 / 65,6 / 82,5).
ZRODLO_CENTYLI_E8 = Path(__file__).resolve().parents[3] / "data" / "zrodla" / "cke-e8-2026-centyle.json"
KLUCZ_CENTYLI_E8 = {"jezyk_polski": "jezyk_polski", "matematyka": "matematyka", "jezyk_obcy": "jezyk_angielski"}
E8_SREDNIA_DOCELOWA = {"jezyk_polski": 72.4, "matematyka": 65.6, "jezyk_obcy": 82.5}

# Rozkład ocen końcowych (2…6) — KSZTAŁT (założenie; brak danych empirycznych, E1-Z7, research 2026-12-10).
# Ocena 1 nie występuje na świadectwie ukończenia. Generator przesuwa kształt o δ tak, by udział świadectw
# z wyróżnieniem = UDZIAL_WYROZNIEN_DOCELOWY (E1-D28). Kształt = mieszanka dwóch skrajnych (E1-D43):
#   (1 − t)·ROZKLAD_OCEN_SZEROKI + t·ROZKLAD_OCEN_OSZCZEDNY, t = parametr oszczednosc_szostek.
# Po kalibracji: t = 0 → ok. 27% szóstek, 74% uczniów z ≥ 1 szóstką (v0.3–v0.7);
#                t = 1 → ok. 3–4% szóstek, ok. 20% uczniów z ≥ 1 szóstką.
ROZKLAD_OCEN_SZEROKI = {2: 0.05, 3: 0.20, 4: 0.35, 5: 0.30, 6: 0.10}
ROZKLAD_OCEN_OSZCZEDNY = {2: 0.11, 3: 0.29, 4: 0.30, 5: 0.29, 6: 0.01}  # E1-D48 (E1-D47: 10/27/30/32,5/0,5; E1-D46: 5/16/21/57,5/0,5; v0.8: 2/8/25/63/2)
OSZCZEDNOSC_SZOSTEK = 1.0  # domyślna wartość parametru scenariusza (decyzja autora, E1-D43)
ROZKLAD_OCEN = ROZKLAD_OCEN_SZEROKI  # zgodność wsteczna (nieużywane przez generator)

# Zgodność ocen ze zdolnością mierzoną egzaminem (E1-D44): oceny ze świadectwa (i zachowanie) zależą od
# r·z + √(1 − r²)·u, gdzie z — zdolność wspólna z E8, u — „łagodność oceniania” (szkoła, nauczyciel)
# niezależna od z. r = 1 → jak v0.8. Rozkład brzegowy ocen się nie zmienia (kalibracja wyróżnień bez zmian).
# Kalibracja: udział wyróżnień wśród przyjętych do techników ≈ 27% (VULCAN 2026) w przybliżonym przydziale.
ZGODNOSC_OCEN_Z_E8 = 0.8  # E1-D50 (E1-D46: 0,85; E1-D45: 0,7)

# Przesunięcie cechy ukrytej oceny wg przedmiotu (E1-Z12, założenie): przedmioty „łatwiej oceniane” wyżej,
# ścisłe niżej; pozostałe 0. W jednostkach odchylenia standardowego cechy.
PRZESUNIECIE_PRZEDMIOTU = {
    "wychowanie_fizyczne": 0.3, "plastyka": 0.3, "muzyka": 0.3, "technika": 0.3,
    "matematyka": -0.2, "fizyka": -0.2, "chemia": -0.2,
}

# Szóstki skupione w „łatwiejszych” przedmiotach (E1-Z14): te przedmioty mają WŁASNY kształt rozkładu
# (zamiast kształtu z oszczednosc_szostek i przesunięcia z PRZESUNIECIE_PRZEDMIOTU); δ wspólne.
# None = wyłączone (jak przed E1-D47).
PRZEDMIOTY_LATWE = ("wychowanie_fizyczne", "plastyka", "muzyka", "technika")
ROZKLAD_OCEN_LATWE: dict[int, float] | None = {2: 0.03, 3: 0.08, 4: 0.21, 5: 0.60, 6: 0.08}  # E1-D50 (E1-D47: 2/6/17/60/15)
# Waga zdolności w cesze ocen z przedmiotów „łatwych” (E1-Z14): szóstki z nich dostają głównie zdolniejsi;
# None = jak pozostałe przedmioty (waga_zdolnosci_w_ocenach).
WAGA_Z_LATWE: float | None = 0.9  # E1-D47

# Świadectwo z wyróżnieniem (§19 rozp. o ocenianiu): średnia ocen ≥ 4,75 i zachowanie ≥ bardzo dobre.
PROG_SREDNIEJ_WYROZNIENIA = 4.75
MIN_ZACHOWANIE_WYROZNIENIA = 5
# Cel kalibracji (E1-Z8, E1-D49): VULCAN Rzeszów 2026 — 56,1% zakwalifikowanych ma wyróżnienie; generator
# przyjmuje 54% WSZYSTKICH kandydatów, co w przybliżonym przydziale daje ok. 56–57% wśród przyjętych.
UDZIAL_WYROZNIEN_DOCELOWY = 0.54  # E1-D49: wśród przyjętych ≈ 56% jak VULCAN (E1-D46: 0,56; v0.3–v0.9: 0,53)
# Waga zdolności z w cesze ukrytej ocen (domyślna wartość parametru scenariusza, E1-D39).
WAGA_ZDOLNOSCI_W_OCENACH = 0.85  # E1-D47 (v0.5–v0.9: 0,75)

# Premia za popularność oddziału (E1-D41): plik z wartościami α dla trybu wiernej kopii; przeliczanie:
# uv run python -m nabor.generator.kalibruj_popularnosc
PLIK_PREMII_POPULARNOSCI = Path(__file__).resolve().parents[3] / "data" / "kalibracja" / "atrakcyjnosc-oddzialow-2026.json"
# Parametry scenariusza, które nie wpływają na wybór oddziałów (pomijane przy sprawdzaniu zgodności pliku):
# ziarna, sam przełącznik, cechy kandydatów niewchodzące do preferencji, opcje trybu losowego.
PARAMETRY_BEZ_WPLYWU_NA_PREMIE = (
    "seed", "seed_losowania", "premia_popularnosci", "waga_zdolnosci_w_ocenach", "oszczednosc_szostek", "zgodnosc_ocen_z_e8", "udzial_tytulow_pierwszenstwa",
    "udzial_zwolnien_innych", "udzial_szkol_z_kryteriami_praktyki", "liczba_szkol",
)

# Stała próba do kalibracji δ (niezależna od seeda scenariusza — δ jest częścią modelu, nie losowania).
SEED_KALIBRACJI = 20261210
PROBA_KALIBRACJI = 20_000

# Rozkład ocen zachowania (1…6) — placeholder (E1-Z8): 80% co najmniej bardzo dobre.
ROZKLAD_ZACHOWANIA = {1: 0.005, 2: 0.015, 3: 0.05, 4: 0.13, 5: 0.37, 6: 0.43}
# Waga zdolności z w cesze ukrytej zachowania (wcześniej 0,4; podniesiona, E1-Z8).
WAGA_Z_ZACHOWANIA = 0.9  # E1-D50: średnia ≥ 4,75 → zachowanie ≥ bdb w ok. 99% (było 0,6: 93%)

# Tytuły dające pierwszeństwo (art. 132 PO, E1-D32): laureat/finalista olimpiady ogólnopolskiej albo
# laureat konkursu przedmiotowego kuratora. Udział łącznie: VULCAN Rzeszów 2026, „olimpijczycy” = 2,1%
# zakwalifikowanych (założenie: pole obejmuje oba rodzaje tytułów).
UDZIAL_TYTULOW_PIERWSZENSTWA = 0.021
# Podział (E1-Z9, szacunek z agent-outputs/research/2026-12-10-laureaci-olimpiady-kuratorium.md):
# konkursy kuratora ok. 90–95% tytułów (Podkarpacie 2025/26: 340 laureatów), olimpiady 5–10%.
UDZIAL_OLIMPIAD_W_TYTULACH = 0.10           # reszta: laureaci konkursów przedmiotowych kuratora
UDZIAL_LAUREATOW_W_OLIMPIADACH = 0.4        # reszta: finaliści (założenie, brak danych)
# Dziedziny tytułów (waga bazowa; wybór dodatkowo zależy od orientacji kandydata). Udział dziedzin E8
# (polski, matematyka, język obcy) wychodzi ok. 1/3 — zgodnie z szacunkiem 25–40% z researchu.
DZIEDZINY_TYTULOW = {
    Przedmiot.JEZYK_POLSKI: 1.0, Przedmiot.MATEMATYKA: 1.0, Przedmiot.JEZYK_OBCY: 1.0,
    Przedmiot.HISTORIA: 1.0, Przedmiot.GEOGRAFIA: 1.0, Przedmiot.BIOLOGIA: 1.0,
    Przedmiot.CHEMIA: 1.0, Przedmiot.FIZYKA: 1.0, Przedmiot.INFORMATYKA: 0.5, Przedmiot.WOS: 0.5,
}
# Zwolnienia z E8 z innych przyczyn (E1-D33): domyślnie brak; połowa z całego egzaminu (art. 44zw),
# połowa z jednego przedmiotu (art. 44zz).
UDZIAL_ZWOLNIEN_INNYCH = 0.0

# Osiągnięcia, wolontariat, kryteria remisowe — placeholder.
P_OSIAGNIECIE_SREDNIO = 0.15
P_WOLONTARIAT = 0.30
P_KRYTERIA_REMISOWE = {
    "problemy_zdrowotne": 0.02,
    "wielodzietnosc": 0.15,
    "niepelnosprawnosc_kandydata": 0.02,
    "niepelnosprawnosc_rodzica": 0.03,
    "niepelnosprawnosc_obojga_rodzicow": 0.005,
    "niepelnosprawnosc_rodzenstwa": 0.02,
    "samotne_wychowywanie": 0.08,
    "piecza_zastepcza": 0.01,
}

IMIONA = ["Anna", "Maria", "Zofia", "Julia", "Maja", "Lena", "Jan", "Jakub", "Antoni", "Filip",
          "Szymon", "Kacper", "Natalia", "Oliwia", "Mikołaj", "Wojciech"]
NAZWISKA = ["Nowak", "Wójcik", "Kowalczyk", "Woźniak", "Mazur", "Krawczyk", "Kaczmarek", "Zając",
            "Król", "Wieczorek", "Pawlak", "Michalak", "Sikora", "Baran", "Duda", "Pietrzak"]
