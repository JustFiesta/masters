# Porównanie: generator vs dane rzeczywiste

Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: `uv run python -m nabor.generator.porownanie --seedy 10`.

- Data: 2026-12-10; generator v0.5; scenariusz domyślny; seedy 0–9 (10 prób). Wartość generatora = średnia z prób (w nawiasie min–max).
- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).
- Liczby surowe: `data/porownania/generator-v0.5.json`.
- Historia wszystkich porównań (także wcześniejszych wersji generatora): `porownania-historia.md`.

## 1. Struktura szkół

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Szkoły | 25 | 25 |
| Oddziały | 111 | 111,8 (103–118) |
| Miejsca | 3972 | 4064,7 (3831–4345) |
| Udział miejsc: liceum_ogolnoksztalcace | 46,4% | 43,6% (35,8–51,6) |
| Udział miejsc: technikum | 47,9% | 49,2% (43,9–54,8) |
| Udział miejsc: branzowa_szkola_i_stopnia | 5,7% | 7,1% (4,5–11,1) |

**Pojemność oddziału (kwantyle 0 / 10 / 25 / 50 / 75 / 90 / 100%)**

| | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN | 9 | 17 | 20 | 34 | 35 | 68 | 102 |
| Generator | 10,1 | 16,97 | 25,2 | 34 | 36,3 | 67,02 | 98,8 |

## 2. Popyt na oddziały

Chętni = kandydaci, którzy wpisali oddział na dowolnej pozycji wniosku.

| Chętni na miejsce | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN | 1,07 | 2,24 | 3,15 | 4,76 | 8,8 | 11,09 | 22,59 |
| Generator | 0,33 | 1,99 | 3,34 | 6,09 | 9,9 | 13,25 | 25,67 |

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Wpisy we wnioskach na 1 miejsce | 6,07 | 5,95 (5,74–6,13) |
| Chętni na miejsce: liceum_ogolnoksztalcace | 8,86 | 8,07 (6,8–8,85) |
| Chętni na miejsce: technikum | 3,9 | 4,78 (3,96–5,53) |
| Chętni na miejsce: branzowa_szkola_i_stopnia | 1,63 | 1,25 (0,84–1,71) |
| 1. wybór vs udział miejsc: liceum_ogolnoksztalcace | — (brak w danych) | 61,5% (54,0–69,8) vs 43,6% (35,8–51,6) |
| 1. wybór vs udział miejsc: technikum | — (brak w danych) | 36,8% (29,0–44,0) vs 49,2% (43,9–54,8) |
| 1. wybór vs udział miejsc: branzowa_szkola_i_stopnia | — (brak w danych) | 1,7% (1,1–2,9) vs 7,1% (4,5–11,1) |

## 3. Kandydaci

| Wskaźnik | Rzeczywistość | Generator |
| --- | --- | --- |
| E8 jezyk_polski: średnia | Rzeszów 72,4 (kraj 65) | 72,58 (72,2–73,2) |
| E8 jezyk_polski: mediana | kraj 67 (Rzeszów: brak) | 75,7 (73–76) |
| E8 matematyka: średnia | Rzeszów 65,6 (kraj 55) | 65,87 (65,4–66,7) |
| E8 matematyka: mediana | kraj 57 (Rzeszów: brak) | 72,1 (70–73) |
| E8 jezyk_obcy: średnia | Rzeszów 82,5 (kraj 73) | 82,58 (82,2–82,9) |
| E8 jezyk_obcy: mediana | kraj 85 (Rzeszów: brak) | 95 |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 53,4% (52,4–54,5) kandydatów |
| Olimpijczycy / tytuły z pierwszeństwem (art. 132) | 2,1% zakwalifikowanych | 2,1% (2,1–2,1) kandydatów |
| Zwolnieni z E8 (dowolna podstawa) | — | 0,7% (0,4–0,9) kandydatów |
| Zapełnienie miejsc | 84,5% | — (wymaga silnika przydziału) |

## 4. Zróżnicowanie rankingów oddziałów (E1-D39)

Pary zestawów przedmiotów punktowanych w wygenerowanym naborze; **przybliżone punkty** (E8, oceny §4 z polskiego, matematyki i 2 pozycji z „max”, wyróżnienie, wolontariat; bez osiągnięć, pierwszeństwa i remisów) — do czasu modułu reguł. 1 = identyczne rankingi. Danych rzeczywistych do porównania brak.

| Wskaźnik | Generator |
| --- | --- |
| Liczba różnych zestawów | 21,5 (19–24) |
| Spearman: min / mediana | 0,991 (0,990–0,992) / 0,997 (0,996–0,997) |
| Wspólna czołówka 30%: min / mediana | 94,3% (93,4–95,1) / 96,8% (96,5–97,1) |

## Jak czytać i ograniczenia

- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.
- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).
- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po implementacji silnika — wtedy dopisać je do tego skryptu.
- Rozkład ocen ze świadectwa jest założeniem (E1-Z7, E1-Z8); od v0.3 generator kalibruje go na udział wyróżnień (E1-D28), więc ten wskaźnik nie jest już niezależnym sprawdzianem.
