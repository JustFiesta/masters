# Porównanie: generator vs dane rzeczywiste

Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: `uv run python -m nabor.generator.porownanie --seedy 10`.

- Data: 2026-12-10; generator v0.9; scenariusz domyślny; seedy 0–9 (10 prób). Wartość generatora = średnia z prób (w nawiasie min–max).
- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).
- Liczby surowe: `data/porownania/generator-v0.9.json`.
- Historia wszystkich porównań (także wcześniejszych wersji generatora): `porownania-historia.md`.

## 1. Struktura szkół

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Szkoły | 25 | 25 |
| Oddziały | 111 | 111 |
| Miejsca | 3972 | 3972 |
| Udział miejsc: liceum_ogolnoksztalcace | 46,4% | 46,4% (46,4–46,4) |
| Udział miejsc: technikum | 47,9% | 47,9% (47,9–47,9) |
| Udział miejsc: branzowa_szkola_i_stopnia | 5,7% | 5,7% (5,7–5,7) |

**Pojemność oddziału (kwantyle 0 / 10 / 25 / 50 / 75 / 90 / 100%)**

| | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN | 9 | 17 | 20 | 34 | 35 | 68 | 102 |
| Generator | 9 | 17 | 20 | 34 | 35 | 68 | 102 |

## 2. Popyt na oddziały

Chętni = kandydaci, którzy wpisali oddział na dowolnej pozycji wniosku.

| Chętni na miejsce | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN | 1,07 | 2,24 | 3,15 | 4,76 | 8,8 | 11,09 | 22,59 |
| Generator | 0,96 | 2,25 | 3,09 | 4,69 | 8,64 | 11,5 | 22,23 |

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Wpisy we wnioskach na 1 miejsce | 6,07 | 6,08 (6,05–6,11) |
| Chętni na miejsce: liceum_ogolnoksztalcace | 8,86 | 8,92 (8,83–9,09) |
| Chętni na miejsce: technikum | 3,9 | 3,85 (3,75–3,96) |
| Chętni na miejsce: branzowa_szkola_i_stopnia | 1,63 | 1,67 (1,54–1,91) |
| 1. wybór vs udział miejsc: liceum_ogolnoksztalcace | — (brak w danych) | 72,0% (70,7–73,3) vs 46,4% (46,4–46,4) |
| 1. wybór vs udział miejsc: technikum | — (brak w danych) | 25,8% (24,6–27,3) vs 47,9% (47,9–47,9) |
| 1. wybór vs udział miejsc: branzowa_szkola_i_stopnia | — (brak w danych) | 2,1% (1,9–2,4) vs 5,7% (5,7–5,7) |

## 3. Kandydaci

| Wskaźnik | Rzeczywistość | Generator |
| --- | --- | --- |
| E8 jezyk_polski: średnia | Rzeszów 72,4 (kraj 65) | 72,34 (72,1–72,7) |
| E8 jezyk_polski: mediana | kraj 67 (Rzeszów: brak) | 75,7 (73–76) |
| E8 matematyka: średnia | Rzeszów 65,6 (kraj 55) | 65,56 (65–66,2) |
| E8 matematyka: mediana | kraj 57 (Rzeszów: brak) | 72,1 (70–73) |
| E8 jezyk_obcy: średnia | Rzeszów 82,5 (kraj 73) | 82,5 (82,2–82,9) |
| E8 jezyk_obcy: mediana | kraj 85 (Rzeszów: brak) | 95 |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 54,6% (53,8–55,8) kandydatów |
| Oceny na świadectwie: udział 2 / 3 / 4 / 5 / 6 | brak danych (E1-Z7) | 1,6% (1,5–1,9) / 9,5% (9,2–9,9) / 19,8% (19,4–20,1) / 56,6% (56,1–57,1) / 12,5% (12,1–13,1) |
| Kandydaci z co najmniej jedną szóstką | brak danych | 47,1% (46,0–47,9) |
| Olimpijczycy / tytuły z pierwszeństwem (art. 132) | 2,1% zakwalifikowanych | 2,1% (2,1–2,1) kandydatów |
| Zwolnieni z E8 (dowolna podstawa) | — | 0,7% (0,6–0,8) kandydatów |
| Zapełnienie miejsc | 84,5% | — (wymaga silnika przydziału) |

**Oddział po oddziale (tryb wiernej kopii, E1-D40):** korelacja chętnych na miejsce w każdym z 111 oddziałów, generator vs VULCAN 2026 — Spearman 0,98 (0,967–0,989), Pearson 0,99 (0,987–0,996) (1 = ten sam porządek popularności).

**Przyjęci wg typu szkoły — PRZYBLIŻONY przydział (E1-D44):** generator: odroczona akceptacja na przybliżonych punktach (`przydzial_przyblizony.py`: bez osiągnięć, pierwszeństwa, remisów i rundy uzupełniającej) — miernik pomocniczy do czasu silnika; VULCAN: zakwalifikowani w oddziałach ogólnodostępnych.

| Typ szkoły | Wyróżnienia: VULCAN | generator | Średnie punkty: VULCAN | generator | Wypełnienie miejsc: VULCAN | generator |
| --- | --- | --- | --- | --- | --- | --- |
| liceum_ogolnoksztalcace | 88,8% | 84,3% (83,3–85,5) | 160,1 | 159,11 (158,5–160) | 89,4% | 99,0% (98,6–99,3) |
| technikum | 26,6% | 24,1% (22,5–25,4) | 116,4 | 117,6 (116,8–118,2) | 83,1% | 70,6% (69,0–72,2) |
| branzowa_szkola_i_stopnia | 0,0% | 0,6% (0,0–3,6) | 63,1 | 63,47 (55,6–67,8) | 57,1% | 34,7% (31,0–38,9) |

## 4. Zróżnicowanie rankingów oddziałów (E1-D39)

Pary zestawów przedmiotów punktowanych w wygenerowanym naborze; **przybliżone punkty** (E8, oceny §4 z polskiego, matematyki i 2 pozycji z „max”, wyróżnienie, wolontariat; bez osiągnięć, pierwszeństwa i remisów) — do czasu modułu reguł. 1 = identyczne rankingi. Danych rzeczywistych do porównania brak.

| Wskaźnik | Generator |
| --- | --- |
| Liczba różnych zestawów | 24 |
| Spearman: min / mediana | 0,991 (0,991–0,992) / 0,997 (0,997–0,998) |
| Wspólna czołówka 30%: min / mediana | 95,8% (95,2–96,6) / 98,0% (97,6–98,3) |

## Jak czytać i ograniczenia

- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.
- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).
- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po implementacji silnika — wtedy dopisać je do tego skryptu.
- Rozkład ocen ze świadectwa jest założeniem (E1-Z7, E1-Z8); od v0.3 generator kalibruje go na udział wyróżnień (E1-D28), więc ten wskaźnik nie jest już niezależnym sprawdzianem.
