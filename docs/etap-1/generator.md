# Generator syntetycznego naboru

Żywy dokument: **aktualizować przy każdej zmianie generatora**. Kod: `src/nabor/generator/`, kalibracja: `src/nabor/generator/kalibracja.py`. Decyzje: E1-D13, E1-D23–D26, założenie E1-Z7 w [`../DECYZJE.md`](../DECYZJE.md).

Stan: **v0.2 (2026-12-09)** — prosty generator jednej rundy głównej; E8 z centyli CKE.

## Uruchomienie

```
uv run python -m nabor.generator --seed 1                            # podsumowanie + walidacja
uv run python -m nabor.generator --seed 1 --wyjscie wyniki/nabor-seed1.json
```

Opcje: `--kandydaci-na-miejsce`, `--max-szkol`. Pozostałe parametry przez `ParametryScenariusza` w Pythonie. Ten sam seed i parametry dają identyczny nabór (test). Folder `wyniki/` jest w `.gitignore`.

## Parametry scenariusza (`ParametryScenariusza`)

| Parametr | Domyślnie | CLI | Co robi |
| --- | --- | --- | --- |
| `seed` | 0 | `--seed` | Ziarno generatora liczb losowych (numpy). Ten sam seed + te same parametry = identyczny nabór; inny seed = inna „próba” z tych samych rozkładów (do powtórzeń eksperymentu). Kopiowany też do `ParametryNaboru.seed_losowania` (losowanie zamiast decyzji komisji, E1-O7). |
| `liczba_szkol` | `None` = 9 LO, 12 T, 4 BS | — | Liczba szkół każdego typu, np. `{TypSzkoly.LICEUM: 2, ...}`. |
| `kandydaci_na_miejsce` | 0,9 | `--kandydaci-na-miejsce` | Liczba kandydatów = wartość × suma miejsc. > 1 oznacza więcej chętnych niż miejsc. |
| `max_szkol` | 3 | `--max-szkol` | Ile szkół wpisuje kandydat; zarazem limit prawny w naborze (E0-Z1, E1-D17). |
| `max_oddzialow_we_wniosku` | 2 | — | Ile najlepszych oddziałów kandydat wpisuje w jednej szkole (zachowanie, nie limit prawny). |
| `waga_prestizu` | 0,3 | — | Ambicja: jak mocno kandydat ciągnie do szkół o wyższym prestiżu. Duża wartość = wszyscy chcą do najlepszych. |
| `waga_poziomu` | 1,0 | — | Kara za wybór szkoły odległej od własnego poziomu (kwadratowa). 0 = kandydat ignoruje swój poziom. |
| `waga_profilu` | 1,0 | — | Znaczenie dopasowania profilu oddziału (ścisły / przyrodniczy / humanistyczny) do orientacji kandydata. 0 = profil bez znaczenia. |
| `szum_preferencji` | 0,5 | — | Indywidualna losowość gustu. Duża wartość = preferencje prawie losowe. |
| `udzial_szkol_z_kryteriami_praktyki` | 0,35 | — | Odsetek szkół dopisujących do listy ex-aequo kryteria spoza ustawy (suma % E8, ocena z matematyki). |

Wartości kalibracyjne (pojemności, prestiż, rozkłady ocen itd.) nie są parametrami scenariusza — są w `src/nabor/generator/kalibracja.py`.

**Uwaga o wierności Rzeszowowi:** generator nie kopiuje szkół 1:1. Liczbę szkół każdego typu bierze z Rzeszowa, ale liczbę oddziałów, pojemności i prestiż każdej szkoły losuje (ze zwracaniem) z empirycznych list dla typu — np. dwie szkoły mogą dostać prestiż 175, a łączna liczba oddziałów waha się wokół 111.

## Przepływ

```
ParametryScenariusza ─► 1. szkoły i oddziały ─► 2. kandydaci ─► 3. wnioski ─► Nabor ─► JSON (nabor/v0)
```

Cechy ukryte (prestiż szkoły, orientacja oddziału, zdolność i orientacja kandydata) służą tylko generatorowi i nie trafiają do `Nabor` (E1-D9).

### 1. Szkoły i oddziały — dane rzeczywiste (E1-D24)

Źródło: moduł statystyk VULCAN dla Rzeszowa, rok 2026, oddziały ogólnodostępne z miejscami (`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`).

| Wielkość | Rzeszów 2026 | Jak generowane |
| --- | --- | --- |
| Szkoły | 9 LO, 12 techników, 4 branżowe | domyślnie te liczby; parametr `liczba_szkol` |
| Oddziały na szkołę | LO 1–9, T 3–7, BS 1–3 | losowanie z empirycznej listy dla typu |
| Pojemność oddziału | najczęściej 34; 17 (pół klasy), 68 (dwie klasy) | losowanie z empirycznego rozkładu dla typu |
| Prestiż szkoły | średnia punktów przyjętych: LO 83–175, T 93–143, BS 51–67 | wartość z listy dla typu + szum N(0, 5) |
| Kryteria ex-aequo | ok. 1/3 szkół dopisuje kryteria spoza ustawy | ustawowe; z p = 0,35 dodane suma % E8 (+ ocena z matematyki) |

Profil oddziału losowany z małej tabeli per typ (np. mat-inf, biol-chem, technik informatyk, kucharz); profil wyznacza 2 przedmioty punktowane i orientację (ścisła / przyrodnicza / humanistyczna).

### 2. Kandydaci — spójność przez cechy ukryte (E1-D13, E1-D25)

Każdy kandydat ma zdolność z ~ N(0, 1) i orientację o ~ N(0, I₃). Rozkład normalny zdolności oznacza tyle samo kandydatów powyżej i poniżej średniej. Cechy liczy się z z, orientacji i szumu:

- **E8 (E1-D27):** cecha ukryta (0,8·z + wkład orientacji + szum, wariancja 1) przesunięta o δ i zamieniona transformacją kwantylową na wynik ze skali centylowej CKE 2026: wynik = najmniejszy wynik %, którego centyl ≥ 100·Φ(cecha + δ). δ (≈0,46–0,49) dobrane tak, by średnia = średnia Rzeszowa;
- **oceny 2–6:** wynik ciągły zamieniony progami na ocenę tak, by zachować zadany rozkład ocen;
- **zachowanie:** słabo zależne od z;
- **osiągnięcia:** szansa rośnie z z; zawody „inne” (wysokie miejsce) lub konkurs kuratora (finalista/laureat, zakres tematyczny);
- **wolontariat, kryteria remisowe:** niezależne losowania z małym prawdopodobieństwem.

**Źródła E8:** skale centylowe i parametry CKE 2026 (kraj, arkusz standardowy, ok. 350–362 tys. uczniów; PDF-y i wyciąg `cke-e8-2026-centyle.json` w `data/zrodla/`) — źródło pierwotne. Średnie Rzeszowa (72,4 / 65,6 / 82,5) — wtórne (Mapa Wyników CIE przez portale). Kształt rozkładu dla Rzeszowa przyjęty jak krajowy (założenie). Definicja centyla („wynik taki sam lub niższy”) w dokumencie CKE nie jest podana — przyjęta.

| Przedmiot | CKE kraj: średnia / mediana / SD | Generator δ = 0 | Generator (Rzeszów), seed 0 |
| --- | --- | --- | --- |
| Polski | 65 / 67 / 19 | 63,4 / 67 / 19,9 | 72,1 / 76 / 17,5 |
| Matematyka | 55 / 57 / 28 | 53,1 / 53 / 27,8 | 65,1 / 70 / 26,3 |
| Angielski | 73 / 85 / 28 | 71,7 / 84,5 / 28,9 | 82,3 / 95 / 23,6 |

Przy δ = 0 średnie wychodzą o 1–2 pkt proc. niżej niż u CKE, bo centyle są publikowane jako liczby całkowite; przy kalibracji do Rzeszowa δ to kompensuje. Korelacje E8 między przedmiotami wychodzą 0,56–0,66 (CKE ich nie publikuje; 3,6% uczniów ma 90–100% ze wszystkich trzech — znak silnej dodatniej korelacji).

**Pozostałe parametry kandydatów są tymczasowe (E1-Z7):** oceny, zachowanie, osiągnięcia, wolontariat, kryteria remisowe — rozkładu ocen na świadectwie nie publikuje się.

Liczba kandydatów = 0,9 × liczba miejsc (w Rzeszowie 2026 zakwalifikowano 85% miejsc ogólnodostępnych).

### 3. Wnioski — model preferencji (E1-D26)

```
u(kandydat, oddział) = w_prestiż·prestiż − w_poziom·(prestiż − z)² + w_profil·dopasowanie + szum
```

- prestiż = pozycja oddziału na skali miejsc (kwantyl ważony pojemnością → N(0, 1)), więc jest na tej samej skali co z;
- kwadratowa kara: słaby uczeń nie celuje w szkoły elitarne, mocny nie wybiera najsłabszych;
- mała premia za prestiż (domyślnie 0,3) = typowa ambicja;
- dopasowanie = zgodność orientacji kandydata i profilu oddziału.

Kandydat wybiera 3 szkoły o najwyższej użyteczności (`max_szkol`), w każdej do 2 najlepszych oddziałów (`max_oddzialow_we_wniosku`), w blokach szkół (E1-D16). Data złożenia losowa w oknie 18.05–12.06.2026.

**Sprawdzenie (seed 1, scenariusz domyślny):** pierwsze wybory / miejsca — LO 1767/1756, technika 1553/1886, branżowe 79/135; najbardziej oblegany profil biol-chem (1,6 pierwszego wyboru na miejsce). Pierwsza wersja (prestiż liniowo, kara |prestiż − z|) dawała 80% pierwszych wyborów do LO — poprawione.

### Format wyjścia (E1-D23)

JSON `nabor/v0` (`src/nabor/io_json.py`): `format`, `meta` (wersja generatora, parametry scenariusza), `parametry`, `szkoly`, `oddzialy`, `kandydaci`, `wnioski`; enumy jako tekst, daty ISO 8601. `wczytaj()` odtwarza identyczny `Nabor` (test). Docelowy kontrakt dla silników w kontenerach (JSON Schema albo protobuf) — przy architekturze.

## Testy

`tests/test_generator.py` (10): walidacja bez błędów, determinizm seeda, liczba kandydatów, limit szkół we wniosku, zapis i odczyt JSON, odrzucenie nieznanego formatu, popyt bez skupienia na jednym typie szkoły, transformacja kwantylowa odtwarza krajowe średnie i mediany CKE.

## Do dodania (kolejne sesje)

| # | Co | Po co / uwagi |
| --- | --- | --- |
| 1 | ~~E8 z centyli CKE~~ (zrobione, v0.2). Pozostaje: rozkład ocen na świadectwie (brak danych publicznych — raport UM Rzeszowa, wniosek o informację publiczną), ew. kształt rozkładu E8 dla Rzeszowa/województwa (OKE „Lokalizacja”) | E1-D25; zastąpić E1-Z7 |
| 2 | Kalibracja preferencji na liczbie chętnych na miejsce z VULCAN (mediana ok. 4,8) i na progach | weryfikacja modelu preferencji |
| 3 | Olimpiady, laureaci i zwolnienia z E8 (art. 44zx) | pierwszeństwo laureatów |
| 4 | Wersje wniosku i runda uzupełniająca | E1-D18 |
| 5 | Strategia kandydata (wniosek dopasowany do szans, progi z lat poprzednich) | E1-D18; progi w trakcie naboru nieznane |
| 6 | Heterogeniczność rankingów jako jawny parametr | E1-D12; bez niej DA, TTC i SD dają ten sam wynik |
| 7 | Więcej profili i zestawów przedmiotów punktowanych (np. „max(biologia, chemia)” jak w Rzeszowie) | realizm rankingów |
| 8 | Scenariusze specjalne (ręcznie budowane sytuacje, skalowanie do dużych N) | eksperymenty |
| 9 | Docelowy kontrakt danych i uruchamianie w kontenerze | E1-D23 |
