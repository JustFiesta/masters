# Etap 0 — plan: research i rozpoznanie problemu

Plan wykonania etapu 0 z `docs/PLAN-PRACY.md`. Status: **Zatwierdzony** (2026-12-02).

## Ustalenia wejściowe

- Lata rekrutacji: **2026/2027** i **2027/2028**, z zestawieniem zmian między nimi. Jeśli dokumenty na 2027/2028 nie są jeszcze opublikowane, odnotowujemy to jako niewiadomą.
- Zasięg: przepisy ogólnopolskie + województwo podkarpackie i Rzeszów.
- Literatura: kanon, około 10 kluczowych publikacji, krótkie notatki i słowniczek.
- Notatki robocze trafiają do `agent-outputs/` (poza gitem). Zweryfikowane podsumowania trafiają do `docs/etap-0/`.
- Każde podsumowanie przechodzi przez `fact-checker`, zanim trafi do `docs/etap-0/`.

## Zadania

### 0.1 Zasady rekrutacji
Agent: `researcher` → `fact-checker`
- Ustawa Prawo oświatowe: przepisy o rekrutacji do szkół ponadpodstawowych, w wersji obowiązującej w danym roku.
- Rozporządzenie o przeliczaniu na punkty (egzamin, oceny, świadectwo z wyróżnieniem, osiągnięcia, wolontariat).
- Zarządzenie Podkarpackiego Kuratora Oświaty: terminy i lista konkursów.
- Rzeszów: informacje organu prowadzącego, liczba wyborów (szkół i oddziałów), etapy rekrutacji, w tym uzupełniająca.
- Kluczowe do modelu: priorytety (np. laureaci, kolejność przyjęć), kryteria rozstrzygania remisów, kryteria kwalifikacji (np. predyspozycje, sprawdziany), co dzieje się z niepotwierdzoną wolą.

Wynik: `docs/etap-0/zasady-rekrutacji.md` z tabelą reguł, źródłem przy każdej regule i różnicami 2026/27 ↔ 2027/28.

### 0.2 Mechanizm systemu referencyjnego
Agent: `researcher` → `fact-checker`. Rozpoczęcie po wstępnych wynikach 0.1.
- Ustalić, jaki system/operator obsługuje nabór w Rzeszowie (nie zakładamy VULCAN, sprawdzamy).
- Publiczne materiały operatora: podręczniki dla kandydata i komisji, opisy przydziału („najwyższa preferencja, do której kandydat się kwalifikuje” itp.).
- Każde twierdzenie oznaczamy: potwierdzone w dokumentacji / wywnioskowane / niewiadome. Nie przypisujemy systemowi DA bez dowodu.

Wynik: `docs/etap-0/mechanizm-referencyjny.md`.

### 0.3 Przegląd literatury dziedziny
Agent: `researcher` → `fact-checker`. Może iść równolegle z 0.1.
Cel: poznać dziedzinę (matching / School Choice / mechanism design) jako całość, **bez** przeglądu konkretnych algorytmów. Algorytmy są przedmiotem 0.4.
- Jak literatura formułuje problem: uczniowie, szkoły i oddziały, pojemności, preferencje, priorytety, kryteria kwalifikacji, remisy; warianty, np. jedno- i wieloetapowy nabór, ograniczona długość list.
- Jakie własności przydziału bada się i dlaczego: stabilność / brak justified envy, efektywność Pareto, odporność na manipulację, przejrzystość. Jakie są znane kompromisy i twierdzenia o niemożności.
- Jak mierzy się sprawiedliwość i efektywność w badaniach empirycznych i symulacyjnych: jakie metryki, jakie dane syntetyczne, jakie rozkłady preferencji.
- Praktyka: które systemy naboru (miasta, kraje) opisano w literaturze, co zmieniano i dlaczego, jakie problemy zgłaszali kandydaci i władze.
- Prace przeglądowe i podręczniki (surveye, handbooki) jako mapa dziedziny.
- Polski kontekst: prace naukowe lub raporty o rekrutacji do szkół ponadpodstawowych w Polsce, jeśli istnieją.

Wynik: `docs/etap-0/literatura.md` (mapa dziedziny: główne nurty, kluczowe prace, otwarte problemy, notatka na pozycję: problem, wynik, założenia, ograniczenia) i `docs/etap-0/slowniczek.md` (pojęcia dziedziny przystępnie, z przykładami).

### 0.4 Katalog algorytmów dla problemu School Choice
Agent: `researcher` → `fact-checker` (fact-checker sprawdza też opisy kroków algorytmów i przypisane im własności). Rozpoczęcie po 0.3: wyszukiwanie algorytmów opiera się na mapie dziedziny i własnościach z 0.3 oraz na regułach z 0.1.
Cel: znaleźć algorytmy istotne dla problemu z tematu pracy, czyli takie, które mogą ograniczyć sytuacje „uczeń z niższym wynikiem dostaje lepszą szkołę” bez łamania obowiązujących reguł. Lista poniżej to punkt startowy. Wyszukiwanie ma być otwarte, a algorytmy spoza listy dopisujemy z uzasadnieniem.
Kandydaci do sprawdzenia (lista robocza, nie wybór do implementacji):
- DA, wersja z propozycjami kandydatów (student-proposing).
- Mechanizm bostoński / Immediate Acceptance.
- Serial dictatorship: przydział w kolejności jednego wspólnego rankingu. Do sprawdzenia, czy przy wspólnym rankingu punktowym daje to samo co DA i czy polskie punkty są wspólne dla wszystkich oddziałów, czy liczone per oddział.
- TTC.
- EADA (Kesten) i jego uproszczenia.
- Warianty z remisami: łamanie remisów (jedno- vs wielo-loteryjne), stable improvement cycles (Erdil & Ergin).
- Mechanizmy „równoległe” / wieloetapowe, np. chiński mechanizm równoległy. Sprawdzić, czy odpowiadają naborowi z rundą uzupełniającą.
- Optymalizacja całego przydziału (ILP, np. minimalizacja sumy rang) z ograniczeniami stabilności lub bez nich.

Dla każdego algorytmu karta:
- publikacja źródłowa (zweryfikowane dane bibliograficzne);
- działanie w 3–5 zdaniach i mały przykład;
- własności: stabilność / brak justified envy, efektywność Pareto, odporność na manipulację (strategy-proofness), złożoność;
- **akceptowalność w polskim kontekście**: czy respektuje pierwszeństwo wynikające z przepisów (z 0.1), czy da się go wyjaśnić kandydatom i rodzicom, problemy etyczne i społeczne udokumentowane w literaturze lub praktyce.

Przykład kwestii etycznej do zbadania przy TTC: TTC pozwala uczniom „wymieniać się” priorytetami. Uczeń może dostać miejsce w szkole, w której inny uczeń miał wyższy priorytet, więc TTC nie gwarantuje braku justified envy. W literaturze opisywano, że ten „handel priorytetami” był jednym z argumentów przeciw TTC przy reformie naboru w Bostonie (do potwierdzenia w źródle: prace Abdulkadiroğlu, Pathak, Roth, Sönmez o Boston Public Schools, ok. 2005–2006). Uwaga: w TTC nie ma sprzedaży miejsc za pieniądze. Problemem jest wymiana priorytetów z pominięciem kandydatów z wyższym wynikiem. Karta ma rzetelnie opisać, na czym ten zarzut polega i jak poważny jest w świetle polskich przepisów.

Publikacje źródłowe do weryfikacji (lista robocza, dane bibliograficzne do potwierdzenia): Gale & Shapley (1962), Shapley & Scarf (1974), Balinski & Sönmez (1999), Abdulkadiroğlu & Sönmez (2003), Ergin & Sönmez (2006), Pathak & Sönmez (2008), Erdil & Ergin (2008), Abdulkadiroğlu, Pathak & Roth (2009), Kesten (2010), Tang & Yu (2014).

Wynik: `docs/etap-0/algorytmy.md` z kartami algorytmów, tabelą porównawczą własności i krótką rekomendacją, które algorytmy warto prototypować w etapie 1 (decyzja należy do autora).

### 0.5 Wynik niesprawiedliwy a zgodny z regułami
Agent: `statystyk` → `fact-checker`. Rozpoczęcie po 0.1–0.4.
- Katalog 4–6 małych, ręcznie przeliczonych scenariuszy (3–5 uczniów, 2–3 szkoły), w których uczeń z niższym wynikiem dostaje „lepszą” szkołę. Przy każdym klasyfikacja:
  - zgodne z regułami, ale odbierane jako niesprawiedliwe (np. uczeń nie wpisał szkoły; kryteria kwalifikacji; laureat);
  - skutek własności mechanizmu (np. mechanizm bostoński, kolejność list);
  - potencjalny błąd lub uzasadniona zazdrość względem przyjętych reguł.
- Każdy scenariusz ma odnośniki do reguł z 0.1, pojęć z 0.3 i algorytmów z 0.4. Ten sam przykład przeliczamy kilkoma mechanizmami, np. DA, mechanizmem bostońskim i TTC.

Wynik: `docs/etap-0/scenariusze.md`.

### 0.6 Wybór algorytmów do pracy (krok końcowy)
Decyduje: **autor**. Claude przygotowuje materiał decyzyjny, a `fact-checker` sprawdza uzasadnienia. Rozpoczęcie po 0.1–0.5.
Nie porównujemy wszystkich znalezionych algorytmów, tylko te istotne dla założeń pracy: Rzeszów, polskie przepisy, problem z tematu.
- Kryteria wyboru, ustalane przez autora przed wyborem. Propozycje:
  - zgodność z polskimi regułami pierwszeństwa (0.1);
  - adekwatność do obserwowanego problemu i scenariuszy (0.5);
  - wartość porównawcza względem mechanizmu referencyjnego (0.2);
  - akceptowalność etyczna i możliwość wyjaśnienia kandydatom;
  - wykonalność implementacji w ramach pracy.
- Materiał decyzyjny: krótka tabela kandydatów z 0.4 względem kryteriów, z rekomendacją i jej uzasadnieniem.
- Decyzja autora: lista wybranych algorytmów, w tym mechanizm bazowy, oraz lista odrzuconych z jednozdaniowym powodem odrzucenia.

Wynik: `docs/etap-0/wybor-algorytmow.md` (status: `Zaakceptowany` dopiero po decyzji autora), będący wejściem do etapu 1. Wybór można omówić z promotorem.

## Kolejność

```
0.1 ───────> 0.2 ──────┐
 └──────────┐           │
0.3 ───────> 0.4 ──────┴─> 0.5 ─> 0.6 (decyzja autora) ─> podsumowanie etapu
```

## Zakończenie etapu 0

- [ ] 6 dokumentów wynikowych (+ słowniczek) w `docs/etap-0/`, każdy po fact-checku.
- [ ] Wybór algorytmów (0.6) zaakceptowany przez autora.
- [ ] Aktualizacja „Stan wiedzy”, „Problemy” i „Decyzje do podjęcia z promotorem” w `docs/PLAN-PRACY.md`.
- [ ] Lista pytań do promotora: reguły do przyjęcia w modelu, mechanizm referencyjny.

## Punkty kontrolne z autorem

Po każdym zadaniu (0.1–0.6) krótkie podsumowanie do akceptacji, zanim dokument trafi do `docs/etap-0/` i zanim ruszy zadanie zależne.

## Ryzyka

- Dokumentacja operatora naboru może być niepubliczna. Wtedy 0.2 kończy się opisem obserwowalnych reguł i listą niewiadomych.
- Dostęp do pełnych tekstów publikacji może być ograniczony (paywall). Wtedy werdykt brzmi „niezweryfikowane”, a pozycja zostaje oznaczona do sprawdzenia w bibliotece UR.
- Dokumenty na 2027/2028 mogą jeszcze nie istnieć. Zgodnie z wyborem autora odnotowujemy to jako niewiadomą.
