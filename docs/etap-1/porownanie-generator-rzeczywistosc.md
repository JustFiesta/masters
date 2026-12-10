# Porównanie: generator vs dane rzeczywiste

Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: `uv run python -m nabor.generator.porownanie --seedy 10`.

- Data: 2026-12-10; generator v0.3; scenariusz domyślny; seedy 0–9 (10 prób). Wartość generatora = średnia z prób (w nawiasie min–max).
- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).
- Liczby surowe: `data/porownania/generator-v0.3.json`.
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
| Generator | 0,36 | 1,8 | 3,33 | 5,79 | 9,46 | 12,92 | 26,26 |

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Wpisy we wnioskach na 1 miejsce | 6,07 | 6,01 (5,82–6,17) |
| Chętni na miejsce: liceum_ogolnoksztalcace | 8,86 | 8,48 (7,85–9,03) |
| Chętni na miejsce: technikum | 3,9 | 4,12 (3,63–4,46) |
| Chętni na miejsce: branzowa_szkola_i_stopnia | 1,63 | 1,35 (0,89–1,83) |
| 1. wybór vs udział miejsc: liceum_ogolnoksztalcace | — (brak w danych) | 67,1% (62,2–72,9) vs 46,6% (39,8–53,1) |
| 1. wybór vs udział miejsc: technikum | — (brak w danych) | 31,4% (26,3–35,7) vs 48,2% (43,0–53,1) |
| 1. wybór vs udział miejsc: branzowa_szkola_i_stopnia | — (brak w danych) | 1,5% (0,8–2,9) vs 5,2% (3,3–8,3) |

## 3. Kandydaci

| Wskaźnik | Rzeczywistość | Generator |
| --- | --- | --- |
| E8 jezyk_polski: średnia | Rzeszów 72,4 (kraj 65) | 72,46 (72,1–73,1) |
| E8 jezyk_polski: mediana | kraj 67 (Rzeszów: brak) | 76 |
| E8 matematyka: średnia | Rzeszów 65,6 (kraj 55) | 65,72 (65,1–66,4) |
| E8 matematyka: mediana | kraj 57 (Rzeszów: brak) | 72,1 (70–73) |
| E8 jezyk_obcy: średnia | Rzeszów 82,5 (kraj 73) | 82,56 (82–83,1) |
| E8 jezyk_obcy: mediana | kraj 85 (Rzeszów: brak) | 95 |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 53,3% (52,0–55,1) kandydatów |
| Olimpijczycy (laureaci/finaliści) | 2,1% zakwalifikowanych | — (olimpiady jeszcze nie generowane) |
| Zapełnienie miejsc | 84,5% | — (wymaga silnika przydziału) |

## Jak czytać i ograniczenia

- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.
- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).
- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po implementacji silnika — wtedy dopisać je do tego skryptu.
- Rozkład ocen ze świadectwa jest założeniem (E1-Z7, E1-Z8); od v0.3 generator kalibruje go na udział wyróżnień (E1-D28), więc ten wskaźnik nie jest już niezależnym sprawdzianem.
