# Generator syntetycznego naboru

Żywy dokument: **aktualizować przy każdej zmianie generatora**. Kod: `src/nabor/generator/`, kalibracja: `src/nabor/generator/kalibracja.py`. Decyzje: E1-D13, E1-D23–D53, założenia E1-Z7–Z14 w [`../DECYZJE.md`](../DECYZJE.md). **Wzory i pokrętła krok po kroku: [`generator-wzory.md`](generator-wzory.md)** (aktualizować razem z tym plikiem, E1-D53).

Stan: **v0.9 (2026-12-10) — etap zakończony na razie (E1-D52)**: zachowanie silnie związane z ocenami, mniej szóstek z łatwych, r = 0,8 (E1-D50); cel wyróżnień 54% kandydatów ≈ 56% przyjętych jak VULCAN (E1-D49); szóstki w przedmiotach głównych ok. 9% (E1-D48); szóstki skupione w łatwych przedmiotach u zdolniejszych, cięższy dolny ogon w głównych (E1-Z14, E1-D47); wcześniej dopasowanie do VULCAN wg typu szkoły (E1-D46: kształt ocen 5/16/21/57,5/0,5%, r = 0,85, cel wyróżnień 56%); parametr `zgodnosc_ocen_z_e8` — wyróżnienia wśród przyjętych do techników ≈ VULCAN; miernik „przyjęci wg typu szkoły” z przybliżonego przydziału (E1-D44, E1-D45); v0.8: rozkład ocen sterowany parametrem `oszczednosc_szostek` (domyślnie oszczędny: ok. 3,6% szóstek), przedmioty WF/artystyczne/technika z większą, ścisłe z mniejszą liczbą szóstek (E1-D43, E1-Z12); v0.7: premia za popularność oddziałów dopasowana do VULCAN (E1-D41); v0.6: domyślnie wierna kopia Rzeszowa 2026 (25 szkół / 111 oddziałów VULCAN, E1-D40), tryb losowy jako opcja; od v0.5 oddziały (profil, przedmioty punktowane z regułą „max”) losowane z rzeczywistych oddziałów VULCAN 2026; generator jednej rundy głównej; E8 z centyli CKE; oceny kalibrowane na udział wyróżnień; popyt skalibrowany na VULCAN (wpisy na miejsce, chętni wg typu szkoły); tytuły dające pierwszeństwo (2,1%) i zwolnienia z E8.

## Uruchomienie

```text
uv run python -m nabor.generator --seed 1                            # podsumowanie + walidacja
uv run python -m nabor.generator --seed 1 --wyjscie wyniki/nabor-seed1.json
```

**Rozkład ocen kandydatów (raport HTML):** `uv run python -m nabor.generator.raport_ocen wyniki/nabor-seed1.json` (z pliku) albo `uv run python -m nabor.generator.raport_ocen --seed 1 --oszczednosc-szostek 0.5 --waga-zdolnosci-w-ocenach 0.5 --zgodnosc-ocen-z-e8 0.7` (generuje w locie). Wypisuje tabelę w terminalu i zapisuje stronę HTML (`wyniki/…-oceny.html`, otwierana w przeglądarce, działa offline): rozkład ocen 2–6 per przedmiot (słupki 100%, podpowiedzi po najechaniu), statystyki per przedmiot (średnia, mediana, odchylenie, min, max, udziały), histogram średniej ucznia z progiem wyróżnienia 4,75, liczba szóstek i piątek na ucznia, najczęstsze układy ocen („same 5”, „tylko 4 i 5”…), a od E1-D51 sekcja **egzamin ósmoklasisty a oceny**: statystyki E8 per przedmiot obok CKE 2026 (kraj) i średnich Rzeszowa, średni wynik E8 wg średniej ocen ucznia (wykres liniowy, 3 przedmioty, tabela pod spodem), średni wynik E8 wg oceny z tego samego przedmiotu, korelacje Pearsona.

**Mediana średniej ucznia (E1-O8):** średnia z 17 ocen przyjmuje wartości co ≈ 0,059 (4,71 / 4,76 / 4,82 …); przy 54% wyróżnień mediana wynosi 4,82 niezależnie od kształtu ocen — zejście do 4,76 wymaga ≤ 52% wyróżnień kandydatów.

**Premie za popularność (E1-D41):** `uv run python -m nabor.generator.kalibruj_popularnosc` — przelicza `data/kalibracja/atrakcyjnosc-oddzialow-2026.json` (po zmianie parametrów preferencji).

**Porównanie z rzeczywistością:** `uv run python -m nabor.generator.porownanie [--seedy N]` — zapisuje raport `porownanie-generator-rzeczywistosc.md` (ten folder) i liczby `data/porownania/generator-v<wersja>.json`. Historia wszystkich porównań i wniosków: [`porownania-historia.md`](porownania-historia.md). Po każdej zmianie generatora: uruchomić porównanie i dopisać wpis do historii.

**Zróżnicowanie rankingów (E1-D39):** raport porównania ma sekcję 4 — korelacja Spearmana i wspólna czołówka 30% między zestawami przedmiotów punktowanych, na przybliżonych punktach (`porownanie.zroznicowanie_rankingow`). Z Pythona: `zroznicowanie_rankingow(generuj(ParametryScenariusza(waga_zdolnosci_w_ocenach=0.3)))`.

**Gdzie powstaje JSON:** tylko gdy podasz `--wyjscie`; ścieżka jest względna do katalogu, z którego uruchamiasz polecenie (z katalogu repo: `wyniki/nabor-seed1.json`; folder tworzy się sam). Bez `--wyjscie` nic nie jest zapisywane. Z Pythona: `nabor.io_json.zapisz(nabor, "wyniki/x.json")`.

Opcje: `--szkoly rzeszow2026|losowe`, `--seed-losowania`, `--kandydaci-na-miejsce`, `--max-szkol`. Pozostałe parametry przez `ParametryScenariusza` w Pythonie. Ten sam seed i parametry dają identyczny nabór (test). Folder `wyniki/` jest w `.gitignore`.

## Parametry scenariusza (`ParametryScenariusza`)

| Parametr | Domyślnie | CLI | Co robi |
| --- | --- | --- | --- |
| `seed` | 0 | `--seed` | Ziarno generatora liczb losowych (numpy). Ten sam seed + te same parametry = identyczny nabór; inny seed = inna „próba” z tych samych rozkładów (do powtórzeń eksperymentu). Nie wpływa na `seed_losowania`, chyba że ten jest `None`. |
| `seed_losowania` | `None` (= `seed`) | `--seed-losowania` | Ziarno losowania remisów w silniku po wyczerpaniu kryteriów ex-aequo (zamiast decyzji komisji, E1-O7, E1-D31). Zmiana nie zmienia naboru, tylko `ParametryNaboru.seed_losowania`. |
| `szkoly` | `"rzeszow2026"` | `--szkoly` | Tryb szkół (E1-D40): wierna kopia VULCAN 2026 albo `"losowe"`. |
| `premia_popularnosci` | `True` | — | Tylko wierna kopia: dodaje do oceny oddziału premię α z pliku kalibracji, dopasowaną do liczby chętnych w VULCAN 2026 (E1-D41, niżej „Premia za popularność oddziału”). `False` = sam model preferencji. |
| `liczba_szkol` | `None` = 9 LO, 12 T, 4 BS | — | Tylko w trybie `"losowe"` (inaczej błąd): liczba szkół każdego typu, np. `{TypSzkoly.LICEUM: 2, ...}`. |
| `kandydaci_na_miejsce` | 0,9 | `--kandydaci-na-miejsce` | Liczba kandydatów = wartość × suma miejsc. > 1 oznacza więcej chętnych niż miejsc. |
| `max_szkol` | 3 | `--max-szkol` | Ile szkół wpisuje kandydat; zarazem limit prawny w naborze (E0-Z1, E1-D17). |
| `srednio_oddzialow_na_szkole` | 2,3 | — | Średnia liczba najlepszych oddziałów, które kandydat wpisuje w jednej szkole. Liczba losowana per kandydat: 1 + Poisson(średnio − 1). Skalibrowana na 6,07 wpisu na miejsce w VULCAN (E1-D30). |
| `max_oddzialow_we_wniosku` | 6 | — | Górny limit tej liczby (zachowanie generatora, nie limit prawny). |
| `waga_prestizu` | 1,2 | — | Ambicja: jak mocno kandydat ciągnie do szkół o wyższym prestiżu. Duża wartość = wszyscy chcą do najlepszych. Skalibrowana na rozkład chętnych na miejsce i popyt wg typu szkoły z VULCAN (E1-D30; v0.2: 0,3). |
| `waga_poziomu` | 1,0 | — | Kara za wybór szkoły odległej od własnego poziomu (kwadratowa). 0 = kandydat ignoruje swój poziom. |
| `waga_profilu` | 1,0 | — | Znaczenie dopasowania profilu oddziału (ścisły / przyrodniczy / humanistyczny) do orientacji kandydata. 0 = profil bez znaczenia. |
| `szum_preferencji` | 0,5 | — | Indywidualna losowość gustu. Duża wartość = preferencje prawie losowe. |
| `waga_zdolnosci_w_ocenach` | 0,85 (E1-D47; wcześniej 0,75) | — | **Pokrętło zróżnicowania rankingów (A7, E1-D39).** Jak mocno oceny z przedmiotów zależą od wspólnej zdolności. Mniejsza wartość = oceny ucznia bardziej różne między przedmiotami = rankingi oddziałów mniej podobne. Zakres efektu w granicach prawa mały: Spearman mediana 0,999 (1,0) → 0,982 (0). Udział wyróżnień kalibruje się automatycznie dla każdej wartości. |
| `oszczednosc_szostek` | 1,0 | — | **Kształt rozkładu ocen (E1-D43).** 0 = szeroki (jak v0.3–v0.7: ok. 27% ocen to 6, 74% uczniów ma ≥ 1 szóstkę), 1 = oszczędny (ok. 3,6% szóstek, ok. 69% piątek, 22% uczniów z ≥ 1 szóstką); wartości pośrednie płynnie (0,5 → ok. 14% szóstek, 55% uczniów). Udział wyróżnień kalibruje się na cel (`UDZIAL_WYROZNIEN_DOCELOWY`, od E1-D49: 54%) dla każdej wartości. Od E1-D47 działa tylko na przedmioty główne. |
| `zgodnosc_ocen_z_e8` | 0,8 (E1-D50) | — | **Związek ocen ze świadectwa ze zdolnością mierzoną E8 (E1-D45).** Oceny i zachowanie zależą od r·z + √(1 − r²)·u, gdzie u to „łagodność oceniania” (szkoła, nauczyciel) niezależna od egzaminu. 1 = pełny związek (v0.8). Mniej = więcej wyróżnień u kandydatów o średnich wynikach E8. Dobrane razem z kształtem ocen i celem 56% (E1-D46) na wyróżnienia wśród przyjętych LO / T / BS (przybliżony przydział). Nie zmienia ogólnego rozkładu ocen ani udziału wyróżnień. |
| `udzial_tytulow_pierwszenstwa` | 0,021 | — | Odsetek kandydatów z tytułem dającym pierwszeństwo (art. 132 PO): laureat konkursu przedmiotowego kuratora albo laureat/finalista olimpiady (E1-D32). 0 = brak pierwszeństwa w naborze. |
| `udzial_zwolnien_innych` | 0 | — | Odsetek zwolnionych z E8 z przyczyn losowych/zdrowotnych: połowa z całego egzaminu (art. 44zw), połowa z jednego przedmiotu (art. 44zz) (E1-D33). Do testów modułu reguł (§8). |
| `udzial_szkol_z_kryteriami_praktyki` | 0,35 | — | Tylko tryb losowy: odsetek szkół dopisujących do listy ex-aequo kryteria spoza ustawy (suma % E8, ocena z matematyki). |

Wartości kalibracyjne (pojemności, prestiż, rozkłady ocen itd.) nie są parametrami scenariusza — są w `src/nabor/generator/kalibracja.py`.

**Dwa tryby szkół (E1-D40, od v0.6):**
- **`rzeszow2026` (domyślnie) — wierna kopia:** dokładnie 25 szkół i 111 oddziałów VULCAN 2026 (prawdziwe nazwy szkół, oznaczenia oddziałów w id, np. `s001-1A`), z ich profilami, pojemnościami (3972 miejsca), przedmiotami punktowanymi i kryteriami ex-aequo z portalu naboru (E1-Z11). Prestiż szkoły = średnia `averageScore` jej oddziałów, bez szumu. Szkoły są identyczne dla każdego seeda — losowani są tylko kandydaci i wnioski.
- **`losowe`:** liczba szkół każdego typu jak w Rzeszowie (albo `liczba_szkol`), liczba oddziałów, pojemności i prestiż losowane (ze zwracaniem) z empirycznych list dla typu, profile i przedmioty z losowych oddziałów VULCAN tego typu, kryteria ex-aequo losowo (`udzial_szkol_z_kryteriami_praktyki`). Do testów wrażliwości i skalowania.

## Przepływ

```text
ParametryScenariusza ─► 1. szkoły i oddziały ─► 2. kandydaci ─► 3. wnioski ─► Nabor ─► JSON (nabor/v1)
```

Cechy ukryte (prestiż szkoły, orientacja oddziału, zdolność i orientacja kandydata) służą tylko generatorowi i nie trafiają do `Nabor` (E1-D9).

### 1. Szkoły i oddziały — dane rzeczywiste (E1-D24)

Źródło: moduł statystyk VULCAN dla Rzeszowa, rok 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`).

#### Jak wybrano szkoły do kalibracji

1. **Pobranie.** Publiczne API modułu statystyk VULCAN dla Rzeszowa (`rzeszow-stat.edu.com.pl`: `/api/turtle/school-offers`, `/api/turtle/offered-group-details/{id}/{rok}`), lata 2024–2026, 405 rekordów oddziałów. Do kalibracji użyto **roku 2026**: 31 szkół, 146 oddziałów, 4338 miejsc.
2. **Filtr typu oddziału.** Tylko `specificType = GENERAL_AVAILABILITY` (oddziały ogólnodostępne, E1-O6). Odpadły oddziały sportowe i mistrzostwa sportowego (8), integracyjne (10), przygotowania wojskowego (2), dwujęzyczne (4) i międzynarodowy (1) — razem ok. 366 miejsc, które realnie istnieją, ale nie są modelowane.
3. **Filtr miejsc.** Tylko oddziały z liczbą miejsc > 0 (10 oddziałów ogólnodostępnych w 2026 miało 0 miejsc — nie otwierano naboru).
4. **Wynik:** 25 szkół, 111 oddziałów, 3972 miejsca, 3358 zakwalifikowanych.
   - **Licea (9):** I, II, III, IV, VI, VII, VIII, IX, X LO.
   - **Technika (12):** nr 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13.
   - **Branżowe I stopnia (4):** nr 6, 8, 9, 11.
   - Odpadło 6 szkół: V LO (tylko oddziały sportowe) i szkoły bez miejsc ogólnodostępnych w 2026 (m.in. XIV LO, branżowe nr 1 i nr 5).
5. **Typ szkoły** ustalony z nazwy („Liceum” / „Technikum” / „Branżowa”).
6. **Prestiż szkoły** = średnia z `averageScore` (średni wynik przyjętych) jej oddziałów.

Ograniczenia: moduł obejmuje szkoły uczestniczące w naborze elektronicznym w Rzeszowie — nie sprawdzono, czy są wśród nich szkoły niepubliczne; dane z jednego roku. W trybie `rzeszow2026` szkoły i oddziały są kopiowane 1:1, w trybie `losowe` 1:1 jest tylko liczba szkół każdego typu (reszta losowana z list empirycznych).


| Wielkość | Rzeszów 2026 | Jak generowane |
| --- | --- | --- |
| Szkoły | 9 LO, 12 techników, 4 branżowe | wierna kopia: 1:1; losowe: te liczby albo `liczba_szkol` |
| Oddziały na szkołę | LO 1–9, T 3–7, BS 1–3 | wierna kopia: 1:1; losowe: z empirycznej listy dla typu |
| Pojemność oddziału | najczęściej 34; 17 (pół klasy), 68 (dwie klasy) | wierna kopia: 1:1; losowe: z empirycznego rozkładu dla typu |
| Prestiż szkoły | średnia punktów przyjętych: LO 83–175, T 93–143, BS 51–67 | wierna kopia: średnia szkoły bez szumu; losowe: wartość z listy dla typu + szum N(0, 5) |
| Kryteria ex-aequo | ok. 1/3 szkół dopisuje kryteria spoza ustawy | wierna kopia: konfiguracja z portalu (E1-Z11); losowe: ustawowe, z p = 0,35 dodane suma % E8 (+ ocena z matematyki) |

**Profil i przedmioty punktowane (E1-D38, od v0.5):** każdy oddział szkoły dostaje wzór z rzeczywistych oddziałów VULCAN 2026 tego samego typu (losowanie bez powtórzeń w obrębie szkoły; `src/nabor/generator/vulcan.py`): nazwę profilu (rozszerzenia w LO, zawód w T/BS) i dokładny zestaw przedmiotów punktowanych, także z regułą „max(…)” i „język obcy — najwyższa ocena”. Orientacja oddziału (ścisła / przyrodnicza / humanistyczna) = średnia orientacji rozszerzeń i przedmiotów punktowanych bez języków. Pojemność nadal z rozkładu dla typu. Wcześniej (do v0.4) była to ręczna tabela 6–7 profili na typ.

### 2. Kandydaci — spójność przez cechy ukryte (E1-D13, E1-D25)

Każdy kandydat ma zdolność z ~ N(0, 1) i orientację o ~ N(0, I₃). Rozkład normalny zdolności oznacza tyle samo kandydatów powyżej i poniżej średniej. Cechy liczy się z z, orientacji i szumu:

- **E8 (E1-D27):** cecha ukryta (0,8·z + wkład orientacji + szum, wariancja 1) przesunięta o δ i zamieniona transformacją kwantylową na wynik ze skali centylowej CKE 2026: wynik = najmniejszy wynik %, którego centyl ≥ 100·Φ(cecha + δ). δ (≈0,46–0,49) dobrane tak, by średnia = średnia Rzeszowa;
- **oceny 2–6 (E1-D28, E1-D43–D50, E1-Z12, E1-Z14):** cecha ukryta (waga zdolności 0,85 = `waga_zdolnosci_w_ocenach`, w łatwych przedmiotach 0,9; zdolność „świadectwowa” r·z + √(1 − r²)·u, r = 0,8; + orientacja + szum; rozkład normalny) + przesunięcie przedmiotu + δ, pocięta progami kształtu rozkładu (łatwe przedmioty: własny kształt). δ (obecnie 0,885) dobiera bisekcja na stałej próbie (20 000 kandydatów, seed kalibracji 20261210) tak, by **54% kandydatów miało świadectwo z wyróżnieniem** (E1-D49; średnia ≥ 4,75 i zachowanie ≥ bardzo dobre, §19). Szczegóły niżej („Rozkład ocen na świadectwie”) i w [`generator-wzory.md`](generator-wzory.md) §3.4;
- **zachowanie (E1-Z8, E1-D50):** 80% co najmniej bardzo dobre (1–6: 0,5/1,5/5/13/37/43%), waga zdolności 0,9 (do E1-D50: 0,6);
- **osiągnięcia:** szansa rośnie z z; zawody „inne” (wysokie miejsce) lub konkurs kuratora (finalista/laureat, zakres tematyczny);
- **tytuły dające pierwszeństwo (E1-D32, E1-Z9):** dokładnie 2,1% kandydatów o najwyższym „talencie” (z + szum N(0; 0,5)). 90% z nich to laureaci wojewódzkich konkursów przedmiotowych kuratora, 10% to laureaci (40%) lub finaliści olimpiad ogólnopolskich. Dziedzinę losuje się z wagami × dopasowanie do orientacji kandydata; ok. 1/3 to przedmioty E8;
- **zwolnienia z E8 (E1-D34, E1-D33):** tytuł z polskiego, matematyki lub języka obcego zawsze daje zwolnienie z tego przedmiotu z art. 44zx (brak wyniku; 100% dolicza moduł reguł). Inne zwolnienia (art. 44zw/44zz) to parametr, domyślnie 0. Ocena celująca z art. 44j uso (E1-D35): laureat konkursu przedmiotowego kuratora i laureat/finalista olimpiady ma 6 z przedmiotu tytułu (funkcja `daje_celujacy_44j`);
- **wolontariat, kryteria remisowe:** niezależne losowania z małym prawdopodobieństwem.

**Źródła E8:** skale centylowe i parametry CKE 2026 (kraj, arkusz standardowy, ok. 350–362 tys. uczniów; PDF-y i wyciąg `cke-e8-2026-centyle.json` w `data/zrodla/`) — źródło pierwotne. Średnie Rzeszowa (72,4 / 65,6 / 82,5) — wtórne (Mapa Wyników CIE przez portale). Kształt rozkładu dla Rzeszowa przyjęty jak krajowy (założenie). Definicja centyla („wynik taki sam lub niższy”) w dokumencie CKE nie jest podana — przyjęta.

| Przedmiot | CKE kraj: średnia / mediana / SD | Generator δ = 0 | Generator (Rzeszów), seed 0 |
| --- | --- | --- | --- |
| Polski | 65 / 67 / 19 | 63,4 / 67 / 19,9 | 72,1 / 76 / 17,5 |
| Matematyka | 55 / 57 / 28 | 53,1 / 53 / 27,8 | 65,1 / 70 / 26,3 |
| Angielski | 73 / 85 / 28 | 71,7 / 84,5 / 28,9 | 82,3 / 95 / 23,6 |

Przy δ = 0 średnie wychodzą o 1–2 pkt proc. niżej niż u CKE, bo centyle są publikowane jako liczby całkowite; przy kalibracji do Rzeszowa δ to kompensuje. Korelacje E8 między przedmiotami wychodzą 0,56–0,66 (CKE ich nie publikuje; 3,6% uczniów ma 90–100% ze wszystkich trzech — znak silnej dodatniej korelacji).

#### Rozkład ocen na świadectwie (E1-D43, od v0.8)

**Problem.** Do v0.7 kształt rozkładu był stały (5/20/35/30/10%), a kalibracja na 53% wyróżnień przesuwała go w górę. Efekt: ok. 27% wszystkich ocen to szóstki, 74% kandydatów ma co najmniej jedną szóstkę, 40% — pięć lub więcej. Autor ocenił to jako nierealistyczne.

**Dane.** Research 2026-12-10 (`agent-outputs/research/2026-12-10-rozklad-ocen-sp.md`, plus odczyt pełnych tekstów: Dołata, *Edukacja* 2024/4 — Ostrołęka, 541 ósmoklasistów, tylko średnie ocen z polskiego i matematyki; Dołata, *Edukacja* 2025/4; *Informacja o stanie realizacji zadań oświatowych w Rzeszowie 2024/25*) nie znalazł publicznych danych o rozkładzie ocen końcowych w polskiej SP ani o odsetku wyróżnień poza VULCAN. Jedyny twardy punkt to 56,1% wyróżnień wśród zakwalifikowanych w Rzeszowie (VULCAN 2026).

**Dlaczego nie czysty rozkład Gaussa.** Wyróżnienia wymuszają średnią ocen ok. 4,75–4,85. Zaokrąglony symetryczny Gauss o takiej średniej daje albo dużo szóstek (σ = 1,0: 27%), albo prawie zero trójek i dwójek (σ = 0,6: 13% szóstek, 1,5% trójek, 0% dwójek). Prawdziwe oceny są asymetryczne („sufit” na 6, ogon słabszych w dół). Dlatego generator zostaje przy modelu progowym (ordered probit): cecha ma rozkład normalny, ale progi między ocenami są nierówne, ustawione z zadanego kształtu.

**Parametr `oszczednosc_szostek` = t ∈ [0, 1].** Kształt = (1 − t) · szeroki {2: 5, 3: 20, 4: 35, 5: 30, 6: 10%} + t · oszczędny, potem kalibracja δ.

**Od E1-D46 (v0.9)** kształt oszczędny = {2: 5, 3: 16, 4: 21, 5: 57,5, 6: 0,5%}, cel wyróżnień 56%, r = 0,85. Wynik po kalibracji (seed 0):

| t | 2 | 3 | 4 | 5 | 6 | Uczniowie z ≥ 1 szóstką | Same piątki |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0,9% | 7,3% | 23,5% | 38,9% | 29,5% | 77% | 0,0% |
| 0,5 | 1,1% | 7,2% | 18,2% | 56,1% | 17,4% | 61% | 0,4% |
| **1 (domyślnie)** | 1,5% | 7,7% | 14,0% | 74,6% | 2,2% | 16% | 16,3% |

Dlaczego tyle piątek i 16% uczniów z samymi piątkami: VULCAN wymusza jednocześnie 56% wyróżnień (średnia ≥ 4,75) i bardzo słabe świadectwa w branżowych (0% wyróżnień, 63 pkt). Mniejsza `waga_zdolnosci_w_ocenach` (oceny ucznia bardziej zróżnicowane) zmniejsza odsetek samych piątek (0,6 → 8%, 0,5 → 5%), ale podnosi punkty przyjętych do branżowych do 75–80 i wyróżnienia tam do 1–2% (P16). Dane VULCAN przemawiają więc za spójnymi ocenami ucznia; przy t = 1 jedyną alternatywą dla „samych piątek” są szóstki.

**Od E1-D47 (v0.9) — szóstki w łatwych przedmiotach (E1-Z14).** WF, plastyka, muzyka i technika mają własny kształt {2: 2, 3: 6, 4: 17, 5: 60, 6: 15%} (przed przesunięciem δ) i wagę zdolności 0,9 (`kalibracja.ROZKLAD_OCEN_LATWE`, `WAGA_Z_LATWE`) — szóstki z nich dostają głównie zdolniejsi. Przedmioty główne: kształt oszczędny {2: 10, 3: 27, 4: 30, 5: 32,5, 6: 0,5%}, `waga_zdolnosci_w_ocenach` 0,85, cel wyróżnień 56%. `oszczednosc_szostek` działa tylko na przedmioty główne. Wynik (seed 1):

| Przedmioty | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- |
| Łatwe (WF, plastyka, muzyka, technika) | 0–0,2% | 0,8–1,0% | 3,9–4,8% | ok. 50% | ok. 45% |
| Główne (polski, języki, historia…) | 1,0–1,6% | 8,6–10,5% | 20–23% | 61–64% | 4,5–5,4% |
| Ścisłe (matematyka, fizyka, chemia) | 2,1–2,4% | 12,7–13,3% | 23,6–24,4% | ok. 58% | 2,9–3,4% |
| Ogółem | 1,2% | 8,0% | 17,9% | 59,0% | 14,0% |

**Od E1-D50 (stan bieżący, seed 1).** Łatwe przedmioty: kształt {2: 3, 3: 8, 4: 21, 5: 60, 6: 8%}, waga zdolności 0,9; zachowanie z wagą zdolności 0,9 (`WAGA_Z_ZACHOWANIA`) — uczeń ze średnią ≥ 4,75 ma zachowanie ≥ bdb w ok. 99%; r = 0,8; cel 54%. Oceny 2–6: polski, języki, historia, przyroda… ok. 1,5 / 11 / 23 / 56 / 7%; matematyka, fizyka, chemia ok. 2,7 / 15 / 26 / 51 / 5%; łatwe ok. 0,3 / 1,5 / 7 / 62 / 30%; ogółem 1,5 / 9,4 / 20,1 / 56,8 / 12,2%. Z ≥ 1 szóstką 47%, same piątki 0,8%, średnia ucznia: średnio 4,69, mediana 4,82.

**Od E1-D48** przedmioty główne: kształt {2: 11, 3: 29, 4: 30, 5: 29, 6: 1%} → po kalibracji (seed 1) polski, języki, historia, przyroda… ok. 1 / 10 / 22 / 58 / 9%, matematyka, fizyka, chemia ok. 2 / 13 / 25 / 54 / 6%, łatwe ok. 0 / 1 / 4 / 48 / 47%; ogółem 1,2 / 8,1 / 18,1 / 55,2 / 17,5%; z ≥ 1 szóstką 65%; same piątki 0,1%.

Stan E1-D47 (przed zwiększeniem szóstek w głównych): uczniowie z ≥ 1 szóstką 62,6% (prawie wyłącznie z łatwych przedmiotów), same piątki 0,2%, mediana średniej 4,94. Szóstkę z łatwego przedmiotu ma 95% uczniów z wyróżnieniem i 20% pozostałych. Granica: przy 56% wyróżnień udział ocen 2–4 nie przekracza ok. 27% (uczniowie bez wyróżnienia mają średnio ok. 9 ocen ≤ 4 na 17, z wyróżnieniem ok. 1). Ani więcej szóstek w głównych (E1-D48), ani mniejsza spójność ocen ucznia tego nie zmieniają (P18) — rachunek: 0,56 · 1 + 0,44 · 9 ≈ 4,5 oceny ≤ 4 na 17 ≈ 27%.

Wcześniej (v0.8, kształt oszczędny 2/8/25/63/2%, cel 53%, r = 1) — wynik po kalibracji (seed 0):

| t | 2 | 3 | 4 | 5 | 6 | Uczniowie z ≥ 1 szóstką | Szóstka z WF / polskiego / matematyki |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 (v0.3–v0.7) | 1,0% | 8,4% | 25,4% | 38,3% | 26,9% | 74% | 36% / 25% / 18% |
| 0,25 | 1,0% | 7,6% | 23,2% | 47,4% | 20,9% | 66% | 29% / 19% / 14% |
| 0,5 | 1,0% | 6,9% | 21,8% | 55,8% | 14,4% | 55% | 21% / 13% / 9% |
| 0,75 | 1,1% | 6,4% | 20,9% | 63,0% | 8,6% | 40% | 14% / 8% / 5% |
| **1 (domyślnie)** | 1,2% | 5,8% | 21,1% | 68,6% | 3,4% | 22% | 6% / 3% / 2% |

Udział wyróżnień we wszystkich wariantach ok. 53%. Domyślnie t = 1 — autor ocenia wariant oszczędny jako najbliższy rzeczywistości (decyzja, nie dane). Do analizy wrażliwości: t = 0 / 0,5 / 1.

**Przesunięcie wg przedmiotu (E1-Z12, założenie).** Do cechy ocen dodawane: WF, plastyka, muzyka, technika +0,3; matematyka, fizyka, chemia −0,2; pozostałe 0 (`kalibracja.PRZESUNIECIE_PRZEDMIOTU`). Kierunek to powszechne przekonanie, nie wynik badania.

**Konsekwencje dla przydziału.** Szóstka = 18 pkt, piątka = 17 pkt, więc przy prawie samych piątkach punkty za oceny są mniej zróżnicowane, a remisy częstsze — rośnie znaczenie E8 i kryteriów ex-aequo. Ocena celująca z art. 44j (laureaci) jest nadawana niezależnie od t.

**Co dokładnie mówi VULCAN o wyróżnieniach (sprawdzone 2026-12-10, oddziały ogólnodostępne).** Liczba świadectw z wyróżnieniem jest podana tylko dla **zakwalifikowanych** (nie dla wszystkich kandydatów ani wszystkich absolwentów) i silnie zależy od typu szkoły:

| Rok | Razem | Licea | Technika | Branżowe |
| --- | --- | --- | --- | --- |
| 2024 | 48,1% (966 / 2007) | 78,8% | 24,7% | 1,0% |
| 2025 | 52,6% (1603 / 3046) | 84,3% | 22,6% | 2,5% |
| 2026 | 56,1% (1883 / 3358) | 88,8% | 26,6% | 0,0% |

Średnia 56% to więc mieszanka: prawie wszyscy przyjęci do liceów mają wyróżnienie, w technikach co czwarty, w branżowych nikt. Nie wiadomo, ilu wyróżnionych jest wśród wszystkich absolwentów SP; zakwalifikowani są podzbiorem kandydatów (część nie dostaje się nigdzie albo idzie do oddziałów nieogólnodostępnych), a licea w Rzeszowie przyciągają też dobrych uczniów spoza miasta. Generator przyjmuje 54% wśród wszystkich kandydatów (E1-D49; wcześniej 53%, E1-Z8), co daje ok. 56–57% wśród przyjętych w przybliżonym przydziale — przybliżenie.

**Wyróżnienia wg typu szkoły (E1-D44, E1-D45, od v0.9).** Przybliżony przydział (`src/nabor/generator/przydzial_przyblizony.py`: odroczona akceptacja na przybliżonych punktach — bez osiągnięć, pierwszeństwa, remisów i rundy uzupełniającej; **miernik pomocniczy, nie silnik**) pozwala porównać przyjętych z VULCAN już teraz. Wynik (10 seedów, raport porównania):

| Typ | Wyróżnienia VULCAN / generator | Średnie punkty VULCAN / generator | Wypełnienie miejsc VULCAN / generator |
| --- | --- | --- | --- |
| Licea | 88,8% / 79,1% | 160,1 / 158,7 | 89,4% / 99,0% |
| Technika | 26,6% / 28,3% | 116,4 / 122,3 | 83,1% / 70,2% |
| Branżowe | 0,0% / 3,7% | 63,1 / 76,1 | 57,1% / 34,6% |

Od E1-D46 (10 seedów): wyróżnienia LO / T / BS 84,2 / 27,1 / 0,7%, średnie punkty 159,6 / 121,6 / 69,7, wypełnienie 98,9 / 70,7 / 34,7% (tabela wyżej — stan v0.9 przed E1-D46). Licea poniżej VULCAN, bo generator wypełnia je w 99%, a VULCAN kwalifikuje tylko 89% miejsc w LO (ok. 170 słabszych uczniów więcej w liceach generatora); przyczyna pustych miejsc w VULCAN nieznana. Technika i branżowe wypełnione słabiej niż w VULCAN — do zbadania (liczba kandydatów 0,9 na miejsce, kandydaci spoza Rzeszowa, semantyka „zakwalifikowanych”).

**Sprawdzian (po silniku).** Udział wyróżnień wśród przyjętych wg typu szkoły (LO ok. 89%, T ok. 27%, BS ok. 0%) oraz średnie punkty przyjętych per oddział z VULCAN — pośrednio weryfikują rozkład ocen i jego związek ze zdolnością. Przed silnikiem (seed 1): wyróżnienie ma 69% kandydatów z liceum na 1. miejscu wniosku, 8% z technikum, 0% z branżową.

**Pozostałe parametry kandydatów są założeniami (E1-Z7, E1-Z8):** kształt rozkładu ocen, zachowanie, osiągnięcia, wolontariat, kryteria remisowe. Rozkładu ocen na świadectwie nie publikuje się. Jedynym pośrednim punktem odniesienia jest udział wyróżnień z VULCAN (56,1% zakwalifikowanych). Generator kalibruje się na niego, więc ten wskaźnik przestał być niezależnym sprawdzianem.

Liczba kandydatów = 0,9 × liczba miejsc (w Rzeszowie 2026 zakwalifikowano 85% miejsc ogólnodostępnych).

### 3. Wnioski — model preferencji (E1-D26)

```text
u(kandydat, oddział) = w_prestiż·prestiż − w_poziom·(prestiż − z)² + w_profil·dopasowanie + szum
```

- prestiż = pozycja oddziału na skali miejsc (kwantyl ważony pojemnością → N(0, 1)), więc jest na tej samej skali co z;
- kwadratowa kara: słaby uczeń nie celuje w szkoły elitarne, mocny nie wybiera najsłabszych;
- premia za prestiż (`waga_prestizu`, domyślnie 1,2 od v0.3; v0.1–v0.2: 0,3) = typowa ambicja: bez szumu kandydat celuje w oddział o ok. 0,6 odchylenia powyżej własnego poziomu;
- dopasowanie = zgodność orientacji kandydata i profilu oddziału.

**Popularność oddziałów nie jest parametrem — wynika z preferencji.** `kandydaci_na_miejsce` ustala tylko łączną liczbę kandydatów (0,9 × wszystkie miejsca). Ilu chętnych przypada na miejsce w konkretnym oddziale, wynika z tego, jak kandydaci oceniają oddziały (prestiż, poziom, profil, szum). Porównanie z VULCAN 2026 (chętni = kandydaci, którzy wpisali oddział na dowolnej pozycji; kwantyle 0 / 10 / 25 / 50 / 75 / 90 / 100%):

| Chętni na miejsce w oddziale | min | 10% | 25% | mediana | 75% | 90% | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VULCAN Rzeszów 2026 | 1,1 | 2,2 | 3,1 | 4,8 | 8,8 | 11,1 | 22,6 |
| Generator v0.2 (seed 0) | 0,8 | 3,0 | 4,1 | 6,1 | 8,0 | 9,9 | 23,2 |
| **Generator v0.3 (średnia z seedów 0–9)** | 0,4 | 1,8 | 3,3 | 5,8 | 9,5 | 12,9 | 26,3 |

| Wskaźnik | VULCAN 2026 | v0.2 | v0.3 |
| --- | --- | --- | --- |
| Wpisy na miejsce | 6,07 | 5,32 | 6,01 |
| Chętni na miejsce LO / T / BS | 8,86 / 3,9 / 1,63 | ok. 6,6 / 5,7 / 3,5 | 8,48 / 4,12 / 1,35 |

Kalibracja v0.3 (E1-D30, szczegóły w P8 w `porownania-historia.md`): dwa parametry na dwa cele. Średnia liczba oddziałów na szkołę (2,3) ustala liczbę wpisów, a `waga_prestizu` (1,2) skupienie popytu. Wpisy na miejsce i popyt według typów szkół są zgodne z VULCAN. Mediana chętnych na miejsce pozostaje o ok. 1 za wysoka (5,8 wobec 4,8). Pozostała różnica w kształcie rozkładu wymaga innego mechanizmu niż wagi. Odrzucony: wspólny losowy składnik atrakcyjności oddziału, bo zawyżał maksimum. Uwaga: „chętni” w VULCAN mogą obejmować także kandydatów spoza Rzeszowa — semantyka pola niepotwierdzona.

#### Premia za popularność oddziału (E1-D41, od v0.7, tylko wierna kopia)

**Po co.** Model „prestiż + poziom + profil + szum” nie zna części powodów, dla których kandydaci wybierają konkretny oddział: modnego lub niszowego zawodu, lokalizacji, renomy danej klasy. Przykład z VULCAN 2026: w Technikum nr 7 „technik awionik” (17 miejsc) ma 10,1 chętnego na miejsce, a „technik usług fryzjerskich” (też 17 miejsc, ta sama szkoła, ten sam prestiż) — 4,4. Bez premii generator odtwarzał porządek popularności oddziałów tylko w 0,73 (Spearman), zawyżał górne kwantyle chętnych na miejsce (mediana 5,8 vs 4,8; max 40 vs 22,6 — małe grupy rekrutacyjne po 9–17 miejsc przyciągały tylu chętnych co pełne klasy) i zaniżał popyt na szkoły branżowe (1,15 vs 1,63). Zmiany modelu (prestiż per oddział, wielkość grupy w decyzji) dawały najwyżej 0,80.

**Co to jest.** Każdy oddział dostaje jedną liczbę α — „nieobserwowaną popularność” — dodawaną do oceny tego oddziału u **wszystkich** kandydatów:

```text
u(kandydat, oddział) = … (jak wyżej) … + α(oddział)
```

α > 0: oddział popularniejszy, niż wynika z prestiżu i profilu (np. awionik, niektóre zawody w szkołach branżowych); α < 0: mniej popularny (np. niszowe zawody w małych grupach). To jak „efekt stały produktu” w ekonomicznych modelach popytu.

**Jak dobrano α (kalibracja iteracyjna).** Skrypt `uv run python -m nabor.generator.kalibruj_popularnosc` (ok. 1 min):
1. start: α = 0 dla wszystkich oddziałów;
2. generuje nabory dla seedów 0–2 i liczy chętnych na miejsce w każdym oddziale (średnia z seedów);
3. dla każdego oddziału: α += 0,5 · ln(chętni w VULCAN / chętni w generatorze) — za mało chętnych → premia w górę, za dużo → w dół; 0,5 tłumi skoki;
4. powtarza 8 razy (zbieżność po ok. 5 iteracjach);
5. sprawdza wynik na **innych** seedach (3–5), żeby nie dopasować się do jednej próby;
6. zapisuje `data/kalibracja/atrakcyjnosc-oddzialow-2026.json`: 111 wartości (klucz = id oddziału, np. `s001-1A`), datę, wersję generatora, parametry scenariusza, dla których policzono premie, i ocenę na seedach testowych.

Generator przy każdym uruchomieniu tylko czyta ten plik. Gdy parametry scenariusza wpływające na wybór oddziałów (`waga_prestizu`, `waga_poziomu`, `waga_profilu`, `szum_preferencji`, `srednio_oddzialow_na_szkole`, `kandydaci_na_miejsce`, `max_szkol` …) różnią się od zapisanych w pliku, generator ostrzega — wtedy trzeba przeliczyć premie skryptem (albo wyłączyć je: `premia_popularnosci=False`).

**Wartości (2026-12-10).** α od −0,96 do +1,47, mediana 0,05, średnio |α| = 0,28 (dla porównania: indywidualny szum gustu ma odchylenie 0,5). Najniższe: IX LO „dyplomatyczno-prawnicza” (16 miejsc), Technikum nr 13 — technik ochrony środowiska (12), technik leśnik (9). Najwyższe: Branżowa nr 9 — cukiernik, Branżowa nr 8 — mechanik pojazdów samochodowych, Branżowa nr 9 — kucharz. Wysokie premie szkół branżowych pokazują, że model bez premii zaniża ich popularność (kandydaci słabsi niż poziom tych szkół rzadko je wybierają, mimo że w rzeczywistości są na nie chętni).

**Efekt (10 seedów, P13).** Popularność oddział po oddziale vs VULCAN: Spearman 0,98, Pearson 0,99. Kwantyle chętnych na miejsce 1,02 / 2,24 / 3,04 / 4,79 / 8,76 / 11,09 / 22,56 (VULCAN 1,07 / 2,24 / 3,15 / 4,76 / 8,8 / 11,09 / 22,59). LO / T / BS: 8,95 / 3,84 / 1,71 (VULCAN 8,86 / 3,9 / 1,63).

**Czego premia nie zmienia.** Zmienia, **ilu** kandydatów wybiera oddział, nie **którzy**: słabsi nadal wybierają oddziały bliżej swojego poziomu, ścisłowcy — profile ścisłe (te składniki modelu zostają). Nie zmienia kandydatów, szkół ani oddziałów (test). Tryb `losowe` premii nie używa.

**Ograniczenia.** (1) Dopasowujemy się do pola „chętni” VULCAN o niepotwierdzonej semantyce (może obejmować kandydatów spoza Rzeszowa). (2) Część zachowania kandydatów przestaje być wyjaśniona przez model — premia mówi, że oddział jest popularny, nie dlaczego. (3) Dane z jednego roku (2026). (4) Premie pasują tylko do parametrów, dla których je policzono.

Kandydat wybiera 3 szkoły o najwyższej użyteczności (`max_szkol`), w każdej k najlepszych oddziałów, gdzie k = 1 + Poisson(1,3) losowane raz na kandydata (`srednio_oddzialow_na_szkole`, limit `max_oddzialow_we_wniosku`), w blokach szkół (E1-D16). Data złożenia losowa w oknie 18.05–12.06.2026.

**Sprawdzenie v0.1 (seed 1, `waga_prestizu` 0,3):** pierwsze wybory / miejsca — LO 1767/1756, technika 1553/1886, branżowe 79/135; najbardziej oblegany profil biol-chem (1,6 pierwszego wyboru na miejsce). Pierwsza wersja (prestiż liniowo, kara |prestiż − z|) dawała 80% pierwszych wyborów do LO — poprawione. W v0.3 (`waga_prestizu` 1,2) LO dostają 67% pierwszych wyborów przy 47% miejsc. Liczba chętnych według typu jest zgodna z VULCAN, a zapełnienie BS w VULCAN wynosi tylko 57%.

### Format wyjścia (E1-D23)

JSON `nabor/v1` (`src/nabor/io_json.py`; v1 = przedmioty punktowane jako listy przedmiotów, E1-D38; odczyt obsługuje też `nabor/v0`): `format`, `meta` (wersja generatora, parametry scenariusza), `parametry`, `szkoly`, `oddzialy`, `kandydaci`, `wnioski`; enumy jako tekst, daty ISO 8601. `wczytaj()` odtwarza identyczny `Nabor` (test). Docelowy kontrakt dla silników w kontenerach (JSON Schema albo protobuf) — przy architekturze.

## Testy

`tests/test_generator.py` (33): `zgodnosc_ocen_z_e8` przesuwa wyróżnienia do techników przy stałym udziale ogółem, przybliżony przydział respektuje pojemności i wnioski; raport ocen (statystyki i strona HTML); `oszczednosc_szostek` steruje szóstkami przy stałych wyróżnieniach, zakres [0, 1], WF > historia > matematyka w szóstkach; plik premii zgodny z parametrami domyślnymi, premia zmienia tylko wnioski, popularność oddziałów vs VULCAN Spearman > 0,9; wierna kopia = 25 szkół / 111 oddziałów / 3972 miejsca niezależnie od seeda, kryteria ex-aequo z portalu, `liczba_szkol` tylko w trybie losowym; `waga_zdolnosci_w_ocenach` obniża podobieństwo rankingów; odczyt formatu v0; ocena celująca z art. 44j tylko dla tytułów wymienionych w ustawie; udział tytułów = parametr, zwolnienie z art. 44zx dokładnie dla tytułów z przedmiotów E8, posiadacze tytułów mają wyższe wyniki E8, inne zwolnienia domyślnie wyłączone i po włączeniu przechodzą walidację; walidacja bez błędów, determinizm seeda, liczba kandydatów, limit szkół we wniosku, zapis i odczyt JSON, odrzucenie nieznanego formatu, chętni na miejsce wg typu szkoły w granicach ±35% od VULCAN (zastąpił test „popyt proporcjonalny do miejsc” z v0.1, który przeczył danym VULCAN), transformacja kwantylowa odtwarza krajowe średnie i mediany CKE, udział wyróżnień = cel kalibracji (54%) ± 3 pp, `seed_losowania` nie zmienia naboru.

## Do dodania (kolejne sesje)

| # | Co | Po co / uwagi |
| --- | --- | --- |
| 1 | ~~E8 z centyli CKE~~ (zrobione, v0.2). Pozostaje: rozkład ocen na świadectwie (brak danych publicznych — raport UM Rzeszowa, wniosek o informację publiczną), ew. kształt rozkładu E8 dla Rzeszowa/województwa (OKE „Lokalizacja”) | E1-D25; zastąpić E1-Z7 |
| 2 | ~~Kalibracja na liczbie chętnych na miejsce~~ (v0.3: wpisy na miejsce i popyt wg typu, E1-D30). Pozostaje: mediana chętnych 5,8 vs 4,8 (kształt rozkładu) i kalibracja na progach (po silniku) | weryfikacja modelu preferencji |
| 2a | ~~Rozkład ocen za niski~~ (v0.3: auto-kalibracja na 53% wyróżnień, E1-D28) | — |
| 2b | ~~Osobny seed losowania remisów~~ (v0.3, E1-D31) | — |
| 2c | ~~Tryb „wierna kopia Rzeszowa 2026” jako domyślny~~ (v0.6, E1-D40). Pozostaje: kryteria ex-aequo dla VIII LO / T8 / T9 dokładnie per oddział (portal) zamiast przybliżeń E1-Z11 | E1-D29 |
| 3 | ~~Olimpiady, laureaci i zwolnienia z E8~~ (v0.4, E1-D32–D34, E1-Z9). Ocena celująca z art. 44j — zrobione (E1-D35). Pozostaje: podział tytułów per przedmiot z PDF kuratorium (`podsumowanie-konkursow_2025_2026.pdf`) | pierwszeństwo laureatów |
| 4 | Wersje wniosku i runda uzupełniająca — **po silniku** (E1-D37); przyjęci w rundzie głównej nie biorą udziału w uzupełniającej (E1-D36) | E1-D18 |
| 5 | Strategia kandydata: wersja 2 wniosku po wynikach E8 na podstawie progów VULCAN 2024–2025 (E1-D37) — po module reguł | E1-D18; progi w trakcie naboru nieznane |
| 6 | ~~Heterogeniczność rankingów jako jawny parametr~~ (v0.5: `waga_zdolnosci_w_ocenach` + miernik w raporcie porównania, E1-D39; scenariusz poza prawem odrzucony). Pozostaje: miernik na dokładnych punktach z modułu reguł | E1-D12, E1-D38, E1-D39 |
| 7 | ~~Więcej profili i zestawów przedmiotów punktowanych~~ (v0.5: rzeczywiste oddziały VULCAN z regułą „max”, E1-D38) | realizm rankingów |
| 8 | Scenariusze specjalne (ręcznie budowane sytuacje, skalowanie do dużych N) | eksperymenty |
| 9 | Docelowy kontrakt danych i uruchamianie w kontenerze | E1-D23 |
