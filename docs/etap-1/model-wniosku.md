# Etap 1 — model wniosku

Opis modelu danych wniosku: preferencje kandydata, oddzielone od faktów o nim. Decyzje są w `docs/DECYZJE.md` (odesłania `E1-…`). Stan: 2026-12-09. Kod: `src/nabor/model/wniosek.py`.

## Zasada

Wniosek to osobny obiekt (E1-D15). Kandydat to fakty stałe w trakcie naboru (oceny, E8), a wniosek się zmienia: kandydat poprawia go w oknie zmian po wynikach E8 i składa nowy w postępowaniu uzupełniającym (E1-D18). Jeden kandydat może więc mieć kilka wniosków: po jednym na każdą wersję i rundę.

## Pola

| Pole | Typ | Podstawa | Do czego służy |
| --- | --- | --- | --- |
| `kandydat_id` | tekst | — | czyj to wniosek |
| `oddzialy` | uporządkowana lista id oddziałów | art. 150 ust. 1 pkt 5–6, art. 156 ust. 2 PO; praktyka Rzeszowa (wiele oddziałów w szkole) | wejście silnika przydziału; pierwsza pozycja = najbardziej preferowana (E1-D16) |
| `zlozono` | data i godzina | — (E1-D19) | moment złożenia tej wersji; obecnie nie wpływa na remisy (w Rzeszowie nie stosuje się kolejności zgłoszeń — E1-D20) |
| `runda` | główna / uzupełniająca | art. 161 PO | w której rundzie wniosek obowiązuje |
| `wersja` | liczba całkowita ≥ 1 | okno zmian (ZPKO1 lp. 10) | historia zmian; silnik w danej rundzie dostaje najwyższą wersję |

## Reguły (sprawdza walidacja, E1-D8)

- Oddziały jednej szkoły stoją obok siebie, bo przepisy porządkują **szkoły** (E1-D16); regułę można wyłączyć w scenariuszach „co by było, gdyby”.
- Liczba różnych szkół ≤ `max_szkol` (domyślnie 3, art. 156 ust. 1 PO); liczba oddziałów w szkole ≤ `max_oddzialow_w_szkole` (domyślnie bez limitu). Oba to parametry naboru, nie wniosku (E1-D17).
- Bez powtórzeń oddziałów; co najmniej jeden oddział.

## Przykład

```python
Wniosek("k1", ("s1-a", "s1-b", "s2-a", "s3-c"), zlozono=datetime(2026, 5, 20, 10, 15))            # 3 szkoły, 4 oddziały
Wniosek("k1", ("s2-a", "s1-a", "s1-b", "s3-c"), zlozono=datetime(2026, 7, 4, 18, 0), wersja=2)  # po wynikach E8: s2 na 1. miejscu
```

Ranga szkoły wynika z kolejności: w drugiej wersji s2 to 1. wybór, s1 — 2., s3 — 3.

## Czego nie ma we wniosku

- Dane osobowe z art. 150 ust. 1 pkt 1–4 (PESEL, adresy, dane rodziców) — nie wpływają na przydział.
- Strategia zmiany wniosku (np. po wynikach E8) — to zachowanie kandydata, które modeluje generator.
