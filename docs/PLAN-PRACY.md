# Plan pracy magisterskiej — todolista i stan

Żywy dokument: etapy pracy, stan wiedzy, problemy, postępy. Aktualizuj przy każdej zmianie.
Ostatnia aktualizacja: 2026-12-02

## Etapy

### Etap 0 — Research i rozpoznanie problemu

- [X] Zebrać oficjalne zasady rekrutacji (akty prawne, kuratorium, Rzeszów) dla wybranego roku
- [X] Ustalić, co wiadomo publicznie o mechanizmie przydziału w systemie referencyjnym (VULCAN) - NIC nie wiadomo i nie ma publicznie dostępnych informacji, trzeba ustalić własne referencje i porownać kilka algorymtow w warunkach polskich
- [X] Przegląd literatury dziedziny: School Choice / matching, własności i metryki przydziału, praktyka wdrożeń (bez algorytmów)
- [X] Katalog algorytmów dla School Choice z publikacjami, własnościami i oceną akceptowalności (w tym etycznej)
- [] Odróżnić „wynik niesprawiedliwy, ale zgodny z regułami” od błędu mechanizmu — przykłady
- [] Wybór algorytmów istotnych dla założeń pracy (Rzeszów, polskie przepisy) — moja decyzja

Wynik: notatki z bibliografią (zweryfikowane fact-checkiem).

### Etap 1 — Prototypy (eksploracyjne)

- [X] Wybrać język/stos do poszczególnych modułów (decyzja)
- [X] Minimalny model danych: uczniowie, szkoły/oddziały, pojemności, preferencje, punkty
- [ ] Prosty generator danych syntetycznych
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

### Niewiadome

- zakres tematu po rozmowie etapie 3.
- Mechanizm przydziału w systemie referencyjnym (nie zakładamy DA - po etapie 0).
- Aktualne zasady punktacji i pierwszeństwa (do weryfikacji w oficjalnych źródłach - po etapie 0).
- Język i stos technologiczny.
- Zawężenie tematu gdy rozrośnie się praca.
- Przyjęte reguły rekrutacji i mechanizm referencyjny - po etapie 0.

## Problemy / blokery

- (brak wpisów)

## Decyzje do podjęcia z promotorem

- (brak wpisów)

## Dziennik postępów

- 2026-12-02 — przygotowane repo: agenci i skille Claude Code; prezentacja założeń dla promotora.
