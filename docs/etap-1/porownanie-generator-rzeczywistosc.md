# Porównanie: generator vs dane rzeczywiste

Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: `uv run python -m nabor.generator.porownanie --seedy 10`.

- Data: 2026-12-10; generator v0.8; scenariusz domyślny; seedy 0–9 (10 prób). Wartość generatora = średnia z prób (w nawiasie min–max).
- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).
- Liczby surowe: `data/porownania/generator-v0.8.json`.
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
| Generator | 1,02 | 2,24 | 3,04 | 4,79 | 8,76 | 11,09 | 22,56 |

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Wpisy we wnioskach na 1 miejsce | 6,07 | 6,09 (6,02–6,19) |
| Chętni na miejsce: liceum_ogolnoksztalcace | 8,86 | 8,95 (8,67–9,18) |
| Chętni na miejsce: technikum | 3,9 | 3,84 (3,75–3,96) |
| Chętni na miejsce: branzowa_szkola_i_stopnia | 1,63 | 1,71 (1,57–1,99) |
| 1. wybór vs udział miejsc: liceum_ogolnoksztalcace | — (brak w danych) | 72,0% (71,2–72,9) vs 46,4% (46,4–46,4) |
| 1. wybór vs udział miejsc: technikum | — (brak w danych) | 25,7% (24,8–26,7) vs 47,9% (47,9–47,9) |
| 1. wybór vs udział miejsc: branzowa_szkola_i_stopnia | — (brak w danych) | 2,3% (1,9–2,5) vs 5,7% (5,7–5,7) |

## 3. Kandydaci

| Wskaźnik | Rzeczywistość | Generator |
| --- | --- | --- |
| E8 jezyk_polski: średnia | Rzeszów 72,4 (kraj 65) | 72,36 (72,1–72,7) |
| E8 jezyk_polski: mediana | kraj 67 (Rzeszów: brak) | 75,7 (73–76) |
| E8 matematyka: średnia | Rzeszów 65,6 (kraj 55) | 65,56 (64,9–66,3) |
| E8 matematyka: mediana | kraj 57 (Rzeszów: brak) | 72,1 (70–73) |
| E8 jezyk_obcy: średnia | Rzeszów 82,5 (kraj 73) | 82,48 (82,2–82,9) |
| E8 jezyk_obcy: mediana | kraj 85 (Rzeszów: brak) | 95 |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 53,0% (51,6–54,3) kandydatów |
| Oceny na świadectwie: udział 2 / 3 / 4 / 5 / 6 | brak danych (E1-Z7) | 1,2% (1,1–1,4) / 5,7% (5,5–5,9) / 20,6% (19,9–21,1) / 68,8% (68,2–69,5) / 3,6% (3,4–3,9) |
| Kandydaci z co najmniej jedną szóstką | brak danych | 22,5% (21,1–24,3) |
| Olimpijczycy / tytuły z pierwszeństwem (art. 132) | 2,1% zakwalifikowanych | 2,1% (2,1–2,1) kandydatów |
| Zwolnieni z E8 (dowolna podstawa) | — | 0,7% (0,6–0,9) kandydatów |
| Zapełnienie miejsc | 84,5% | — (wymaga silnika przydziału) |

**Oddział po oddziale (tryb wiernej kopii, E1-D40):** korelacja chętnych na miejsce w każdym z 111 oddziałów, generator vs VULCAN 2026 — Spearman 0,98 (0,975–0,989), Pearson 0,99 (0,987–0,996) (1 = ten sam porządek popularności).

## 4. Zróżnicowanie rankingów oddziałów (E1-D39)

Pary zestawów przedmiotów punktowanych w wygenerowanym naborze; **przybliżone punkty** (E8, oceny §4 z polskiego, matematyki i 2 pozycji z „max”, wyróżnienie, wolontariat; bez osiągnięć, pierwszeństwa i remisów) — do czasu modułu reguł. 1 = identyczne rankingi. Danych rzeczywistych do porównania brak.

| Wskaźnik | Generator |
| --- | --- |
| Liczba różnych zestawów | 24 |
| Spearman: min / mediana | 0,992 (0,992–0,993) / 0,997 (0,997–0,998) |
| Wspólna czołówka 30%: min / mediana | 96,0% (95,7–96,6) / 98,2% (97,9–98,6) |

## Jak czytać i ograniczenia

- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.
- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).
- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po implementacji silnika — wtedy dopisać je do tego skryptu.
- Rozkład ocen ze świadectwa jest założeniem (E1-Z7, E1-Z8); od v0.3 generator kalibruje go na udział wyróżnień (E1-D28), więc ten wskaźnik nie jest już niezależnym sprawdzianem.
