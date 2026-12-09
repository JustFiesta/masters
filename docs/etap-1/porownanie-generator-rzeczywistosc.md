# Porównanie: generator vs dane rzeczywiste

Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: `uv run python -m nabor.generator.porownanie --seedy 10`.

- Data: 2026-12-09; generator v0.2; scenariusz domyślny; seedy 0–9 (10 prób). Wartość generatora = średnia z prób (w nawiasie min–max).
- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).
- Liczby surowe: `data/porownania/generator-v0.2.json`.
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
| Generator | 1,04 | 2,78 | 4,1 | 5,87 | 8,03 | 10,84 | 19,75 |

| Wskaźnik | VULCAN 2026 | Generator |
| --- | --- | --- |
| Wpisy we wnioskach na 1 miejsce | 6,07 | 5,32 (5,22–5,38) |
| 1. wybór vs udział miejsc: liceum_ogolnoksztalcace | — (brak w danych) | 52,9% (46,3–58,8) vs 46,6% (39,8–53,1) |
| 1. wybór vs udział miejsc: technikum | — (brak w danych) | 43,4% (37,9–48,7) vs 48,2% (43,0–53,1) |
| 1. wybór vs udział miejsc: branzowa_szkola_i_stopnia | — (brak w danych) | 3,8% (2,3–6,1) vs 5,2% (3,3–8,3) |

## 3. Kandydaci

| Wskaźnik | Rzeczywistość | Generator |
| --- | --- | --- |
| E8 jezyk_polski: średnia | Rzeszów 72,4 (kraj 65) | 72,46 (72,1–73,1) |
| E8 jezyk_polski: mediana | kraj 67 (Rzeszów: brak) | 76 |
| E8 matematyka: średnia | Rzeszów 65,6 (kraj 55) | 65,72 (65,1–66,4) |
| E8 matematyka: mediana | kraj 57 (Rzeszów: brak) | 72,1 (70–73) |
| E8 jezyk_obcy: średnia | Rzeszów 82,5 (kraj 73) | 82,56 (82–83,1) |
| E8 jezyk_obcy: mediana | kraj 85 (Rzeszów: brak) | 95 |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 20,6% (19,2–22,2) kandydatów |
| Olimpijczycy (laureaci/finaliści) | 2,1% zakwalifikowanych | — (olimpiady jeszcze nie generowane) |
| Zapełnienie miejsc | 84,5% | — (wymaga silnika przydziału) |

## Jak czytać i ograniczenia

- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.
- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).
- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po implementacji silnika — wtedy dopisać je do tego skryptu.
- Rozkład ocen ze świadectwa jest założeniem (E1-Z7); udział wyróżnień to jedyny dostępny pośredni sprawdzian.
