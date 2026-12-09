# Etap 1 — kontener naboru

Opis kontenera `Nabor`: komplet danych jednego naboru przed przydziałem. Decyzje są w `docs/DECYZJE.md` (odesłania `E1-…`). Stan: 2026-12-09. Kod: `src/nabor/model/nabor.py`.

## Po co (E1-D21)

- **Jedno wejście dla różnych silników.** Każdy silnik (np. DA, TTC) dostaje ten sam obiekt, więc wyniki są porównywalne.
- **Jedno wyjście generatora.** Generator tworzy `Nabor` z parametrów scenariusza.
- **Jedno miejsce na komplet danych.** Zapis i odczyt z pliku, walidacja powiązań między modelami.
- **Standaryzacja.** Wspólny format danych dla wszystkich modułów i podstawa kontraktu dane–silnik (E1-D1).

```
parametry scenariusza ──► [generator] ──► Nabor ──► [silnik] ──► Przydział ──► [metryki]
```

`Nabor` to stan **przed** przydziałem — to, co system ma w bazie w dniu kwalifikacji. Wynik silnika (kto do którego oddziału, listy, progi) to osobny model `Przydzial`, jeszcze nie zaprojektowany.

## Pola

| Pole | Typ | Do czego służy |
| --- | --- | --- |
| `szkoly` | lista `Szkola` | `model-szkoly.md` |
| `oddzialy` | lista `Oddzial` | `model-szkoly.md` |
| `kandydaci` | lista `Kandydat` | `model-kandydata.md` |
| `wnioski` | lista `Wniosek` — wszystkie wersje we wszystkich rundach | `model-wniosku.md`; E1-D18 |
| `parametry` | `ParametryNaboru` | parametry spoza modeli (niżej) |

Metoda `obowiazujace_wnioski(runda)` zwraca dla każdego kandydata wniosek z danej rundy o najwyższej wersji.

## Parametry naboru

| Parametr | Domyślnie | Podstawa |
| --- | --- | --- |
| `max_szkol` | 3 | art. 156 ust. 1 PO; E1-D17 |
| `max_oddzialow_w_szkole` | bez limitu | praktyka Rzeszowa; 1 = brzmienie art. 150 ust. 1 pkt 6 PO; E1-D17 |
| `seed_losowania` | 0 | losowanie po wyczerpaniu kryteriów ex-aequo (E1-O7); wspólne dla wszystkich silników |

## Reguły spójności (sprawdza walidacja, E1-D8; pełna lista kodów: `walidacja.md`)

- `szkola_id` każdego oddziału istnieje; id szkół, oddziałów i kandydatów są unikalne.
- Każdy wniosek wskazuje istniejącego kandydata i istniejące oddziały.
- Każdy kandydat ma wniosek w rundzie głównej.
- Wnioski mieszczą się w limitach `max_szkol` i `max_oddzialow_w_szkole`.
