# Porównanie: generator vs dane rzeczywiste

Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: `uv run python -m nabor.generator.porownanie --seedy 10`.

- Data: 2026-12-10; generator v0.4; scenariusz domyślny; seedy 0–9 (10 prób). Wartość generatora = średnia z prób (w nawiasie min–max).
- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).
- Liczby surowe: `data/porownania/generator-v0.4.json`.
- Historia wszystkich porównań (także wcześniejszych wersji generatora): `porownania-historia.md`.

## 1. Struktura szkół

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Szkoły | 25 | 25 |
| Oddziały | 111 | 114,3 (106–127) |
| Miejsca | 3972 | 4037,5 (3727–4490) |
| Udział miejsc: liceum_ogolnoksztalcace | 46,4% | 46,6% (39,8–53,1) |
| Udział miejsc: technikum | 47,9% | 48,2% (43,0–53,1) |
| Udział miejsc: branzowa_szkola_i_stopnia | 5,7% | 5,2% (3,3–8,3) |

**Pojemność oddziału (kwantyle 0 / 10 / 25 / 50 / 75 / 90 / 100%)**

| | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN | 9 | 17 | 20 | 34 | 35 | 68 | 102 |
| Generator | 9,8 | 16,58 | 21,25 | 34 | 34,58 | 68,03 | 93,9 |

## 2. Popyt na oddziały

Chętni = kandydaci, którzy wpisali oddział na dowolnej pozycji wniosku.

| Chętni na miejsce | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN | 1,07 | 2,24 | 3,15 | 4,76 | 8,8 | 11,09 | 22,59 |
| Generator | 0,4 | 1,83 | 3,31 | 5,8 | 9,4 | 12,95 | 26,11 |

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Wpisy we wnioskach na 1 miejsce | 6,07 | 6 (5,72–6,1) |
| Chętni na miejsce: liceum_ogolnoksztalcace | 8,86 | 8,46 (7,81–9,12) |
| Chętni na miejsce: technikum | 3,9 | 4,13 (3,7–4,44) |
| Chętni na miejsce: branzowa_szkola_i_stopnia | 1,63 | 1,33 (1,1–1,74) |
| 1. wybór vs udział miejsc: liceum_ogolnoksztalcace | — (brak w danych) | 67,3% (62,9–72,5) vs 46,6% (39,8–53,1) |
| 1. wybór vs udział miejsc: technikum | — (brak w danych) | 31,2% (26,6–35,2) vs 48,2% (43,0–53,1) |
| 1. wybór vs udział miejsc: branzowa_szkola_i_stopnia | — (brak w danych) | 1,5% (0,9–2,8) vs 5,2% (3,3–8,3) |

## 3. Kandydaci

| Wskaźnik | Rzeczywistość | Generator |
| --- | --- | --- |
| E8 jezyk_polski: średnia | Rzeszów 72,4 (kraj 65) | 72,42 (72–73,1) |
| E8 jezyk_polski: mediana | kraj 67 (Rzeszów: brak) | 76 |
| E8 matematyka: średnia | Rzeszów 65,6 (kraj 55) | 65,67 (65–66,3) |
| E8 matematyka: mediana | kraj 57 (Rzeszów: brak) | 71,8 (70–73) |
| E8 jezyk_obcy: średnia | Rzeszów 82,5 (kraj 73) | 82,54 (82–83,1) |
| E8 jezyk_obcy: mediana | kraj 85 (Rzeszów: brak) | 95 |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 53,3% (52,0–55,1) kandydatów |
| Olimpijczycy / tytuły z pierwszeństwem (art. 132) | 2,1% zakwalifikowanych | 2,1% (2,1–2,1) kandydatów |
| Zwolnieni z E8 (dowolna podstawa) | — | 0,7% (0,5–0,9) kandydatów |
| Zapełnienie miejsc | 84,5% | — (wymaga silnika przydziału) |

## Jak czytać i ograniczenia

- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.
- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).
- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po implementacji silnika — wtedy dopisać je do tego skryptu.
- Rozkład ocen ze świadectwa jest założeniem (E1-Z7, E1-Z8); od v0.3 generator kalibruje go na udział wyróżnień (E1-D28), więc ten wskaźnik nie jest już niezależnym sprawdzianem.
