# Etap 0 — wyniki: reguły rekrutacji, literatura, algorytmy, metryki

Data: 2026-12-02. Status: wersja robocza do zatwierdzenia przez autora i promotora.
Źródła scalone: `docs/etap-0/zasady-rekrutacji.md` (zaakceptowane), `docs/etap-0/literatura.md` (zaakceptowane), `docs/etap-0/slowniczek.md` (zaakceptowane), `agent-outputs/research/2026-12-02-algorytmy.md` (robocze, po poprawce). Ten dokument nie dodaje nowych źródeł. Oznaczenia pewności są z plików źródłowych: [POTWIERDZONE], [ZE STRESZCZENIA], [WTÓRNE], [HIPOTEZA], [NIEWIADOMA], [WNIOSEK] (wniosek własny z przytoczonych reguł).

---

## 0. Status i zakres

Etap 0 jest zrobiony częściowo. Reguły punktowania i etapów naboru 2026/27 w województwie podkarpackim są spisane z aktów i zarządzeń. Literatura i katalog algorytmów są spisane, ale większość własności pochodzi ze streszczeń, a nie z pełnych tekstów. Otwarte pozostają: mechanizm przydziału w systemie referencyjnym (0.2), scenariusze wyniku niesprawiedliwego zgodnego z regułami (0.5) oraz wybór algorytmów (0.6). Reguły 2027/28 są znane tylko w zakresie harmonogramu egzaminu i obowiązku wydania zarządzenia.

Stan pozycji todo z `docs/PLAN-PRACY.md`, etap 0:

| Nr | Pozycja | Stan | Uwagi |
|---|---|---|---|
| 0.1 | Zebrać oficjalne zasady rekrutacji (akty, kuratorium, Rzeszów) | częściowo | Rozp. 464 i PO (rozdz. 6) przeczytane. ZPKO1 (2026/27) w źródle pierwotnym. Brak aktu organu prowadzącego Rzeszowa. Brak zarządzenia na 2027/28 (stan 2026-12-02). |
| 0.2 | Mechanizm przydziału w systemie referencyjnym (VULCAN) | zamknięte jako niewykonalne (E0-D3, `docs/DECYZJE.md`) | Są tylko cytaty z regulaminu I LO (pkt IV.4 g–h) i strony powiatu. Operator w Rzeszowie: potwierdzenie autora. Brak dokumentacji operatora; referencja będzie założeniem wyboru. |
| 0.3 | Przegląd literatury (School Choice, własności, praktyka) | częściowo | Pełne teksty 5 pozycji (wg fact-checku). Pozostałe pozycje ze streszczeń lub rekordów. Literatura polska: 2 pozycje. |
| 0.4 | Katalog algorytmów z publikacjami, własnościami i akceptowalnością | zrobione (robocze) | Akceptowalność to wnioski własne, nie opinia prawna. Pełne teksty części prac nieczytane. |
| 0.5 | Odróżnić „wynik niesprawiedliwy, ale zgodny z regułami” od błędu mechanizmu (przykłady) | nie zrobione | Przykłady na poziomie mechanizmów (algorytmy 3.1–3.7) istnieją. Brak scenariuszy na polskich regułach. |
| 0.6 | Wybór algorytmów istotnych dla pracy | nie zrobione | Decyzja autora (sekcja 11). |

---

## 1. Problem w skrócie

- **Uczeń (kandydat)** ma wynik punktowy liczony osobno dla każdego oddziału, do którego się ubiega. Składa wniosek z listą do **3 szkół** (art. 156 ust. 1 PO), uporządkowaną od najbardziej do najmniej preferowanej (art. 156 ust. 2). W każdej szkole wskazuje **oddział** (art. 150 ust. 1 pkt 5–6). Ranking oddziałów w szkole to praktyka systemu, nie przepis.
- **Szkoła** ma jeden lub kilka **oddziałów** z **pojemnością** (liczbą miejsc). Liczbę przyjętych określa dyrektor, parametr wejściowy (regulamin I LO, pkt IV.13 — [WTÓRNE]).
- **Priorytety** wynikają z reguł, nie z „chęci” szkoły: (a) pierwszeństwo ustawowe laureatów i finalistów (art. 132), (b) punkty (art. 134 ust. 2), (c) etapy remisów (art. 134 ust. 3–4, art. 131 ust. 2–3).
- **Kryteria kwalifikacji** określają, czy kandydat jest w ogóle rozpatrywany: np. próg sprawdzianu w oddziale dwujęzycznym (art. 140) lub sprawdzian predyspozycji (art. 134 ust. 5).
- **Remisy** rozstrzygają kolejne etapy (sekcja 6).
- **Przebieg** (sekcja 5): wniosek → weryfikacja → lista zakwalifikowanych → potwierdzenie woli → lista przyjętych → wolne miejsca → postępowanie uzupełniające.

Trzy warstwy, które trzeba rozdzielać: **preferencje** kandydata (co wpisał), **priorytety** (reguły: punkty, pierwszeństwa, remisy) i **kwalifikacja** (próg). Wynik punktowy nie jest tym samym co priorytet: laureat olimpiady jest przyjmowany w pierwszej kolejności niezależnie od punktów (art. 132).

---

## 2. Punktacja

Podstawa: rozporządzenie MEN z 3.04.2025 (Dz.U. 2025 poz. 464), zmienione tylko w §10 pkt 1 lit. c przez Dz.U. 2026 poz. 1008 (zadania komisji, bez zmian punktów) [POTWIERDZONE]. Ustawa: Prawo oświatowe (PO), tekst jednolity Dz.U. 2026 poz. 820; rozdz. 6 odczytany [POTWIERDZONE].

### 2.1 Składowe dla szkół z art. 134 PO

| Składowa | Reguła | Limit | Źródło | Per oddział? |
|---|---|---|---|---|
| Egzamin ósmoklasisty | wynik w % × 0,35 (j. polski), × 0,35 (matematyka), × 0,30 (j. obcy nowożytny) | 100 (wynika z rachunku; §3 podaje tylko mnożniki) | rozp. 464 §3 | nie (wspólne) |
| Oceny na świadectwie | za każdą z 4 punktowanych ocen: celujący 18, bardzo dobry 17, dobry 14, dostateczny 8, dopuszczający 2. Punktowane: j. polski, matematyka i 2 zajęcia wskazane przez dyrektora **dla oddziału** | 72 | rozp. 464 §4; PO art. 134 ust. 2 pkt 2; art. 154 ust. 4 pkt 3 | **tak** (2 z 4 przedmiotów) |
| Świadectwo z wyróżnieniem | 7 pkt | 7 | rozp. 464 §5 | nie |
| Osiągnięcia (konkursy, tytuły) | §6 ust. 1 pkt 1–4: konkursy przedmiotowe, tematyczne, interdyscyplinarne — od 3 do 10 pkt zależnie od zasięgu i tytułu; pkt 5: inne zawody wiedzy, artystyczne, sportowe — międzynarodowy 4, krajowy 3, wojewódzki 2, powiatowy 1. Przy kilku osiągnięciach z tych samych zawodów, szczebla i zakresu liczy się najwyższe (§6 ust. 2) | 18 łącznie | rozp. 464 §6 ust. 1–2 | nie |
| Aktywność społeczna, wolontariat | 3 pkt | 3 | rozp. 464 §7 | nie |

**Maksimum: 100 + 72 + 7 + 18 + 3 = 200 pkt** (szkoły z art. 134). Zgodne z regulaminem ZSCKR Rzemień (pkt II.1) [WTÓRNE] i z tekstem rozp. 464 [POTWIERDZONE: fact-check 2026-12-09, PDF z Dz.U.]. Pełna tabela §6 ust. 1 pkt 1–5 jest w `agent-outputs/fact-check/2026-12-09-weryfikacja-model-kandydata.md`. Zakres „od 3 do 10 pkt” dotyczy pkt 1–4; łącznie z pkt 5 zakres to 1–10 pkt.

### 2.2 Zwolnieni z egzaminu (§8 rozp. 464)

- **Zwolnieni z całego egzaminu** (art. 44zw ust. 2 i 4 uso): oceny z j. polskiego i matematyki przeliczane po 35/30/25/15/10 pkt (celujący…dopuszczający); z j. obcego po 30/25/20/10/5; dla j. obcego bierze się wyższą ocenę (§8 ust. 1 i 3). Maksimum nadal 100.
- **Zwolnieni z przedmiotu** (art. 44zz ust. 2 uso, przypadki losowe lub zdrowotne): ust. 2 odsyła do sposobu z ust. 1.
- **Nieobjęci §8:** uczeń z art. 44zw ust. 1 uso (nie przystępuje do egzaminu) — sposób liczenia nieustalony [NIEWIADOMA]. **Laureaci i finaliści olimpiad** nie są w §8: zwolnienie z przedmiotu wynika z art. 44zx ust. 1 uso, a zwolnienie oznacza najwyższy wynik (art. 44zx ust. 3), czyli 100% → 35 pkt (polski, matematyka) lub 30 pkt (j. obcy) [POTWIERDZONE].

### 2.3 Oddziały dwujęzyczne (art. 140 PO)

Punktacja z art. 140 ust. 1 i ust. 3 pkt 1–5 PO; przy języku obcym liczy się wyższa ocena. Rozp. 464 §1 pkt 1 obejmuje art. 140 ust. 3 pkt 1 i 3–5, **nie pkt 2** (skala sprawdzianu kompetencji językowych nie jest tu ustalona). Przykład z UR: sprawdzian 50 pkt (40 pisemny + 10 ustny), próg 40%, łącznie **250 pkt**, 3 oceny językowo-matematyczne i 1 wskazana przez dyrektora [POTWIERDZONE w tekście regulaminu UR]. Skala sprawdzianu w innych szkołach: [NIEWIADOMA].

### 2.4 Oddziały z predyspozycjami

Sprawdzian uzdolnień kierunkowych (art. 134 ust. 5, zgoda ministra). Jego skala punktowa nie jest w materiale źródłowym [NIEWIADOMA].

### 2.5 Gdzie skala się zmienia

- Szkoła standardowa (art. 134): 200 pkt.
- Oddział dwujęzyczny z przykładu UR: 250 pkt (dochodzi sprawdzian 50 pkt).
- Oddział z predyspozycjami: skala sprawdzianu nieustalona [NIEWIADOMA].
- Zwolnieni z całego egzaminu (§8): ten sam maksymalny wynik egzaminowy (100), ale inna tabela przeliczeń.

### 2.6 Przykład testowy: 156,5 pkt (przeliczony ponownie)

Dane wymyślone; stawki z rozp. 464.

1. Egzamin: polski 80% × 0,35 = 28,0; matematyka 70% × 0,35 = 24,5; j. angielski 90% × 0,30 = 27,0. Suma **79,5** (maks. 100).
2. Oceny (4 zajęcia): polski bdb 17 + matematyka db 14 + angielski bdb 17 + biologia db 14 = **62** (maks. 72). Biologia jako zajęcia wskazane przez dyrektora dla tego oddziału.
3. Świadectwo z wyróżnieniem: **7**.
4. Osiągnięcie: tytuł laureata konkursu tematycznego wojewódzkiego (§6 ust. 1 pkt 3 lit. e): **5**. Jedno osiągnięcie, limit 18 nieistotny.
5. Wolontariat: **3**.

**Razem: 79,5 + 62 + 7 + 5 + 3 = 156,5 pkt** (z 200). Wynik zgodny z przeliczeniem fact-checku.

Uwaga: gdyby kandydat był laureatem wojewódzkiego konkursu **przedmiotowego**, jego pierwszeństwo wynikałoby z art. 132 (przyjęcie w pierwszej kolejności), a nie z punktów. To rozróżnienie jest ważne dla modelu.

---

## 3. Priorytety i kryteria kwalifikacji

- **Pierwszeństwo (art. 132 PO):** w pierwszej kolejności przyjmuje się: finalistów i laureatów ogólnopolskich olimpiad przedmiotowych; laureatów konkursów przedmiotowych wojewódzkich lub ponadwojewódzkich (konkursy kuratorów, art. 22 ust. 2 pkt 8 uso); laureatów konkursów artystycznych (art. 22 ust. 6 uso). Warunek: spełnienie warunków z **art. 134 ust. 1** [POTWIERDZONE, ale treść art. 134 ust. 1 nie jest opisana w materiale — sprawdzić w akcie].
- **Wyłączenie z punktów (art. 134 ust. 2 pkt 4 lit. a):** tytuł laureata lub finalisty ogólnopolskiej olimpiady i laureata konkursu przedmiotowego wojewódzkiego/ponadwojewódzkiego. Przepis **nie** obejmuje laureatów konkursów artystycznych ani finalistów konkursów przedmiotowych (ci dostają punkty z §6).
- **Kryteria kwalifikacji:** progi sprawdzianów (np. art. 140 w oddziałach dwujęzycznych, art. 134 ust. 5). Kandydat poniżej progu nie jest rozpatrywany, niezależnie od punktów.
- **Kto spełnia:** uczeń z wpisem na świadectwie lub zaświadczeniem o tytule. Wpis zależy od zawodów wpisanych w wykazie kuratora (ZPKO5, Zarządzenie Nr 5/2026; wpisy spoza wykazu nie są punktowane w 2026/27 — §1 ust. 2 ZPKO5) [POTWIERDZONE].

---

## 4. Preferencje i wybory

- Wniosek zawiera kolejność szkół i wybrany oddział w każdej (art. 150 ust. 1 pkt 5–6) [POTWIERDZONE].
- **Limit: 3 szkoły** (art. 156 ust. 1 PO), chyba że organ prowadzący dopuści więcej. Potwierdzone przez autora także dla Rzeszowa-miasta. Organ może zmienić limit (przykład z uchwały powiatu wołomińskiego — [ZE STRESZCZENIA], nie sprawdzano).
- **Oddziały:** w powiecie rzeszowskim kandydat wskazuje 3 szkoły i dowolną liczbę oddziałów w nich, lista uszeregowana, kandydat trafia do najwyżej położonego oddziału, do którego się kwalifikuje [POTWIERDZONE: strona powiatu]. W I LO w Rzeszowie kandydat może wybrać wszystkie oddziały szkoły (pkt IV.4 c–d) [POTWIERDZONE: regulamin I LO]. Regulamin I LO (pkt IV.4 g–h): „każdy z kandydatów zostaje przydzielony tylko do jednego z preferowanych oddziałów… tylko tego, który określił jako najbardziej przez niego preferowany” — to cytat, nie opis algorytmu.
- **Zmiana wyborów:** w oknie 26.06–07.07.2026 (do 15:00) kandydat może uzupełnić wniosek, przenieść wniosek do innej szkoły lub zmienić kolejność szkół (ZPKO1 zał. 1 lp. 10) [POTWIERDZONE]. Okno obejmuje dzień ogłoszenia wyników E8 (3.07.2026), więc kandydat może zmienić kolejność po poznaniu wyniku.
- **Mechanizm przydziału w systemie:** [NIEWIADOMA] (0.2). Nie wnioskuję z cytatów, że VULCAN używa DA.

---

## 5. Etapy i terminy

Źródło: Zarządzenie Nr 1/2026 Podkarpackiego Kuratora Oświaty z 26.01.2026 (ZPKO1), Załącznik nr 1 [POTWIERDZONE w źródle pierwotnym]. Terminy dotyczą województwa podkarpackiego, 2026/27. Oddziały szczególne (dwujęzyczne, międzynarodowe, wojskowe, sportowe, z predyspozycjami) mają osobne terminy wniosków (18.05–29.05.2026, lp. 3) i sprawdzianów (lp. 4–6, 05–12.06.2026).

| Etap (lp. ZPKO1) | Postępowanie główne 2026/27 | Postępowanie uzupełniające 2026/27 |
|---|---|---|
| Wniosek z dokumentami (lp. 1) | 18.05–12.06.2026, do 15:00 | 27–29.07.2026, do 15:00 |
| Uzupełnienie wniosku, przeniesienie, zmiana kolejności (lp. 10) | 26.06–07.07.2026, do 15:00 | brak |
| Weryfikacja oświadczeń / dokumentów (lp. 11–12) | do 08.07.2026 / do 09.07.2026 | do 31.07.2026 / do 03.08.2026 |
| Lista zakwalifikowanych (lp. 13) | 14.07.2026, do 12:00 | 04.08.2026, do 12:00 |
| Potwierdzenie woli (lp. 14) | 14–17.07.2026, do 14:00 | 04–07.08.2026, do 14:00 |
| Lista przyjętych (lp. 15) | 20.07.2026, do 12:00 | 11.08.2026, do 12:00 |
| Informacja dyrektora o wolnych miejscach (lp. 16) | do 20.07.2026 | do 11.08.2026 |
| Publikacja wolnych miejsc przez kuratora (lp. 17) | do 22.07.2026 | do 13.08.2026 |
| Wniosek o uzasadnienie odmowy (lp. 18) | do 24.07.2026 | do 14.08.2026 |
| Uzasadnienie, odwołanie, rozpatrzenie (lp. 19–21) | po 3 dniach | po 3 dniach |

Zasady związane z etapami:
- **Potwierdzenie woli:** oryginały świadectwa i zaświadczenia o wynikach E8 (ZPKO1 lp. 14). Brak potwierdzenia = brak przyjęcia (art. 158 ust. 2 PO) [POTWIERDZONE].
- **Listy:** publikowane alfabetycznie, z najniższą liczbą punktów uprawniającą do przyjęcia (art. 158 ust. 4 PO). Uzasadnienie odmowy zawiera przyczyny, najniższą liczbę punktów i wynik kandydata (art. 158 ust. 7) [POTWIERDZONE]. Ten wymóg jest istotny dla wyboru mechanizmu (sekcja 9).
- **Postępowanie uzupełniające:** prowadzone, gdy szkoła ma wolne miejsca (art. 161 PO; zakończenie do końca sierpnia) [POTWIERDZONE].
- **Komisja:** min. 3 nauczycieli, kworum 2/3 (rozp. 464 §9–§11) [POTWIERDZONE].

**Rozbieżność otwarta:** termin uzasadnienia to 24.07.2026 (ZPKO1 lp. 18), a art. 158 ust. 6 PO daje 3 dni od 20.07 (wychodzi 23.07 według art. 57 KPA). Regulamin I LO (pkt VIII.1) podaje 5 dni, co jest niezgodne z art. 158 ust. 6.

**Rok 2027/28:** brak zarządzenia kuratora (stan 2026-12-02, ko.rzeszow.pl). Kurator określa terminy do końca stycznia (art. 154 ust. 1 pkt 2 PO) — pozostałe terminy [NIEWIADOMA]. Egzamin E8 2027: termin główny 10–12.05.2027, dodatkowy 9–11.06.2027, wyniki **6.07.2027** [POTWIERDZONE: komunikat CKE z 20.08.2026, s. 3]. Zmiany punktów: brak znanej (ELI, 2026-12-02); stan prawny na nabór 2027: [NIEWIADOMA].

---

## 6. Remisy i zgodność regulaminów z ustawą

### 6.1 Etapy rozstrzygania remisów (szkoły z art. 134)

1. **Etap 1:** łączny wynik punktowy i priorytety z sekcji 3.
2. **Etap 2 (art. 134 ust. 3):** kandydaci z problemami zdrowotnymi ograniczającymi wybór kierunku, potwierdzone opinią poradni psychologiczno-pedagogicznej.
3. **Etap 3 (art. 131 ust. 2–3, art. 134 ust. 4):** kryteria o jednakowej wartości (art. 131 ust. 3). Art. 131 ust. 2 ma 7 pkt: (1) wielodzietność rodziny kandydata, (2) niepełnosprawność kandydata, (3) niepełnosprawność jednego z rodziców, (4) niepełnosprawność obojga rodziców, (5) niepełnosprawność rodzeństwa, (6) samotne wychowywanie kandydata w rodzinie, (7) objęcie kandydata pieczą zastępczą [POTWIERDZONE: fact-check 2026-12-09, PDF z Dz.U. 2026 poz. 820]. Do szkół ponadpodstawowych stosuje się tylko art. 131 ust. 2–3.
4. **Oddziały dwujęzyczne (art. 140 ust. 4):** wariant 2-etapowy — po etapie 1 od razu kryteria z art. 131 ust. 2, bez etapu zdrowotnego.
5. **Po etapie 3:** czy zostają remisy i jak się je rozstrzyga (losowanie, kolejność zgłoszeń, przyjęcie wszystkich) — [NIEWIADOMA] (0.2 i dokumentacja operatora). PO nie przewiduje kolejności zgłoszeń dla szkół z art. 134 — występuje tylko w art. 136 ust. 5, 141 ust. 5, 145 ust. 4, 146 ust. 2, 147 ust. 5 [POTWIERDZONE: tekst Dz.U. 2026 poz. 820, fact-check 2026-12-09]. **Praktyka Rzeszowa** [POTWIERDZONE: portal naboru `rzeszowprojekt.edu.com.pl`, 181 oddziałów, oraz regulaminy szkół; `agent-outputs/fact-check/2026-12-09-remisy-progi-rzeszow.md`]: każdy oddział ma w systemie listę „kryteriów ex-aequo”. Po kryterium zdrowotnym i kryteriach z art. 131 ust. 2 wiele szkół dodaje kryteria spoza ustawy: sumaryczny wynik procentowy E8 (m.in. II, VI, VIII, IX, XIV LO, Technikum nr 1 i 9, LO Sióstr Pijarek i Prezentek), punkty za osiągnięcia (m.in. II, V LO), ocenę z przedmiotu (m.in. Technikum nr 7 i 8). Ostatecznie decyduje komisja rekrutacyjna (np. ZS nr 1 pkt 3; klauzule ogólne: I LO pkt IX.3, II LO, ZSEl §7.4). Losowania ani kolejności zgłoszeń nie ma w żadnym z ok. 40 regulaminów ani w konfiguracji oddziałów. Nieustalone: czy silnik stosuje kryteria ex-aequo kolejno czy łącznie. Model: lista per oddział (E1-D20), stosowana kolejno (E1-Z6), na końcu losowanie jako zastępstwo decyzji komisji (E1-O7).

### 6.2 Niezgodności regulaminów szkół z ustawą

Regulaminy nie są źródłem prawa. Poniżej tylko te niezgodności, które wpływają na reguły modelu:

- **I LO (pkt IV.6):** łączy etapy 2 i 3 w jedną listę i dodaje kryterium „posiadanie orzeczenia o potrzebie kształcenia specjalnego” spoza art. 131 ust. 2; pkt IV.12 odsyła do pkt 7 zamiast 6. Wiążą art. 134 ust. 3–4 PO.
- **ZSCKR Rzemień (pkt II.12):** lista remisów a–d; kryteria b (indywidualny program/tok) i d (wyższa średnia) nie występują w ustawie, a kolejność różni się od ustawowej. Pochodzenie listy: [NIEWIADOMA].
- **UR (pkt IV.7):** wymaga od wszystkich laureatów min. 40% ze sprawdzianu, podczas gdy art. 132 pkt 3 PO zwalnia z tego laureatów olimpiad i laureatów konkursu z języka, który będzie drugim językiem nauczania. UR (pkt V.1 lit. e.i) wlicza tytuły olimpijskie do osiągnięć punktowanych, a art. 140 ust. 3 pkt 5 lit. a je wyłącza.

Regulamin I LO (pkt IV.5) i Rzemień (pkt II.11) różnią się zasadą przyjęcia według punktów: I LO mówi o „liście rankingowej generowanej przez system”, Rzemień o „uwzględnieniu preferencji wyboru”. Ustawa nie opisuje, jak łączyć wiele szkół z jednego wniosku (art. 156 ust. 2 wymaga tylko kolejności).

---

## 7. Model danych (propozycja do zatwierdzenia)

Oznaczenia: **[P]** pole wymagane przez przepis; **[D]** decyzja modelu.

**Uczeń**
- id **[D]**
- wynik E8 w %: polski, matematyka, j. obcy nowożytny **[P]** (rozp. 464 §3)
- zwolnienie: brak / z całego egzaminu (art. 44zw) / z przedmiotu (art. 44zz) / laureat lub finalista olimpiady (art. 44zx) **[P]**; ocena z przedmiotu do §8 **[P]**
- oceny: polski, matematyka, 2 zajęcia wskazane dla oddziału **[P]** (rozp. 464 §4); ocena z j. obcego do §8 **[P]**
- świadectwo z wyróżnieniem: bool **[P]** (§5)
- osiągnięcia: lista (kategoria, zasięg, tytuł, typ: przedmiotowe/tematyczne/inne) **[P]** (§6); pkt wyliczane z tabeli §6 ust. 1 **[P]**
- wolontariat: bool **[P]** (§7)
- flagi: laureat/finalista olimpiady ogólnopolskiej, laureat konkursu przedmiotowego wojewódzkiego/ponadwojewódzkiego, laureat konkursu artystycznego **[P]** (art. 132, 134 ust. 2 pkt 4)
- wynik sprawdzianu dwujęzycznego i kierunkowego **[P]** (art. 140, 134 ust. 5); skala: [NIEWIADOMA]
- kryteria remisowe: 7 kryteriów z art. 131 ust. 2 (sekcja 6.1) oraz problemy zdrowotne (etap 2) **[P]** (art. 131 ust. 2, art. 134 ust. 3)
- zgłoszenie do oddziału dwujęzycznego **[D]**

**Szkoła i oddział**
- id szkoły, id oddziału **[D]**
- pojemność **[P]** (parametr dyrektora; podaje regulamin szkoły — PO nie określa; art. 154 ust. 4 dotyczy ogłaszania przedmiotów, nie miejsc — poprawka 2026-12-09)
- przedmioty punktowane dla oddziału: 2 zajęcia **[P]** (art. 134 ust. 2 pkt 2; ogłaszane do końca lutego, art. 154 ust. 4 pkt 3)
- typ oddziału: zwykły / dwujęzyczny / z predyspozycjami / inny **[P]** (art. 140, 134 ust. 5)
- kryteria kwalifikacji: próg sprawdzianu **[P]**
- schemat etapów: 3 etapy (art. 134) lub 2 etapy (art. 140 ust. 4) **[P]**

**Lista preferencji ucznia**
- do 3 szkół, uporządkowana **[P]** (art. 156 ust. 1–2; limit może zmienić organ)
- w każdej szkole: uporządkowany wybór oddziałów **[D]** (praktyka systemu, nie przepis; ustawa mówi o „wybranym oddziale")
- model wniosku przyjęty w etapie 1: płaska lista oddziałów, data złożenia, runda, wersja (E1-D15–D19; `docs/etap-1/model-wniosku.md`)

**Wynik przydziału**
- uczeń, oddział lub brak, etap przydziału, punkty, ranga przydziału (numer wyboru), status (zakwalifikowany / przyjęty / uzupełniający) **[D]**, z nawiązaniem do list z art. 158 **[P]**

**Parametry eksperymentu [D]:** rozkłady danych syntetycznych, liczba oddziałów, seed losowania remisów. Runda uzupełniająca jest modelowana (E1-D18).

---

## 8. Literatura — baseline

Pełny zestaw w `literatura.md`. Tu tylko to, co pomaga w pracy.

**(a) Definicja problemu.** Przydział uczniów do szkół to problem dopasowania (matching) z pojemnościami i priorytetami szkół [POTWIERDZONE W TREŚCI: Abdulkadiroğlu i Sönmez 2003, s. 729, 733; Pathak 2011, s. 517–518]. Priorytety są narzucone przez prawo (AS 2003, s. 733); w Chicago i NYC szkoły same tworzą ranking (Pathak 2011, s. 517). Podstawowe pojęcia (preferencje, priorytety, pojemność, kwalifikacja, remis, mechanizm) są w `slowniczek.md`. Monografia: Roth i Sotomayor 1990 [ZE STRESZCZENIA].

**(b) Co zbadano i co wiadomo.**
- **DA** (Gale i Shapley 1962): zawsze daje wynik stabilny, najlepszy dla kandydatów wśród stabilnych [POTWIERDZONE: Sönmez 2024, Tw. 4 i 7, wg algorytmy.md]. Nie gwarantuje efektywności Pareto (AS 2003, Przykład 1). Odporny na manipulację po stronie kandydatów przy pełnych listach (Dubins i Freedman 1981; Roth 1982) [POTWIERDZONE W TREŚCI: Pathak 2011, s. 519]; przy limicie długości listy traci tę własność [ZE STRESZCZENIA].
- **TTC** (Shapley i Scarf 1974; Gale): efektywny i odporny na manipulację [POTWIERDZONE W TREŚCI: Pathak 2011, s. 519], ale nie gwarantuje braku uzasadnionej zazdrości; przy szkolnych priorytetach wymaga „handlu priorytetami” [POTWIERDZONE: Sönmez 2024, wg algorytmy.md].
- **Twierdzenia o niemożności:** nie istnieje mechanizm jednocześnie stabilny, efektywny i odporny na manipulację (AS 2003, Przykład 1; Morrill 2015, GEB) [POTWIERDZONE]. Przy remisach odporność i efektywność kolidują (Abdulkadiroğlu, Pathak i Roth 2009) [ZE STRESZCZENIA]. Nie istnieje mechanizm efektywny i odporny, który zawsze wybiera przydział stabilny, gdy taki istnieje (Kesten 2010) [ZE STRESZCZENIA, skrót w Pathak 2011, s. 521].
- **Empiria (jednym zdaniem każda):**
  - Boston (2005): mechanizm bostoński zmieniono na DA, odrzucając TTC, z powodu manipulacji rodziców i argumentu równego dostępu [POTWIERDZONE: Sönmez 2024, 6.10; ZE STRESZCZENIA: NBER 11965].
  - Nowy Jork (licea): nieskoordynowane oferty zostawiały ok. 1/3 kandydatów bez miejsca po rundzie głównej; koordynacja dała większość możliwych zysków [ZE STRESZCZENIA: AAP 2017].
  - Chicago (2009): zmiana w trakcie naboru, bo wysoko punktowani odrzucani przez kolejność wpisów [POTWIERDZONE wg fact-checku: Sönmez 2024, 6.12.2].
  - Anglia (2007): zakaz wszystkich wersji „first preference first” [POTWIERDZONE wg fact-checku: Sönmez 2024, 6.12.1].
  - Chile (od 2016): system krajowy oparty na adaptacji DA; przy priorytetach rodzeństwa stabilny przydział może nie istnieć [ZE STRESZCZENIA: Correa i in. 2022].
  - New Orleans (2012): mechanizm oparty na TTC; później na liście dystryktów z DA [ZE STRESZCZENIA: NBER w23265; POTWIERDZONE: Sönmez 2024, 6.13].
  - Seattle: IA do 1999, DA od 1999, powrót do IA planowany od 2011–12; deklarowany powód to koszty transportu, a interpretacja powodu należy do autora monografii [POTWIERDZONE wg algorytmy.md, sekcja 6].
  - Relacja współautora: Sönmez jest uczestnikiem części reform, więc narracja może być jednostronna [WNIOSEK].

**(c) Jak mierzy się wynik.** Uzasadniona zazdrość (AS 2003, s. 735; Pathak 2011, s. 518), efektywność Pareto (Pathak 2011, s. 518), rozkład rang przydziału (Ashlagi i Nikzad 2020 — [POTWIERDZONE W TREŚCI]), liczba nieprzydzielonych i podgrupy (NYC: Abdulkadiroğlu, Agarwal i Pathak 2017 — [ZE STRESZCZENIA]). Miara zmienia ranking mechanizmów: TTC jest jedynym mechanizmem „just” w sensie Morrilla (2015) [ZE STRESZCZENIA], a ETTC ogranicza „możliwą do uniknięcia” zazdrość (Hakimov i Kesten 2018) [ZE STRESZCZENIA].

**Ograniczenia literatury:** pełne teksty poza 5 pozycjami nieczytane; literatura polska to Świtalski (2005, pełny tekst) i Zakrzewska (2024, tylko abstrakt; opis „re-recruitment” tylko z wyszukiwarki) [ZE STRESZCZENIA]. Nie znaleziono polskiej pracy oceniającej elektroniczny nabór pod kątem uzasadnionej zazdrości [NIEWIADOMA: brak wyniku wyszukiwania nie dowodzi braku pracy].

---

## 9. Algorytmy — lista do wyboru (nie rekomendacja)

Pełne karty i przykłady: `algorytmy.md`, sekcje 2–4. Pozycje oznaczone „TAK/NIE” wg źródeł; „warunkowo” tam, gdzie wynik zależy od założeń.

| Algorytm | Idea (jedno zdanie) | Stabilność (brak JE) | Pareto | Odporność na manipulację | Zgodność z PL (wniosek własny, nie opinia prawna) |
|---|---|---|---|---|---|
| DA (kandydaci proponują) | Kandydaci zgłaszają się do szkół wg listy; szkoły zatrzymują najlepszych wg priorytetu. | TAK | NIE (nie zawsze) | TAK przy pełnych listach; NIE przy limicie | Wysoka: wynik opisywalny progami per oddział; wymaga kodowania priorytetu. |
| Mechanizm bostoński / IA | Rundy wg numeru wyboru; przyjęcia są ostateczne. | NIE | TAK (przy szczerych preferencjach) | NIE | Niska: pozycja na liście przesądza o pierwszeństwie; zakazany w Anglii (2007). |
| Serial dictatorship (SD) | Jedna kolejność kandydatów; każdy wybiera najlepszą dostępną szkołę. | TAK, tylko przy wspólnym rankingu | TAK | TAK | Ograniczona: wymaga jednego rankingu, a punkty są per oddział. |
| TTC | Kandydaci i szkoły wskazują siebie nawzajem; cykle wymiany są realizowane. | NIE (handel priorytetami) | TAK | TAK | Niska do średniej: wzorzec „niższy wynik, lepsza szkoła”; brak progu punktowego; zgodność z art. 158 ust. 4 i 7 to [HIPOTEZA]. |
| ETTC (Hakimov i Kesten 2018) | TTC ograniczający możliwą do uniknięcia zazdrość. | Częściowo (usuwa możliwą do uniknięcia JE) | TAK (wg abstraktu) | Grupowa odporność jak TTC | [NIEWIADOMA]; do oceny po przeczytaniu pełnego tekstu. |
| EADA / EADAM (Kesten 2010; Tang i Yu 2014) | DA z usuwaniem zgód: kandydaci, którzy zgodzili się zrzec priorytetu, są przenoszeni. | NIE dla zgodnych (zrzeczenie); respektowane dla pozostałych | TAK przy pełnej zgodzie; w przeciwnym razie „constrained efficient” | NIE (Cerrone i in. 2024) | Niska do średniej: zrzeczenie się priorytetu w PO nie jest rozstrzygnięte [HIPOTEZA]. |
| DA z remisami i stable improvement cycles (Erdil i Ergin 2008) | DA z losowym rozstrzygnięciem remisów, a potem poprawa przez cykle. | Słaba stabilność | Poprawa względem DA z losowym remisem | NIE w ogólności | Zależy od tego, czy po 3 etapach zostają remisy [NIEWIADOMA]. |
| Mechanizm równoległy (Chen i Kesten 2017) | Preferencje w pasmach; szkoła porządkuje kandydatów wg pasma, potem punktów; DA. | Pośrednio | nieustalone | Pośrednio | Nieznana; dopasowanie do limitu 3 szkół to [HIPOTEZA]. |
| ILP: min suma rang, bez stabilności | Przydział minimalizujący sumę rang kandydatów. | NIE | TAK (w wersji ważonej rangami) | NIE | Niska: ignoruje priorytety (art. 134, 158). |
| ILP ze stabilnością | Minimalna suma rang przy ograniczeniach stabilności. | TAK (z konstrukcji) | Wśród stabilnych: wynik DA | zależy od wyboru | Wysoka: przy ścisłych priorytetach równoważny DA. |

Uwagi o kompromisach (bez wyboru):
- Stabilność kontra efektywność: AS 2003, Przykład 1; w przykładzie 3.1 żaden przydział efektywny nie jest stabilny.
- Stabilność i odporność na manipulację kontra efektywność: IA i TTC pokazują różne strony tego kompromisu.
- Limit długości listy: DA i TTC tracą odporność przy 3 szkołach (Haeringer i Klijn 2009) [ZE STRESZCZENIA].
- ILP: wartość zaczyna się przy remisach i dodatkowych ograniczeniach; dla dużych instancji ryzyko czasowe [HIPOTEZA].
- Zapis wyniku jako progi punktowe (Węgry; Ágoston i in. 2016) odpowiada wymogowi art. 158 ust. 4, ale w tym formacie nie wyraża pierwszeństwa z art. 132 [WNIOSEK].

---

## 10. Metryki

Każda metryka z definicją, sposobem liczenia i zakresem. Przykład liczony ręcznie w 10.2.

1. **Uzasadniona zazdrość (JE).** Uczeń A ma JE wobec B, gdy A woli oddział, do którego przydzielono B, kwalifikuje się do niego i ma w nim wyższy priorytet niż B. *Liczenie:* dla każdej pary sprawdź trzy warunki. *Zakres:* para, uczeń (czy ma ≥1 JE), cały przydział. *Co mówi:* wierność priorytetom. Zależy od przyjętej definicji priorytetu i kwalifikacji (słowniczek.md).
2. **Efektywność Pareto (test).** Przydział jest efektywny, gdy nie istnieje inny przydział, w którym nikt nie jest gorzej, a ktoś lepiej — wobec zadeklarowanych preferencji. *Liczenie:* dla małych instancji sprawdź zamiany i cykle; dla dużych — algorytm (TTC jest efektywny). *Zakres:* całość.
3. **Średnia ranga przydziału.** Średnia numeru wyboru przydzielonej szkoły (1 = najlepszy). *Liczenie:* suma rang / liczba przydzielonych. *Ograniczenie:* pomija nieprzydzielonych i zależy od długości listy; raportować razem z liczbą nieprzydzielonych.
4. **Liczba nieprzydzielonych.** *Liczenie:* kandydaci bez przydziału. *Zakres:* całość i podgrupy.
5. **Rozkład rang.** Ile uczniów dostało 1., 2., 3. wybór i ile nic. *Zakres:* całość i podgrupy.
6. **Podgrupy.** Udział laureatów, uczniów dwujęzycznych, zwolnionych z egzaminu, w rozkładach 1–5 oraz w JE i nieprzydzielonych. *Zakres:* grupa. Podgrupy są decyzją modelu [D].

### 10.2 Przykład ręczny (A, B, C; X, Y, Z; po 1 miejscu)

Źródło: `algorytmy.md`, sekcja 3 (przykład policzony ręcznie i sprawdzony przez fact-checkera).
- Preferencje: A: Y > X > Z; B: X > Y > Z; C: X > Z > Y.
- Priorytety: X: A > C > B; Y: B > A > C; Z: C > A > B.

| Przydział | Ranga A / B / C | Średnia ranga | Nieprzydzieleni | Pary z JE | Pareto (test) |
|---|---|---|---|---|---|
| DA: A–X, B–Y, C–Z | 2 / 2 / 2 | 2,00 | 0 | 0 (stabilny) | NIE: zamiana A–Y, B–X poprawia A i B, C bez zmiany |
| TTC: A–Y, B–X, C–Z | 1 / 1 / 2 | 1,33 | 0 | 1 (C wobec B w X) | TAK |

Rozkład rang: DA — 0 × pierwszy, 3 × drugi; TTC — 2 × pierwszy, 1 × drugi.

Ilustracja nieprzydzielonych (z `algorytmy.md`, 3.5a — wspólny ranking A > B > C > D; X: 2 miejsca, Y: 1 miejsce): SD i DA dają A–X, B–Y, C–X; D bez przydziału. Liczba nieprzydzielonych = 1.

Wniosek: TTC ma lepszą średnią rangę, ale jedną parę z JE. DA nie ma JE, ale nie jest efektywny. Sama średnia ranga nie wystarcza do oceny.

Wydajność (czas, pamięć, skalowanie) jest poza zakresem tej sekcji (etap 2).

---

## 11. Otwarte decyzje dla autora i promotora

1. **Punkty per oddział (zasady 5.6):** czy model traktuje priorytet jako punkty per oddział (zgodnie z art. 134 ust. 2 pkt 2) — proponowane.
2. **Kodowanie priorytetu:** jedna liczba (leksykograficznie: pierwszeństwo z art. 132, punkty, etapy remisów) czy osobne klasy priorytetu (algorytmy 8.2).
3. **Dwujęzyczne:** wariant 2-etapowy (art. 140 ust. 4) czy 3-etapowy (jak w art. 134). Skala sprawdzianu i jego progi.
4. **Runda uzupełniająca:** ~~czy model ją obejmuje~~ — **rozstrzygnięte: tak (E1-D18)**. Otwarte: czy kandydat przyjęty w głównej rundzie może wziąć w niej udział (zasady 2.5; algorytmy 4.7).
5. **Remisy po etapie 3:** metoda rozstrzygania (losowanie, przyjęcie wszystkich, kolejność zgłoszeń). **Rozstrzygnięte:** lista kryteriów ex-aequo per oddział jak w VULCAN (E1-D20), kolejno (E1-Z6), na końcu losowanie zamiast decyzji komisji (E1-O7).
6. **Mechanizm referencyjny (0.2):** ~~czy modelować VULCAN jako nieznany~~ — mechanizm VULCAN jest nieznany (E0-D3). Otwarte: które założenie przyjąć jako referencję (np. IA, DA) — `obserwacje-0.2-referencja-i-metryki.md` §6.
7. **Scenariusze niesprawiedliwości zgodnej z regułami (0.5):** czy przygotować je na polskich regułach, czy na przykładach z literatury.
8. **Wybór algorytmów (0.6):** które z listy z sekcji 9 wchodzą do prototypu.
9. **Miara JE:** liczba uczniów z JE czy liczba par; czy używać „możliwej do uniknięcia” zazdrości (ETTC).
10. **Zrzeczenie się priorytetu (EADA):** czy taka opcja jest dopuszczalna w polskim postępowaniu — pytanie do prawnika lub promotora.

---

## 12. Źródła (skrócone)

Pełne dane bibliograficzne są w plikach źródłowych. Tu tylko odnośniki.

**Akty i dokumenty (`zasady-rekrutacji.md`, sekcja 7):**
- rozp. MEN 464/2025 — poz. 1 (ELI DU/2025/464); zmiana 1008/2026 — poz. 2.
- Prawo oświatowe, tekst jednolity Dz.U. 2026 poz. 820 — poz. 3; ustawa 504/2026 — poz. 8.
- Komunikaty CKE (E8 2026 — poz. 4; E8 2027 — poz. 5).
- ZPKO1 (Zarządzenie Nr 1/2026) — poz. 6; ZPKO5 (Nr 5/2026) — poz. 7.
- Regulaminy szkół: I LO — poz. 14; UR — poz. 13; Rzemień — poz. 15; powiat — poz. 12; ZSZDZ — poz. 16.
- Ustawa o systemie oświaty, art. 44zw–44zz — poz. 11.

**Literatura (`literatura.md`, sekcja 11):** Abdulkadiroğlu i Sönmez 2003; Pathak 2011; Roth 1982; Ashlagi i Nikzad 2020; Świtalski 2005 (pełne teksty); pozostałe — rekordy i streszczenia.

**Algorytmy (`algorytmy.md`, sekcja 9):** poz. 1–48, w tym Sönmez 2024 (arXiv:2401.00307, pozycja 47) jako źródło odczytane pośrednio i sprawdzone wg fact-checku.

**Polskie źródła pomocnicze:** Świtalski 2005 (`literatura.md`, sekcja 7); Zakrzewska 2024 (tylko abstrakt).
