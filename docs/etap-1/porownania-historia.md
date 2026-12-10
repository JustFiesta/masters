# Historia porównań: generator vs dane rzeczywiste

Dokument ręczny, uzupełniany przy każdym porównaniu: co porównano, z czym, jaki wynik i co z tego wynikło. Aktualny stan liczony automatycznie: [`porownanie-generator-rzeczywistosc.md`](porownanie-generator-rzeczywistosc.md) (`uv run python -m nabor.generator.porownanie`). Opis generatora: [`generator.md`](generator.md).

Źródła rzeczywiste:

- **VULCAN** — moduł statystyk Rzeszowa (`rzeszow-stat.edu.com.pl`), rok 2026, oddziały ogólnodostępne z miejscami: 25 szkół, 111 oddziałów, 3972 miejsca (filtr: `generator.md`, „Jak wybrano szkoły do kalibracji”). Plik: `data/zrodla/vulcan-rzeszow-stat-2024-2026.json`.
- **CKE** — „Skale centylowe wyników” i „Rozkłady wyników i parametry statystyczne”, E8 2026, kraj (PDF + wyciąg `cke-e8-2026-centyle.json` w `data/zrodla/`).
- **Średnie E8 Rzeszowa** — dane wtórne (Mapa Wyników CIE przez portale): polski 72,4, matematyka 65,6, angielski 82,5.

Semantyka pól VULCAN nie jest udokumentowana (np. czy „chętni” obejmują kandydatów spoza Rzeszowa) — wszystkie porównania z VULCAN są orientacyjne.

---

## 2026-12-09

### P1. Struktura szkół w Rzeszowie (dane do kalibracji)

Analiza VULCAN przed budową generatora; z niej pochodzą stałe w `kalibracja.py` (E1-D24).

| Wielkość (2026, ogólnodostępne) | Liceum | Technikum | Branżowa |
| --- | --- | --- | --- |
| Szkoły | 9 | 12 | 4 |
| Oddziały na szkołę | 1, 1, 3, 5, 6, 7, 7, 7, 9 | 3–7 | 1, 2, 2, 3 |
| Średnia punktów przyjętych w szkole (prestiż) | 83–175 | 93–143 | 51–67 |

Całość: pojemność oddziału — mediana 34 (17 = pół klasy, 68 = dwie klasy), zakres 9–102; chętni na miejsce — mediana 4,8, zakres 1,1–22,6; zapełnienie miejsc 84,5% (3358 / 3972); tylko 3 oddziały na 111 zapełnione w 100%. Dla porównania 2025: 103 oddziały, 3659 miejsc, chętni na miejsce — mediana 4,9.

Wniosek: popularność szkół jest bardzo zróżnicowana, a prestiż (średnia przyjętych) silnie zależy od typu szkoły — oba muszą być w generatorze.

### P2. Popyt wg typu szkoły — generator v0.1, pierwszy model preferencji (BŁĄD)

Model: u = prestiż − |prestiż − z| + profil + szum (wagi 1). Seed 1: 3777 miejsc, 3399 kandydatów.

| Typ | Miejsca | 1. wybór | 1. wybór / miejsca |
| --- | --- | --- | --- |
| Liceum | 1756 (46%) | 2729 (80%) | 1,55 |
| Technikum | 1886 (50%) | 662 (19%) | 0,35 |
| Branżowa | 135 (4%) | 8 (0,2%) | 0,06 |

Profile (1. wybór / miejsce): biol-chem 2,83, mat-inf 1,75, mat-fiz 1,49 … mechanik pojazdów 0,04, kucharz 0,07.

Diagnoza: przy równych wagach człon `prestiż − |prestiż − z|` jest stały dla wszystkich szkół powyżej poziomu ucznia — słaby uczeń jest obojętny między szkołą słabą a elitarną i decyduje szum. **Skutek: poprawa modelu (E1-D26)** — prestiż na skali miejsc (kwantyl ważony pojemnością), kara kwadratowa (prestiż − z)², premia za prestiż 0,3.

### P3. Popyt wg typu szkoły — po poprawce (v0.1, seed 1)

| Wariant | Liceum (1756 miejsc) | Technikum (1886) | Branżowa (135) |
| --- | --- | --- | --- |
| domyślny (prestiż 0,3, poziom 1, profil 1) | 1767 | 1553 | 79 |
| `waga_prestizu=0.6` | 1958 | 1378 | 63 |
| `waga_poziomu=0.5` | 1943 | 1394 | 62 |

Profile (domyślny): biol-chem 1,61 (najbardziej oblegany), hum-wos 1,03, mat-inf 1,08, mat-fiz 1,02, technik weterynarii 1,38, technik logistyk 0,47, branżowe 0,53–0,67. Pierwsze wybory na miejsce w oddziale (kwantyle 0/25/50/75/90/100%): 0,17 / 0,62 / 0,94 / 1,29 / 1,76 / 3,44.

Wniosek: popyt rozkłada się proporcjonalnie do miejsc, żaden kierunek nie dominuje; parametry wag przesuwają popyt w przewidywalnym kierunku. Utrwalone testem `test_popyt_nie_skupia_sie_na_jednym_typie_szkoly`.

### P4. Chętni na miejsce w oddziale — generator vs VULCAN (v0.1, seed 0)

Chętni = kandydaci, którzy wpisali oddział na dowolnej pozycji.

| Kwantyl | 0% | 10% | 25% | 50% | 75% | 90% | 100% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN 2026 | 1,1 | 2,2 | 3,1 | 4,8 | 8,8 | 11,1 | 22,6 |
| Generator | 0,8 | 3,0 | 4,1 | 6,1 | 8,0 | 9,9 | 23,2 |

Wpisy we wnioskach na 1 miejsce: VULCAN 6,1 (24 122 / 3972), generator 5,3 (20 885 / 3916).

Wniosek: rozrzut popularności zbliżony. Generator ma węższy środek rozkładu i mniej wpisów na miejsce — prawdopodobnie realni kandydaci wpisują więcej oddziałów niż nasze maks. 2 na szkołę. Popularność **nie jest parametrem** — wynika z modelu preferencji.

### P5. Wyniki E8 — rozkład normalny vs CKE (v0.1)

Rozkład normalny ze średnimi Rzeszowa i odchyleniami krajowymi, obcięty do 0–100 (seed 0):

| | Polski | Matematyka | Angielski |
| --- | --- | --- | --- |
| Generator: średnia / mediana | 71,5 / 72 | 63,8 / 65 | 77,8 / 82 |
| Generator: udział wyników 100% | 8% | 11% | 28% |
| CKE kraj: średnia / mediana / dominanta | 65 / 67 / 71 | 55 / 57 / 83 | 73 / 85 / 100 |

Wniosek: realne rozkłady są lewoskośne (mediana > średnia, angielski: dominanta 100), rozkład normalny tego nie oddaje i zaniża średnie przez obcięcie. **Skutek: transformacja kwantylowa ze skali centylowej CKE (E1-D27, v0.2).**

### P6. Wyniki E8 — transformacja kwantylowa (v0.2)

| | Polski | Matematyka | Angielski |
| --- | --- | --- | --- |
| CKE kraj: średnia / mediana / SD | 65 / 67 / 19 | 55 / 57 / 28 | 73 / 85 / 28 |
| Generator bez przesunięcia (δ = 0) | 63,4 / 67 / 19,9 | 53,1 / 53 / 27,8 | 71,7 / 84,5 / 28,9 |
| Średnia Rzeszowa (cel) | 72,4 | 65,6 | 82,5 |
| Generator, Rzeszów (seed 0): średnia / mediana / SD | 72,1 / 76 / 17,5 | 65,1 / 70 / 26,3 | 82,3 / 95 / 23,6 |
| Generator, Rzeszów: wyniki 90–100% | 14,5% | 25% | 59,2% |

Korelacje E8 między przedmiotami w generatorze: polski–matematyka 0,62, polski–angielski 0,66, matematyka–angielski 0,56 (CKE ich nie publikuje; w kraju 3,6% uczniów ma 90–100% ze wszystkich trzech przedmiotów — wskazuje silną dodatnią korelację).

Wniosek: bez przesunięcia generator odtwarza kraj z dokładnością 1–2 pkt proc. (centyle CKE są zaokrąglone do całości); przesunięcie δ ≈ 0,46–0,49 daje średnie Rzeszowa. Utrwalone testem `test_transformacja_kwantylowa_odtwarza_parametry_krajowe_cke`. Założenie: kształt rozkładu w Rzeszowie jak krajowy.

### P7. Zbiorcze porównanie v0.2 (10 seedów) — ROZBIEŻNOŚĆ: wyróżnienia

Pełne tabele: [`porownanie-generator-rzeczywistosc.md`](porownanie-generator-rzeczywistosc.md), liczby: `data/porownania/generator-v0.2.json`. Najważniejsze (generator = średnia z seedów 0–9):

| Wskaźnik | VULCAN / rzeczywistość | Generator |
| --- | --- | --- |
| Oddziały / miejsca | 111 / 3972 | 114 / 4038 |
| Udział miejsc LO / T / BS | 46,4 / 47,9 / 5,7% | 46,6 / 48,2 / 5,2% |
| Pojemność: mediana, 90% | 34, 68 | 34, 68 |
| Chętni na miejsce: mediana (zakres) | 4,76 (1,07–22,59) | 5,87 (1,04–19,75) |
| Wpisy na miejsce | 6,07 | 5,32 |
| **Świadectwa z wyróżnieniem** | **56,1% zakwalifikowanych** | **20,6% kandydatów** |
| Olimpijczycy | 2,1% zakwalifikowanych | — (nie generowane) |

Wniosek: struktura szkół i popyt zgodne; **udział wyróżnień wyraźnie zaniżony** — założony rozkład ocen (E1-Z7: 2/3/4/5/6 = 5/20/35/30/10%) jest prawdopodobnie za niski dla Rzeszowa. Zastrzeżenie: VULCAN liczy wyróżnienia wśród zakwalifikowanych (lepsza część kandydatów), generator wśród wszystkich; nie wiadomo, ilu kandydatów nie zakwalifikowano. Do decyzji: skalibrować rozkład ocen na ten wskaźnik (pozycja w „Do dodania” w `generator.md`).

---

## 2026-12-10

### P8. Kalibracja v0.3: wyróżnienia i popyt (10 seedów)

Zmiany od v0.2: oceny przesunięte automatycznie do 53% wyróżnień (E1-D28, E1-Z8; zachowanie 80% ≥ bardzo dobre); liczba oddziałów na szkołę we wniosku losowa, średnio 2,3 (E1-D30); `waga_prestizu` 0,3 → 1,2 (E1-D30). Pełne tabele: [`porownanie-generator-rzeczywistosc.md`](porownanie-generator-rzeczywistosc.md), liczby: `data/porownania/generator-v0.3.json`.

| Wskaźnik | VULCAN / rzeczywistość | v0.2 | v0.3 |
| --- | --- | --- | --- |
| Świadectwa z wyróżnieniem | 56,1% zakwalifikowanych | 20,6% kandydatów | 53,3% (52,0–55,1) kandydatów |
| Wpisy na miejsce | 6,07 | 5,32 | 6,01 |
| Chętni na miejsce: mediana | 4,76 | 5,87 | 5,79 |
| Chętni na miejsce: 10 / 25 / 75 / 90% | 2,24 / 3,15 / 8,8 / 11,09 | — | 1,8 / 3,33 / 9,46 / 12,92 |
| Chętni na miejsce: max | 22,59 | 19,75 | 26,26 |
| Chętni na miejsce: LO / T / BS | 8,86 / 3,9 / 1,63 | ok. 6,6 / 5,7 / 3,5 (seedy 0–2) | 8,48 / 4,12 / 1,35 |

Jak dobrano parametry (seedy 0–3, średnio 2,3 oddziału na szkołę; błąd = średni |log| stosunku kwantyli 10–90% do VULCAN):

| `waga_prestizu` | 0,3 | 0,8 | **1,2** | 1,5 |
| --- | --- | --- | --- | --- |
| błąd (szum 0,5) | 0,234 | 0,150 | **0,132** | 0,168 |

Sprawdzono też wspólny dla wszystkich kandydatów losowy składnik atrakcyjności oddziału: przy σ = 0,15 błąd spada nieznacznie (0,115), ale maksimum rośnie do ok. 36, a przy σ ≥ 0,3 do 39–70. Odrzucone (zbędny parametr). Sama liczba oddziałów na szkołę: 2 → 5,3 wpisu i mediana 5,9; 3 → 7,9 i 9,0, więc potrzebny był drugi parametr.

Wniosek: wpisy na miejsce, popyt według typów szkół i wyróżnienia są zgodne z VULCAN. Mediana chętnych na miejsce pozostaje ok. 1 wyżej niż w VULCAN, a dolny ogon (10%) jest niższy. Realny rozkład jest szerszy w środku niż wynika z modelu. Uwaga: skoro rozkład ocen jest kalibrowany na wyróżnienia, ten wskaźnik nie jest już niezależnym sprawdzianem. Obserwacja: 67% pierwszych wyborów trafia do LO, które mają 47% miejsc. Część kandydatów nie dostanie się do pierwszego wyboru; sprawdzić po implementacji silnika (zapełnienie BS w VULCAN: 57%).

### P9. Tytuły z pierwszeństwem i zwolnienia z E8 (v0.4, 10 seedów)

Zmiany od v0.3: 2,1% kandydatów z tytułem dającym pierwszeństwo (90% laureaci konkursów kuratora, 10% olimpiady; E1-D32, E1-Z9); zwolnienie z art. 44zx dla tytułów z przedmiotów E8 (E1-D34).

| Wskaźnik | VULCAN / rzeczywistość | v0.4 |
| --- | --- | --- |
| „Olimpijczycy” / tytuły z pierwszeństwem | 2,1% zakwalifikowanych | 2,1% kandydatów (z założenia, parametr) |
| Zwolnieni z E8 | brak danych | 0,7% (0,5–0,9) kandydatów |
| E8 średnie: polski / matematyka / angielski | 72,4 / 65,6 / 82,5 | 72,4 / 65,7 / 82,5 |
| Wyróżnienia | 56,1% zakwalifikowanych | 53,3% kandydatów (bez zmian) |

Punkt odniesienia z researchu (`agent-outputs/research/2026-12-10-laureaci-olimpiady-kuratorium.md`): Podkarpacie 2025/26 — 340 laureatów konkursów kuratora (źródło wtórne), przy ok. 20 tys. absolwentów SP (liczba niesprawdzona) ok. 1,7% — rząd wielkości zgodny z 2,1%, ale tego nie dowodzi. Semantyka pola `olympiansCount` w VULCAN nieznana.

Wniosek: udział tytułów odpowiada VULCAN z konstrukcji (parametr). Średnie E8 liczone tylko z wyników pisanych (zwolnieni pominięci, jak u CKE — założenie) nie zmieniły się. Właściwy sprawdzian pierwszeństwa będzie możliwy po implementacji silnika i modułu reguł.

Uzupełnienie P9 (po E1-D35, ocena celująca z art. 44j): wskaźniki bez zmian — wyróżnienia 53,3% (52,0–55,1), tytuły 2,1%. Posiadacze tytułów to kandydaci o najwyższej zdolności, więc ocena 6 z przedmiotu tytułu prawie nie zmienia udziału wyróżnień.

### P10. Rzeczywiste zestawy przedmiotów punktowanych i zróżnicowanie rankingów (v0.5)

Zmiany od v0.4: oddziały (profil, przedmioty punktowane, w tym „max(…)” i „język obcy — najwyższa ocena”) losowane z rzeczywistych oddziałów VULCAN 2026 (E1-D38); orientacja oddziału liczona z rozszerzeń i przedmiotów.

**Dane VULCAN 2026 (`scoredSubjects`, 111 oddziałów):** ok. 27 różnych zestawów 2 dodatkowych pozycji (33 z rozróżnieniem kolejności, 24 różne jako zbiory po zamianie nazw na model); 80 oddziałów punktuje „najwyższą ocenę z języka obcego”, 29 „język angielski”; 23 stosują `max(…)`. Ten sam profil (zestaw rozszerzeń) ma w różnych szkołach różne przedmioty.

**Kalibracja po zmianie (10 seedów):** wpisy na miejsce 5,95 (VULCAN 6,07); chętni na miejsce LO / T / BS 8,07 / 4,78 / 1,25 (VULCAN 8,86 / 3,9 / 1,63); mediana chętnych 6,09 (v0.4: 5,79; VULCAN 4,76); wyróżnienia 53,4%. Popyt nieco przesunął się do techników — do obserwacji, bez rekalibracji.

**Zróżnicowanie rankingów** — przybliżone punkty (E8 × 0,35/0,35/0,3; oceny wg §4: 6→18, 5→17, 4→14, 3→8, 2→2 za polski, matematykę i 2 pozycje z „max”; wyróżnienie +7; wolontariat +3; bez osiągnięć i pierwszeństwa), seed 0, wszystkie pary 24 rzeczywistych zestawów:

| Powiązanie ocen ze zdolnością | Spearman min / mediana | Wspólna czołówka 30% min / mediana |
| --- | --- | --- |
| 0,75 (generator) | 0,990 / 0,997 | 95% / 97% |
| 0,3 | 0,971 / 0,989 | 90% / 94% |
| 0 (oceny niezależne od zdolności) | 0,953 / 0,983 | 87% / 92% |

Dla porównania na profilach v0.4 (ręczna tabela, 9 zestawów): 0,990 / 0,996 i czołówka 95%.

Wniosek (eksploracyjny, na przybliżonych punktach): w granicach przepisów rankingi oddziałów w Rzeszowie są prawie wspólne — różnią się jedną pozycją z ocen (ok. 18 z 200 pkt), a E8, polski, matematyka i zwykle język są wspólne. **Hipoteza do omówienia z promotorem:** przypadki „słabszy dostał lepszą szkołę” wynikają raczej z pierwszeństwa laureatów, limitu 3 szkół i układania list, mechanizmu innego niż DA lub rundy uzupełniającej / potwierdzania woli niż ze zróżnicowania rankingów. Pomiar do powtórzenia po module reguł (dokładne punkty, osiągnięcia, pierwszeństwo, remisy).

### P11. Pokrętło A7: `waga_zdolnosci_w_ocenach` (v0.5, seedy 0–2)

Miernik `porownanie.zroznicowanie_rankingow` (E1-D39; te same przybliżone punkty co w P10, zestawy z wygenerowanego naboru). Odtworzenie: pętla po `ParametryScenariusza(seed=s, waga_zdolnosci_w_ocenach=w)` i `zroznicowanie_rankingow(generuj(...))`.

| `waga_zdolnosci_w_ocenach` | Spearman min / mediana | Czołówka 30% min / mediana | Wyróżnienia |
| --- | --- | --- | --- |
| 1,0 | 0,996 / 0,999 | 97,0% / 98,5% | 52,6% |
| **0,75 (domyślnie)** | 0,991 / 0,997 | 94,5% / 96,9% | 52,7% |
| 0,5 | 0,981 / 0,992 | 91,5% / 95,3% | 52,7% |
| 0,3 | 0,971 / 0,989 | 89,8% / 94,2% | 53,0% |
| 0 | 0,954 / 0,982 | 86,9% / 92,0% | 52,9% |

Raport domyślny (10 seedów): 21,5 zestawu, Spearman 0,991 / 0,997, czołówka 94,3% / 96,8%.

Wniosek: pokrętło działa w przewidywalnym kierunku i nie psuje kalibracji wyróżnień, ale zakres w granicach prawa jest wąski — rankingi zawsze bardzo podobne (por. hipoteza P10). Danych rzeczywistych o zróżnicowaniu rankingów brak; domyślna wartość 0,75 pozostaje założeniem.

### P12. Wierna kopia Rzeszowa 2026 (v0.6, 10 seedów)

Zmiany od v0.5: domyślnie 25 szkół / 111 oddziałów VULCAN 2026 1:1 (E1-D40): pojemności, profile, przedmioty punktowane, kryteria ex-aequo z portalu (E1-Z11), prestiż = średnia szkoły bez szumu. Losowani tylko kandydaci (3575) i wnioski. Parametry preferencji bez zmian (kalibrowane w trybie losowym, P8).

| Wskaźnik | VULCAN 2026 | v0.6 |
| --- | --- | --- |
| Szkoły / oddziały / miejsca | 25 / 111 / 3972 | 25 / 111 / 3972 (z konstrukcji) |
| Wpisy na miejsce | 6,07 | 6,07 (6,00–6,17) |
| Chętni na miejsce LO / T / BS | 8,86 / 3,9 / 1,63 | 8,78 / 4,03 / 1,15 |
| Chętni na miejsce w oddziale: kwantyle 0/10/25/50/75/90/100% | 1,07 / 2,24 / 3,15 / 4,76 / 8,8 / 11,09 / 22,59 | 0,37 / 1,84 / 3,17 / 5,81 / 9,44 / 12,5 / 40,23 |
| **Oddział po oddziale: korelacja chętnych na miejsce** | — | Spearman 0,72 (0,71–0,73), Pearson 0,47 |
| Wyróżnienia | 56,1% zakwalifikowanych | 53,2% kandydatów |
| Zróżnicowanie rankingów (Spearman min / mediana) | — | 0,990 / 0,997 |

Nowy wskaźnik (możliwy tylko w wiernej kopii): korelacja popularności każdego oddziału z VULCAN. Spearman 0,72 — model preferencji (prestiż szkoły, poziom, profil, szum) odtwarza porządek popularności oddziałów umiarkowanie dobrze; Pearson 0,47 zaniżają skrajne wartości (maksimum 40 chętnych na miejsce w małym oddziale wobec 22,6 w VULCAN).

Wniosek: tryb wiernej kopii zachowuje kalibrację zbiorczą (wpisy na miejsce, popyt LO / T); szkoły branżowe nieco zbyt mało popularne (1,15 vs 1,63), a pojedyncze małe oddziały zbyt oblegane. Możliwe usprawnienia (do decyzji): prestiż per oddział (autor wybrał per szkołę, E1-D40), kalibracja preferencji bezpośrednio na popularności oddziałów.

### P13. Premia za popularność oddziałów (v0.7, 10 seedów)

Zmiana od v0.6: stała α per oddział dodawana do użyteczności, dopasowana iteracyjnie do chętnych na miejsce w VULCAN 2026 (E1-D41; `data/kalibracja/atrakcyjnosc-oddzialow-2026.json`). Wcześniej sprawdzone warianty (seedy 0–2, skrypt jednorazowy): prestiż per oddział — Spearman 0,74; + wielkość grupy w decyzji (waga 0,5) — 0,80 (max 15,1, ale BS 0,99); premia α — 0,95 (w wersji próbnej).

| Wskaźnik | VULCAN 2026 | v0.6 | v0.7 |
| --- | --- | --- | --- |
| Chętni na miejsce: kwantyle 0/10/25/50/75/90/100% | 1,07 / 2,24 / 3,15 / 4,76 / 8,8 / 11,09 / 22,59 | 0,37 / 1,84 / 3,17 / 5,81 / 9,44 / 12,5 / 40,23 | 1,02 / 2,24 / 3,04 / 4,79 / 8,76 / 11,09 / 22,56 |
| Popularność oddział po oddziale: Spearman / Pearson | — | 0,72 / 0,47 | 0,98 / 0,99 |
| Chętni na miejsce LO / T / BS | 8,86 / 3,9 / 1,63 | 8,78 / 4,03 / 1,15 | 8,95 / 3,84 / 1,71 |
| Wpisy na miejsce | 6,07 | 6,07 | 6,09 |
| Wyróżnienia | 56,1% zakwal. | 53,2% | 53,2% |

Kalibracja (skrypt): ocena na seedach testowych 3–5 — Spearman 0,985, Pearson 0,992. α: od −0,96 do +1,47, średnio |α| 0,28.

Przy okazji (rozkład pojemności, `model-szkoly.md`): „oddział” VULCAN to grupa rekrutacyjna — 9–102 miejsc (mediana 34; 29 grup po 9–20 to części klas wielozawodowych, 20 grup po 51–102 to kilka klas). Maksimum 40 chętnych na miejsce w v0.6 brało się z małych grup, które w modelu bez premii przyciągały tylu chętnych co pełne klasy.

Wniosek: popularność oddziałów w trybie wiernej kopii odpowiada VULCAN (z konstrukcji, przez dopasowanie). Niezależnym sprawdzianem modelu pozostają: kto wybiera które oddziały (poziom, profil) — do porównania z progami i średnimi przyjętych po implementacji silnika.

### P14. Rozkład ocen — parametr `oszczednosc_szostek` (v0.8, 10 seedów)

Zmiany od v0.7: kształt rozkładu ocen = mieszanka szeroki/oszczędny, domyślnie oszczędny (E1-D43); przesunięcia przedmiotów +0,3 (WF, plastyka, muzyka, technika) / −0,2 (matematyka, fizyka, chemia) (E1-Z12). Nowe wskaźniki raportu: udział ocen 2–6 i odsetek kandydatów z ≥ 1 szóstką.

| Wskaźnik | Rzeczywistość | v0.7 | v0.8 |
| --- | --- | --- | --- |
| Oceny 2 / 3 / 4 / 5 / 6 | brak danych | ok. 1 / 8 / 25 / 39 / 27% | 1,2 / 5,7 / 20,6 / 68,8 / 3,6% |
| Kandydaci z ≥ 1 szóstką | brak danych | 74,4% (seed 1) | 22,5% (21,1–24,3) |
| Wyróżnienia | 56,1% zakwal. | 53,2% | 53,0% (51,6–54,3) |
| Zróżnicowanie rankingów (Spearman min / mediana) | — | 0,990 / 0,997 | 0,992 / 0,997 |
| Popularność oddziałów vs VULCAN (Spearman) | — | 0,98 | 0,98 (bez zmian; oceny nie wpływają na preferencje) |

Wniosek: szóstki zredukowane bez zmiany udziału wyróżnień i popytu. Rankingi oddziałów nadal prawie wspólne. Rozkład ocen pozostaje założeniem — brak danych empirycznych (research 2026-12-10).

### P15. Wyróżnienia wg typu szkoły — `zgodnosc_ocen_z_e8` (v0.9, 10 seedów)

Zmiany od v0.8: parametr r = 0,7 (oceny częściowo niezależne od zdolności mierzonej E8, E1-D45); nowy miernik „przyjęci wg typu szkoły” z przybliżonego przydziału (DA na punktach przybliżonych, `przydzial_przyblizony.py`). Premie popularności przeliczone (Spearman test 0,989).

| Typ | Wyróżnienia VULCAN | v0.8 (r = 1, seedy 0–3) | v0.9 (r = 0,7) | Średnie punkty VULCAN / v0.9 | Wypełnienie VULCAN / v0.9 |
| --- | --- | --- | --- | --- | --- |
| Licea | 88,8% | 84,2% | 79,1% | 160,1 / 158,7 | 89,4% / 99,0% |
| Technika | 26,6% | 15,0% | 28,3% | 116,4 / 122,3 | 83,1% / 70,2% |
| Branżowe | 0,0% | 0,0% | 3,7% | 63,1 / 76,1 | 57,1% / 34,6% |

Pozostałe bez zmian: wyróżnienia ogółem 53,2%, kandydaci z ≥ 1 szóstką 22,9%, popularność oddziałów Spearman 0,98.

Wniosek: technika dopasowane; licea zaniżone przez pełne wypełnienie LO w generatorze (99% vs 89% w VULCAN) — nowa rozbieżność do zbadania razem z niższym wypełnieniem techników i branżowych.

### P16. Przeszukiwanie parametrów — przyjęci wg typu szkoły (v0.9 + E1-D46)

Metoda: dla każdego ustawienia przeliczane premie popularności (4 iteracje, seedy 0–1), potem przybliżony przydział (seedy 5–8). Błąd = Σ |wyróżnienia − VULCAN| (pp) + Σ |punkty − VULCAN|. Skrypt roboczy (scratchpad), wyniki poniżej.

| Ustawienie | LO wyr / pkt | T wyr / pkt | BS wyr / pkt | Błąd |
| --- | --- | --- | --- | --- |
| VULCAN 2026 | 89% / 160 | 27% / 116 | 0% / 63 | — |
| v0.9 przed E1-D46 (kształt 2/8/25/63/2, r 0,7, cel 53%) | 79 / 159 | 28 / 122 | 2 / 70 | 27 |
| + `waga_poziomu` 2 | 79 / 159 | 29 / 123 | 2 / 73 | 31 |
| + `kandydaci_na_miejsce` 1,0 | 83 / 160 | 28 / 123 | 2 / 75 | 27 |
| kształt 5/18/18/56/3, r 0,85, cel 56% | 84 / 160 | 27 / 121 | 0 / 66 | 12 |
| kształt 6/22/16/53/3, r 0,9, cel 58%, kand. 0,95 | 87 / 161 | 28 / 122 | 1 / 67 | 15 |
| **kształt 5/16/21/57,5/0,5, r 0,85, cel 56% (wybrane)** | 84 / 159 | 27 / 121 | 0 / 67 | 14 |
| j.w. + `waga_zdolnosci_w_ocenach` 0,6 | 83 / 159 | 28 / 123 | 1 / 75 | 28 |
| j.w. + `waga_zdolnosci_w_ocenach` 0,5 | 82 / 159 | 29 / 124 | 2 / 80 | 37 |

Pełny raport (10 seedów, wybrane): wyróżnienia LO / T / BS 84,2 / 27,1 / 0,7%; punkty 159,6 / 121,6 / 69,7; wypełnienie 98,9 / 70,7 / 34,7% (VULCAN 89,4 / 83,1 / 57,1%); wyróżnienia ogółem 56,4%; oceny 2–6: 1,6 / 7,6 / 14,0 / 74,6 / 2,3%; z ≥ 1 szóstką 16,5%; same piątki ok. 16%; popularność oddziałów Spearman 0,98.

Wnioski: (1) BS 0% wyróżnień wymaga cięższego dolnego ogona ocen i spójnych ocen ucznia. (2) Pozostałe rozbieżności: LO −5 pp wyróżnień, T +5 pkt, BS +7 pkt (BS: tylko ok. 80 przyjętych, duży rozrzut 61–75). (3) Wypełnienie nie do dopasowania samym przydziałem — VULCAN zostawia puste miejsca w oddziałach z nadmiarem chętnych (VI LO biol-chem: 68 miejsc, 619 chętnych, 49 zakwalifikowanych), co wskazuje na odpływ po kwalifikacji (hipoteza). (4) Spójność ocen a „same piątki”: dane VULCAN przemawiają za spójnymi ocenami; 16% uczniów z samymi piątkami to koszt dopasowania.

### P17. Szóstki w łatwych przedmiotach u zdolniejszych (v0.9 + E1-D47, 10 seedów)

Zmiany od E1-D46: własny kształt i waga zdolności 0,9 dla WF, plastyki, muzyki, techniki; cięższy dolny ogon w przedmiotach głównych; `waga_zdolnosci_w_ocenach` 0,85 (E1-Z14, E1-D47). Przeszukiwanie (seedy 5–8, premie przeliczane):

| Ustawienie | T wyr / pkt | BS wyr / pkt | Szóstki | Z ≥ 1 szóstką | Oceny 2–4 | Same 5 | Błąd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E1-D46 | 27 / 121 | 0 / 67 | 2,5% | 17% | 23% | 16,6% | 14 |
| łatwe 6: 15%, waga jak inne | 26 / 120 | 0 / 66 | 10,1% | 62% | — | 0,8% | 13 |
| + waga zdolności w łatwych 0,9 | 26 / 121 | 0 / 66 | 10,4% | 52% | — | 1,1% | 13 |
| + główne 10/27/30/32,5/0,5, waga 0,85 (**wybrane**) | 26 / 119 | 0 / 61 | 14,6% | 63% | 26% | 0,2% | 10 |
| j.w., waga 0,92, w łatwych 0,95 | 25 / 118 | 0 / 56 | 14,1% | 58% | 27% | 0,4% | 14 |

Pełny raport (10 seedów, wybrane): wyróżnienia LO / T / BS 84,9 / 26,3 / 0,4% (VULCAN 88,8 / 26,6 / 0,0); punkty 159,6 / 119,2 / 63,6 (160,1 / 116,4 / 63,1); oceny 2–6: 1,3 / 7,9 / 17,7 / 59,0 / 14,2%; z ≥ 1 szóstką 62,8%; wyróżnienia ogółem 56,5%; popularność oddziałów Spearman 0,98; zróżnicowanie rankingów Spearman min 0,993.

Wnioski: najlepsze dopasowanie przyjętych do tej pory (BS punkty 63,6 vs 63,1); same piątki praktycznie znikają. Udział ocen 2–4 ograniczony przez 56% wyróżnień. Pozostają: LO −4 pp wyróżnień i wypełnienie miejsc (P16).

### P18. Więcej szóstek w przedmiotach głównych (E1-D48, 10 seedów)

Przeszukiwanie (seedy 5–8, premie przeliczane; łatwe przedmioty jak E1-D47):

| Kształt główne (2/3/4/5/6) | `waga_zdolnosci_w_ocenach` | 6 w głównych | 2–4 ogółem | Oceny ≤ 4: bez wyr. / z wyr. | T pkt | BS pkt | Błąd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10/27/30/32,5/0,5 (E1-D47) | 0,85 | 4,9% | 26% | 9,1 / — | 119 | 61 | 10 |
| **11/29/30/29/1 (wybrane)** | 0,85 | 8,9% | 27% | 9,2 / 1,1 | 119 | 61 | 10 |
| 12/31/30/25,5/1,5 | 0,85 | 13,0% | 27% | 9,2 / — | 118 | 61 | 10 |
| 13/32/30/23/2 | 0,85 | 16,6% | 28% | 9,3 / — | 118 | 60 | 10 |
| 11/29/30/29/1 | 0,75 | 9,5% | 26% | 8,3 / 1,4 | 120 | 66 | 12 |
| 11/29/30/29/1 | 0,65 | 9,8% | 25% | 7,7 / 1,7 | 121 | 71 | 19 |

Pełny raport (wybrane): przyjęci LO / T / BS — wyróżnienia 84,9 / 26,4 / 0,4%, punkty 159,9 / 119,2 / 63,6; oceny 2–6: 1,2 / 8,1 / 17,9 / 55,1 / 17,8%; z ≥ 1 szóstką 65,5%.

Wniosek: szóstki w głównych da się ustawić niezależnie od dopasowania do VULCAN; udział ocen 2–4 jest wyznaczony przez udział wyróżnień (ok. 27% przy 56%).

### P19. Zachowanie a wyróżnienie, mniej szóstek z łatwych, cel 54% (E1-D49, E1-D50, 10 seedów)

Zmiany: cel wyróżnień 54% kandydatów (≈ 56,7% przyjętych, VULCAN 56,1%); r = 0,8; `WAGA_Z_ZACHOWANIA` 0,9; kształt łatwych 3/8/21/60/8. Przeszukiwanie (seedy 5–8):

| Ustawienie | T wyr / pkt | BS wyr / pkt | Mediana średniej | Zach. ≥ bdb przy śr. ≥ 4,75 | Z ≥ 1 szóstką z łatwych | Oceny 2–4 | Błąd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cel 54%, r 0,8, zach. 0,6 | 25 / 118 | 0 / 62 | 4,88 | 93% | 64% | 28% | 12 |
| + zach. 0,9 | 23 / 116 | 0 / 60 | 4,82 | 99% | 60% | 31% | 13 |
| **+ łatwe 3/8/21/60/8 (wybrane, r 0,8)** | 24 / 117 | 0 / 61 | 4,82 | 99% | 44–47% | 30% | 12 |
| j.w., r 0,75 | 25 / 117 | 1 / 63 | 4,82 | 99% | 47% | 30% | 11 |
| j.w., r 0,7 | 27 / 118 | 3 / 66 | 4,82 | 99% | 47% | 30% | 15 |

Pełny raport (wybrane): przyjęci LO / T / BS — wyróżnienia 84,3 / 24,1 / 0,6% (VULCAN 88,8 / 26,6 / 0,0), punkty 159,1 / 117,6 / 63,5 (160,1 / 116,4 / 63,1); oceny 2–6: 1,6 / 9,5 / 19,8 / 56,6 / 12,5%; z ≥ 1 szóstką 47,1%; wyróżnienia ogółem 54,6% kandydatów.

Wniosek: punkty przyjętych najbliżej VULCAN do tej pory (T 117,6 vs 116,4); więcej ocen 2–4 (30%), mediana średniej 4,82. Technika −2,5 pp wyróżnień przy r = 0,8 (decyzja autora).

### P20. Próba obniżenia mediany średniej ucznia do ok. 4,75 (E1-O8; seedy 5–7, mediana z 3 seedów)

| Ustawienie | Mediana | Oceny 2–4 | T wyr / pkt | BS pkt | Błąd |
| --- | --- | --- | --- | --- | --- |
| stan E1-D50 (cel 54%) | 4,824 | 30% | 24 / 117 | 61 | 12 |
| `waga_zdolnosci_w_ocenach` 0,8 | 4,824 | 29% | 24 / 118 | 64 | 12 |
| główne 12/31/31/25/1 | 4,824 | 31% | 23 / 117 | 62 | 12 |
| główne 12/31/31/25/1 + waga 0,8 | 4,824 | 30% | 24 / 118 | 65 | 13 |
| główne 13/33/32/21/1 | 4,824 | 31% | 23 / 118 | 62 | 11 |
| cel 53% | 4,804 | 31% | 22 / 117 | 60 | 15 |
| cel 53% + główne 12/31/31/25/1 | 4,824 | 31% | 22 / 117 | 61 | 14 |
| cel 52% | 4,765 | 32% | 21 / 116 | 60 | 17 |

Wniosek: mediana jest „przyklejona” do wartości 82/17 = 4,824, bo średnią ≥ 4,76 (suma ≥ 81) musi mieć więcej niż połowa uczniów, dopóki wyróżnień jest ≥ ok. 53%. Więcej ocen 2–4 obniża średnie uczniów **bez** wyróżnienia (poniżej mediany) — mediany nie rusza. Parametrów nie zmieniono (E1-O8).

Raport E8 a oceny (E1-D51, seed 1): średni wynik E8 rośnie z średnią ocen (np. matematyka 26% przy średniej 2–3 → 92% przy 5,5–6); korelacje E8–ocena z przedmiotu 0,53–0,58, E8–średnia 0,59–0,65.
