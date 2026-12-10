# Plan pracy magisterskiej — todolista i stan

Żywy dokument: etapy pracy, stan wiedzy, problemy, postępy. Aktualizuj przy każdej zmianie.
Ostatnia aktualizacja: 2026-12-10
Rejestr decyzji, założeń i ograniczeń wszystkich etapów: [`DECYZJE.md`](DECYZJE.md).
Stan i zadania na następną sesję (z promptem startowym): [`NASTEPNA-SESJA.md`](NASTEPNA-SESJA.md).

## Etapy

### Etap 0 — Research i rozpoznanie problemu

- [X] Zebrać oficjalne zasady rekrutacji (akty prawne, kuratorium, Rzeszów) dla wybranego roku
- [X] Ustalić, co wiadomo publicznie o mechanizmie przydziału w systemie referencyjnym (VULCAN) - NIC nie wiadomo i nie ma publicznie dostępnych informacji, trzeba ustalić własne referencje i porownać kilka algorymtow w warunkach polskich
- [X] Przegląd literatury dziedziny: School Choice / matching, własności i metryki przydziału, praktyka wdrożeń (bez algorytmów)
- [X] Katalog algorytmów dla School Choice z publikacjami, własnościami i oceną akceptowalności (w tym etycznej)
- [ ] Odróżnić „wynik niesprawiedliwy, ale zgodny z regułami” od błędu mechanizmu — przykłady
- [ ] Wybór algorytmów istotnych dla założeń pracy (Rzeszów, polskie przepisy) — moja decyzja

Wynik: notatki z bibliografią (zweryfikowane fact-checkiem).

### Etap 1 — Prototypy (eksploracyjne)

- [X] Wybrać język/stos do poszczególnych modułów (decyzja) — Python + uv + pytest dla danych i analizy; silniki mogą być w innym języku (E1-D1)
- [X] Minimalny model danych: uczniowie, szkoły/oddziały, pojemności, preferencje, punkty — kandydat, szkoła, oddział, wniosek (`etap-1/model-*.md`, `src/nabor/model/`); religia/etyka usunięta (E1-D22)
  - [X] Kontener naboru (szkoły, oddziały, kandydaci, wnioski, parametry) — `etap-1/model-naboru.md` (E1-D21)
  - [ ] Model wyniku przydziału (`Przydzial`)
  - [X] Walidacja i testy modeli (E1-D8) — `etap-1/walidacja.md`; `uv run pytest` (razem z generatorem: 93 testy)
- [x] Prosty generator danych syntetycznych — `etap-1/generator.md` (v0.9, zakończony na razie — E1-D52); wzory i pokrętła: `etap-1/generator-wzory.md` (E1-D53)
  - [X] v0: szkoły (kalibracja Rzeszów 2026, E1-D24), kandydaci (cechy ukryte, E1-D13), wnioski (model preferencji E1-D26), zapis JSON (E1-D23)
  - [X] Wyniki E8 ze skali centylowej CKE 2026, przesunięte do średnich Rzeszowa (E1-D27)
  - [X] Rozkład ocen i zachowania — automatyczna kalibracja na udział wyróżnień (53%, od E1-D49: 54%; E1-D28, E1-Z8); brak danych publicznych o ocenach
  - [X] v0.3: wpisy na miejsce i popyt wg typu szkoły skalibrowane na VULCAN (E1-D30); osobny `seed_losowania` (E1-D31)
  - [X] v0.4: tytuły dające pierwszeństwo (2,1%, 90% kuratorium / 10% olimpiady) i zwolnienia z E8 (art. 44zx) (E1-D32–D34, E1-Z9)
  - [X] v0.5: model oddziału z pozycją „max” (E1-D38, E1-Z10), JSON `nabor/v1`, oddziały z rzeczywistych zestawów VULCAN 2026; pomiar zróżnicowania rankingów (P10)
  - [X] A7: pokrętło `waga_zdolnosci_w_ocenach` i miernik zróżnicowania rankingów w raporcie porównania (E1-D39, P11); scenariusz poza prawem odrzucony
  - [X] A2 (v0.6): wierna kopia Rzeszowa 2026 jako tryb domyślny, tryb losowy jako opcja (E1-D40, E1-Z11); porównanie oddział po oddziale (P12)
  - [X] v0.7: premia za popularność oddziałów dopasowana do VULCAN (E1-D41, P13) — popularność oddział po oddziale Spearman 0,98
  - [X] v0.8: rozkład ocen — parametr `oszczednosc_szostek`, domyślnie oszczędny (E1-D42, E1-D43, E1-Z12, P14); research rozkładu ocen bez danych empirycznych
  - [X] v0.9: wyróżnienia wg typu szkoły — `zgodnosc_ocen_z_e8` = 0,7, przybliżony przydział jako miernik (E1-D44, E1-D45, P15)
  - [X] Dopasowanie przyjętych wg typu szkoły (E1-D46, P16): BS 0,7% wyróżnień / 70 pkt, T 27% / 122, LO 84% / 160
  - [X] Szóstki w łatwych przedmiotach u zdolniejszych (E1-Z13, E1-Z14, E1-D47, P17): BS 0,4% / 63,6 pkt, T 26,3% / 119, LO 84,9% / 160; same piątki 0,2%
  - [ ] Zbadać wypełnienie miejsc: VULCAN LO 89% / T 83% / BS 57%, generator 99% / 71% / 35% — hipoteza: „zakwalifikowani” po odpływie (np. VI LO biol-chem 619 chętnych, 49 zakwalifikowanych na 68 miejsc) (P15, P16)
  - [ ] Po silniku i module reguł: A6 (wersje wniosku z progami z lat poprzednich, runda uzupełniająca tylko dla nieprzyjętych — E1-D36) po silniku i module reguł — tryb „wierna kopia Rzeszowa 2026” jako domyślny
  - [X] Porównanie z danymi rzeczywistymi — `etap-1/porownania-historia.md`, `etap-1/porownanie-generator-rzeczywistosc.md`
  - [ ] Rozbudowa: olimpiady i zwolnienia, wersje wniosków i runda uzupełniająca, strategia kandydata, heterogeniczność rankingów jako parametr (E1-D12)
- [ ] Szybkie implementacje 1–3 mechanizmów do porównania
- [ ] Ręcznie przeliczone małe przykłady jako testy

Wynik: działający prototyp „na brudno” + wnioski, co ma sens.

### Etap 2 — Co i jak mierzyć

- [ ] Lista metryk: justified envy, efektywność Pareto, ranga przydziału, nieprzydzieleni, podgrupy
- [ ] Definicja każdej metryki + przykład policzony ręcznie
- [ ] Scenariusze danych syntetycznych i liczba powtórzeń
- [ ] Metryki wydajności: czas, pamięć, skalowanie

Wynik: dokument metryk i plan eksperymentów.

### Etap 3 — Ścisła definicja problemu

- [ ] Spisać przyjęte reguły przydziału (priorytety, kryteria, remisy) — zatwierdzić z promotorem
- [ ] Wybrać mechanizm referencyjny i porównywane algorytmy (uzasadnienie + ograniczenia)
- [ ] Spisać założenia i ograniczenia modelu

Wynik: zamknięty zakres pracy zaakceptowany przez promotora.

### Etap 4 — Implementacja finalna i pomiary

- [ ] Architektura prototypu (moduły, formaty wejścia/wyjścia)
- [ ] Implementacja wybranych mechanizmów + testy poprawności i własności
- [ ] Moduł metryk i pomiaru wydajności
- [ ] Uruchomienie eksperymentów (powtarzalnie: komenda + seed)
- [ ] Analiza wyników, tabele i wykresy

Wynik: kod, surowe wyniki, opracowanie wyników.

### Etap 5 — Praca finalna

- [ ] Konspekt rozdziałów — uzgodnić z promotorem
- [ ] Rozdziały: wstęp/kontekst, teoria, model, implementacja, eksperymenty, wnioski
- [ ] Bibliografia + fact-check całości
- [ ] Poprawki po recenzji promotora
- [ ] Formalności: oddanie, antyplagiat, przygotowanie do obrony

## Stan wiedzy

### Ustalone

- Temat pracy magisterskiej: "Prototyp systemu elektronicznej rekrutacji do szkół średnich"; finalny temat.
- Podejście: algorytmiczne i implementacyjne, nacisk na skalowalność; bez UI i bez systemu produkcyjnego.
- Dane syntetyczne, generowane (silnik generowania do utworzenia).
- Iteracyjne podejście implementacji - prototyp wyskaluje się do finalnego projektu po zmianach w trakcie tworzenia.
- Mechanizm VULCAN jest nieznany; referencja będzie założeniem wyboru (E0-D3).
- Stos dla danych i analizy: Python + uv + pytest (E1-D1).
- Zakres modelu: tylko oddziały ogólnodostępne, kandydaci bez orzeczeń o potrzebie kształcenia specjalnego (E1-O6, E1-Z4).
- Silnik rozgrywa rundę główną i uzupełniające; wniosek zmienia się w trakcie naboru (E1-D18).
- Remisy: każdy oddział ma listę kryteriów ex-aequo jak w VULCAN (także spoza ustawy), stosowaną kolejno; po jej wyczerpaniu losowanie zamiast decyzji komisji — ograniczenie systemu (E1-D20, E1-Z6, E1-O7).

### Niewiadome

- zakres tematu po rozmowie etapie 3.
- Którą referencję przyjąć (np. DA, IA) — `etap-0/obserwacje-0.2-referencja-i-metryki.md` §6.
- Aktualne zasady punktacji i pierwszeństwa (do weryfikacji w oficjalnych źródłach - po etapie 0).
- Język silników przydziału i format kontraktu dane–silnik (architektura).
- Progi: w trakcie naboru nieznane (pojawiają się na listach 14.07 i 20.07, art. 158 ust. 4 PO); progi z lat 2021–2026 są w module VULCAN `rzeszow-stat.edu.com.pl` — źródło do kalibracji generatora i strategii kandydatów.
- Czy przyjęty w rundzie głównej może uczestniczyć w postępowaniu uzupełniającym — przepisy milczą.
- Zawężenie tematu gdy rozrośnie się praca.
- Przyjęte reguły rekrutacji i mechanizm referencyjny - po etapie 0.

## Problemy / blokery

- (brak wpisów)

## Decyzje do podjęcia z promotorem

- **Hipoteza z pomiaru P10 (2026-12-10, eksploracyjna):** rankingi oddziałów w Rzeszowie są prawie wspólne (Spearman ≥ 0,99 na przybliżonych punktach), więc przypadki „słabszy dostał lepszą szkołę” mogą wynikać głównie z pierwszeństwa laureatów, limitu 3 szkół i układania list, mechanizmu referencyjnego lub rundy uzupełniającej, a nie ze zróżnicowania rankingów. Ma to wpływ na wybór algorytmów do porównania. Szczegóły: `etap-1/porownania-historia.md` P10.

- (brak wpisów)

## Dziennik postępów

- 2026-12-02 — przygotowane repo: agenci i skille Claude Code; prezentacja założeń dla promotora.
- 2026-12-09 — weryfikacja przepisów do modelu (fact-check na PDF z Dz.U.); projekt uv `nabor`; modele kandydata, szkoły/oddziału, wniosku i kontener naboru; walidacja (21 reguł prawnych i powiązań) i 50 testów pytest; rejestr `DECYZJE.md`; research + fact-check remisów i progów w Rzeszowie (portal naboru, 181 oddziałów, ok. 40 regulaminów); poprawki w `etap-0-wyniki.md` (art. 131 ust. 2, §3, art. 154 ust. 4, odesłania do decyzji etapu 1). Generator v0 (`python -m nabor.generator`): kalibracja szkół na statystykach VULCAN Rzeszów 2026, model preferencji, zapis JSON `nabor/v0`; usunięta religia/etyka; E8 z centyli CKE 2026 (transformacja kwantylowa, E1-D27); 60 testów. Porównania generatora z VULCAN/CKE: skrypt `python -m nabor.generator.porownanie`, raport i historia (P1–P7) w `etap-1/porownania-historia.md`; rozbieżność: wyróżnienia 21% vs 56%.
- 2026-12-10 — generator v0.3: oceny kalibrowane automatycznie na udział wyróżnień (53%, E1-D28/Z8), losowa liczba oddziałów na szkołę we wniosku i `waga_prestizu` 1,2 (wpisy na miejsce 6,0 vs 6,07; popyt LO/T/BS zgodny z VULCAN, E1-D30), `seed_losowania` (E1-D31); kolejność dalszych prac nad generatorem (E1-D29); porównanie P8; 62 testy. Zasada dokumentowania decyzji dopisana do `CLAUDE.md`. A5 (v0.4): tytuły z pierwszeństwem i zwolnienia z E8 (E1-D32–D34, E1-Z9); research podziału laureatów (`agent-outputs/research/2026-12-10-laureaci-olimpiady-kuratorium.md`); porównanie P9; 66 testów. Art. 44j uso zweryfikowany w tekście aktu (`agent-outputs/fact-check/2026-12-10-art-44j-uso.md`) i wdrożony: ocena 6 z przedmiotu tytułu dla laureatów konkursów przedmiotowych kuratora i laureatów/finalistów olimpiad (E1-D35); 67 testów. Reguła walidacji `K_44J_BRAK_CELUJACEJ` (art. 44j); decyzja A6: przyjęty w rundzie głównej nie bierze udziału w uzupełniającej (E1-D36); 71 testów. A6 przesunięte po silnik (E1-D37). A7 krok 1–3 (E1-D38): pozycje „max” w modelu oddziału, JSON v1, generator v0.5 z rzeczywistymi oddziałami VULCAN, pomiar P10 (rankingi prawie wspólne); 78 testów. A7 zakończone: parametr `waga_zdolnosci_w_ocenach` i miernik zróżnicowania rankingów (E1-D39, P11); 79 testów. A2 (v0.6): wierna kopia Rzeszowa 2026 domyślnie (E1-D40, E1-Z11), korelacja popularności oddziałów z VULCAN 0,72 (P12); 82 testy. Generator — zadania A zakończone poza A6 (po silniku). v0.7: premia za popularność oddziałów (E1-D41, skrypt `kalibruj_popularnosc`, P13: Spearman 0,98); oddział = grupa rekrutacyjna 9–102 miejsc (`model-szkoly.md`); 85 testów. v0.8: research rozkładu ocen w SP (brak danych publicznych); `oszczednosc_szostek` (domyślnie oszczędny: 3,6% szóstek, 22% uczniów z ≥ 1 szóstką), przesunięcia przedmiotów (E1-D43, E1-Z12, P14); 88 testów. Raport rozkładu ocen (`nabor.generator.raport_ocen`, HTML): w v0.8 9% kandydatów ma same piątki, 34% tylko 4 i 5 — do decyzji (`waga_zdolnosci_w_ocenach`); 89 testów. v0.9: wyróżnienia wśród przyjętych wg typu (VULCAN LO 89 / T 27 / BS 0%) — parametr `zgodnosc_ocen_z_e8` = 0,7, przybliżony przydział w raporcie porównania (E1-D44, E1-D45, P15); 91 testów. E1-D46: przeszukiwanie parametrów pod przyjętych wg typu szkoły (P16) — kształt ocen 5/16/21/57,5/0,5%, r = 0,85, cel wyróżnień 56%; BS 0,7% wyróżnień, T 27%, LO 84%; wypełnienie niedopasowane (odpływ po kwalifikacji w VULCAN — hipoteza). E1-D47: religia pominięta (E1-Z13); szóstki skupione w łatwych przedmiotach u zdolniejszych, cięższy dolny ogon w głównych (E1-Z14, P17) — najlepsze dopasowanie do VULCAN; 92 testy. E1-D48: szóstki w przedmiotach głównych ok. 9% (P18); udział ocen 2–4 ograniczony do ok. 27% przez 56% wyróżnień. E1-D49: cel wyróżnień 54% kandydatów (≈ 56,7% przyjętych, VULCAN 56,1%); mediana średniej ucznia 4,88. E1-D50: zachowanie powiązane z ocenami, mniej szóstek z łatwych, r = 0,8, E8 z Rzeszowa (P19): punkty przyjętych LO / T / BS 159 / 118 / 63 (VULCAN 160 / 116 / 63), mediana średniej 4,82. E1-D51: raport ocen z porównaniem E8 a średnia ocen (93 testy). E1-O8: mediana średniej 4,82 ograniczona udziałem wyróżnień (P20). E1-D52: etap generatora zakończony na razie (v0.9); wyróżnienia 54%, mediana 4,82 zaakceptowana; następnie część B. E1-D53: dokument wzorów generatora `etap-1/generator-wzory.md` (żywy); poprawione nieaktualne wartości w `generator.md`.
