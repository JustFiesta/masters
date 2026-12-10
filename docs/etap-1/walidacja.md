# Etap 1 — walidacja modeli i testy

Opis reguł walidacji danych naboru i sposobu uruchamiania testów. Decyzja: E1-D8 w `docs/DECYZJE.md`. Stan: 2026-12-10. Kod: `src/nabor/model/walidacja.py`, testy: `tests/`.

## Dwa poziomy (E1-D8)

- **Fizyczna — w konstruktorach.** Obiektu z niemożliwą wartością nie da się utworzyć (`ValueError`).
- **Prawna i powiązań — `waliduj(nabor)`.** Zwraca listę błędów `Blad(kod, obiekt, opis)`; pusta lista = poprawny nabór. Nie przerywa, więc pokazuje wszystkie usterki naraz.

## Reguły fizyczne (konstruktory)

| Model | Reguła |
| --- | --- |
| `Kandydat` | wynik E8 to liczba całkowita 0–100 |
| `Oddzial` | pojemność > 0; dokładnie 2 niepuste pozycje punktowane |
| `Wniosek` | wersja ≥ 1 |
| `ParametryNaboru` | `max_szkol` ≥ 1; `max_oddzialow_w_szkole` ≥ 1 albo brak limitu |

## Reguły prawne i powiązań (`waliduj`)

| Kod | Reguła | Podstawa |
| --- | --- | --- |
| `K_OCENY_NIEPELNE` | kandydat ma oceny (lub „zwolniony”) ze wszystkich 17 obowiązkowych zajęć | E1-D3 |
| `K_E8_BRAK_BEZ_ZWOLNIENIA` | brak wyniku E8 z przedmiotu tylko przy zwolnieniu | §8 rozp. 464; art. 44zw–44zz uso |
| `K_E8_WYNIK_I_ZWOLNIENIE` | nie ma jednocześnie wyniku i zwolnienia z tego samego przedmiotu | j.w. |
| `K_ZWOLNIENIE_PRZEDMIOT` | zwolnienie z całego egzaminu bez przedmiotu; pozostałe z przedmiotem | j.w. |
| `K_ZWOLNIENIE_BEZ_TYTULU` | zwolnienie z art. 44zx wymaga tytułu z tego przedmiotu (laureat/finalista olimpiady albo laureat konkursu przedmiotowego kuratora) | art. 44zx uso; E1-D4 |
| `K_44J_BRAK_CELUJACEJ` | laureat konkursu przedmiotowego kuratora (woj./ponadwoj.) oraz laureat/finalista olimpiady ogólnopolskiej ma ocenę celującą z przedmiotu tytułu | art. 44j uso; E1-D35 |
| `K_OSIAGNIECIE_NIESPOJNE` | olimpiada: szczebel krajowy, laureat/finalista, z dziedziną; konkurs kuratora: wojewódzki albo ponadwojewódzki | rozp. 464 §6; art. 132 PO |
| `O_PRZEDMIOTY` | 2 pozycje punktowane, rozłączne, bez powtórzeń, bez polskiego i matematyki (pozycja może mieć kilka przedmiotów — „max”) | art. 134 ust. 2 pkt 2 PO; E1-D38 |
| `O_KRYTERIUM` | przedmiot podaje się tylko w kryterium „ocena z przedmiotu” | E1-D20 |
| `O_KRYTERIUM_DUPLIKAT` | kryterium ex-aequo nie powtarza się | E1-D20 |
| `N_ID_DUPLIKAT` | unikalne id szkół, oddziałów, kandydatów | E1-D10 |
| `N_BRAK_SZKOLY` | oddział wskazuje istniejącą szkołę | E1-D10 |
| `N_WNIOSEK_BRAK_KANDYDATA` | wniosek wskazuje istniejącego kandydata | E1-D15 |
| `N_WNIOSEK_BRAK_ODDZIALU` | wniosek wskazuje istniejące oddziały | E1-D15 |
| `N_WNIOSEK_DUPLIKAT_WERSJI` | jeden wniosek na kandydata, rundę i wersję | E1-D18 |
| `N_KANDYDAT_BEZ_WNIOSKU` | każdy kandydat ma wniosek w rundzie głównej | E1-D21 |
| `W_PUSTY` | wniosek ma co najmniej jeden oddział | — |
| `W_POWTORZENIE` | oddział nie powtarza się we wniosku | — |
| `W_LIMIT_SZKOL` | liczba szkół ≤ `max_szkol` | art. 156 ust. 1 PO; E1-D17 |
| `W_LIMIT_ODDZIALOW` | liczba oddziałów w szkole ≤ `max_oddzialow_w_szkole` | E1-D17 |
| `W_SZKOLY_NIECIAGLE` | oddziały jednej szkoły stoją obok siebie; wyłączalne: `waliduj(nabor, wymagaj_ciaglosci_szkol=False)` | art. 150 ust. 1 pkt 5, art. 156 ust. 2 PO; E1-D16 |

## Testy

Uruchomienie: `uv run pytest` (z katalogu głównego repo). Stan 2026-12-09: **50 testów, wszystkie przechodzą.**

- `tests/conftest.py` — budowniczowie małych danych: poprawny kandydat, oddział, wniosek i nabór (4 szkoły × 2 oddziały, 2 kandydatów).
- `tests/test_modele.py` — reguły fizyczne (w tym wartości graniczne 0 i 100), niezmienność obiektów, `replace()`, wybór obowiązującego wniosku (najwyższa wersja, właściwa runda).
- `tests/test_walidacja.py` — dla każdej reguły: poprawne dane → 0 błędów; jedna celowa usterka → dokładnie jej kod.
