# Rejestr decyzji pracy

Rejestr wybranych i istotnych decyzji, założeń, ograniczeń oraz odwołań dla wszystkich etapów pracy (`PLAN-PRACY.md`). Każdy wpis ma identyfikator `E<etap>-<rodzaj><nr>` i datę. Wpisów się nie usuwa: zmiana zdania trafia do sekcji „Odwołane” z odesłaniem do wpisu, który go zastępuje.

Rodzaje wpisów:
- **D — decyzja:** wybór autora spośród możliwych opcji.
- **Z — założenie:** przyjmujemy coś za prawdziwe lub spełnione, bez modelowania.
- **O — ograniczenie:** świadomie poza zakresem modelu; do opisania w pracy.
- **Odwołane:** wpis, który przestał obowiązywać.

Otwarte, niepodjęte decyzje nie są tu wpisywane — są w `etap-0/etap-0-wyniki.md` §11 i `etap-0/obserwacje-0.2-referencja-i-metryki.md` §6. Gdy decyzja z tych list zostaje podjęta, wpis trafia tutaj, a w pliku etapu pojawia się odesłanie do jego identyfikatora.

---

## Etap 0 — research i rozpoznanie problemu

### Decyzje

| Id | Data | Decyzja | Uzasadnienie / konsekwencja |
| --- | --- | --- | --- |
| E0-D1 | 2026-12-02 | Zasięg: przepisy ogólnopolskie oraz województwo podkarpackie i Rzeszów; lata naboru 2026/27 i 2027/28. | Brak dokumentów na 2027/28 odnotowujemy jako niewiadomą. |
| E0-D2 | 2026-12-02 | Notatki robocze w `agent-outputs/` (poza gitem); do `docs/` trafiają podsumowania po fact-checku. | — |
| E0-D3 | 2026-12-02 | Ustalenie mechanizmu przydziału w systemie referencyjnym (zadanie 0.2) uznane za niewykonalne — brak publicznej dokumentacji. Referencja jest założeniem wyboru, a praca porównuje kilka algorytmów w warunkach polskich przepisów. | Praca nie twierdzi, że opisuje mechanizm VULCAN ani że system w Rzeszowie jest błędny lub poprawny. |

### Założenia

| Id | Data | Założenie | Uzasadnienie / konsekwencja |
| --- | --- | --- | --- |
| E0-Z1 | 2026-12-02 | Limit wyboru to 3 szkoły (art. 156 ust. 1 PO), także dla Rzeszowa-miasta. | Potwierdzenie autora. Organ prowadzący może limit zwiększyć — por. E1-Z1. |
| E0-Z2 | 2026-12-02 | Operatorem naboru w Rzeszowie jest VULCAN. | Potwierdzenie autora. |

---

## Etap 1 — prototypy (model danych, generator)

Szczegółowy opis modeli: `etap-1/model-kandydata.md`, `etap-1/model-szkoly.md`, `etap-1/model-wniosku.md`, `etap-1/model-naboru.md`; walidacja i testy: `etap-1/walidacja.md`.

### Decyzje

| Id | Data | Decyzja | Uzasadnienie / konsekwencja |
| --- | --- | --- | --- |
| E1-D1 | 2026-12-09 | Python + uv + pytest dla modeli, generatora, analizy i wykresów. Silniki przydziału mogą być w innym języku. | Między danymi a silnikami potrzebny format pliku niezależny od języka (kontrakt — do ustalenia przy architekturze). |
| E1-D2 | 2026-12-09 | Model przechowuje surowe fakty z dokumentów; punkty, priorytety, wyróżnienie i kwalifikację liczy wymienny moduł reguł. Model nie zawiera logiki prawnej. | Ten sam zbiór danych można przeliczyć wg różnych wersji przepisów (np. bez art. 132) — wymiar eksperymentu „wpływ prawa”. |
| E1-D3 | 2026-12-09 | Świadectwo z wyróżnieniem jest wyliczane z ocen i zachowania (§19 rozp. o ocenianiu), nie zapisywane. | Dane zawsze spójne; wymaga pełnego świadectwa (wszystkie obowiązkowe zajęcia). |
| E1-D4 | 2026-12-09 | Laureat/finalista olimpiady = osiągnięcie + zwolnienie z E8. 100% z E8 (art. 44zx uso), pierwszeństwo (art. 132 PO) i wyłączenie z punktów (art. 134 ust. 2 pkt 4) wylicza moduł reguł. | Każdy z trzech skutków prawnych można wyłączyć osobno. |
| E1-D5 | 2026-12-09 | Wpis na świadectwie może brzmieć „zwolniony” (np. drugi język obcy, §6a rozp. o ocenianiu). Sposób punktowania, gdy oddział punktuje taki przedmiot, ustala moduł reguł. | Rozp. 464 tego nie reguluje — decyzja reguł do opisania jako założenie. |
| E1-D6 | 2026-12-09 | Osiągnięcie: identyfikator zawodów, rodzaj (organizator), zakres, szczebel, tytuł, dziedzina. Liczbę tytułów wylicza moduł reguł. | Tabela §6 ust. 1 rozp. 464 rozróżnia „jeden” i „dwa lub więcej” tytułów; §6 ust. 2 liczy raz osiągnięcia z tych samych zawodów. |
| E1-D7 | 2026-12-09 | ~~Ocena z religii/etyki jako pole opcjonalne z przełącznikiem w regułach.~~ **Zastąpione przez E1-D22.** | — |
| E1-D8 | 2026-12-09 | Walidacja dwupoziomowa: fizyczna w konstruktorze, prawna w osobnej funkcji. Walidacja i testy powstają po utworzeniu wszystkich modeli. | Można budować celowo błędne dane do testów. Zrealizowane: `etap-1/walidacja.md` (reguły i kody błędów, 50 testów). |
| E1-D9 | 2026-12-09 | Numer losowy do remisów i popularność szkoły nie są polami modelu — należą do scenariusza/generatora. | Te same dane można uruchomić z wieloma losowaniami i rozkładami preferencji. |
| E1-D10 | 2026-12-09 | Struktura płaska: oddział wskazuje szkołę przez `szkola_id`; całość zbiera kontener naboru. | Łatwa modyfikacja pojedynczego oddziału; mapowanie na tabele i pliki. |
| E1-D11 | 2026-12-09 | Oddział ma etykietę profilu („mat-fiz”, zawód w technikum). | Nie wpływa na przydział; daje szerszy obraz w analizie wyników (podgrupy). |
| E1-D12 | 2026-12-09 | Zróżnicowanie rankingów między oddziałami jest jawnym parametrem scenariusza generatora (np. jak różne przedmioty punktowane wybierają oddziały). | Przy identycznych rankingach wszystkich oddziałów DA, TTC i serial dictatorship dają ten sam przydział, stabilny i efektywny w sensie Pareto; konflikt sprawiedliwość–efektywność wynika ze zróżnicowania rankingów (por. `etap-0/etap-0-wyniki.md` §10.2). |
| E1-D13 | 2026-12-09 | Dane syntetyczne mają być spójne: oceny, E8 i osiągnięcia wynikają ze wspólnych cech ucznia. | Wymaganie dla generatora (np. uczeń z ocenami dostatecznymi raczej nie jest laureatem olimpiady matematycznej). |
| E1-D14 | 2026-12-09 | Podstawą weryfikacji przepisów jest tekst aktów z Dz.U. (PDF), m.in. PO — Dz.U. 2026 poz. 820, rozp. 464/2025. | Wyniki weryfikacji: `agent-outputs/fact-check/2026-12-09-weryfikacja-model-kandydata.md`. |
| E1-D15 | 2026-12-09 | Wniosek jest osobnym obiektem (nie polem kandydata): id kandydata, uporządkowana lista oddziałów, data złożenia, runda, wersja. | Kandydat to stałe fakty; wniosek zmienia się w trakcie naboru (wersje, rundy). Te same osoby można uruchomić z różnymi wnioskami. |
| E1-D16 | 2026-12-09 | Lista oddziałów we wniosku jest płaska; walidacja prawna sprawdza, że oddziały jednej szkoły stoją obok siebie (kolejność szkół, art. 150 ust. 1 pkt 5, art. 156 ust. 2 PO), z możliwością wyłączenia. | Wejście silników to jedna lista oddziałów; ranga szkoły i ranga oddziału są wyliczalne. |
| E1-D17 | 2026-12-09 | Parametry naboru: `max_szkol` (domyślnie 3) i `max_oddzialow_w_szkole` (domyślnie bez limitu, jak w praktyce Rzeszowa; 1 = dosłowne brzmienie art. 150 ust. 1 pkt 6). | Należą do kontenera naboru, nie do wniosku. |
| E1-D18 | 2026-12-09 | Wniosek może być zmieniany w trakcie naboru jak w rzeczywistości (okno zmian po wynikach E8, nowy wniosek w postępowaniu uzupełniającym). Silnik rozgrywa rundę główną i rundy uzupełniające. | Model przechowuje wersje wniosku; sposób zmiany wniosku (strategia kandydata) modeluje generator. Rozstrzyga otwartą decyzję etap-0-wyniki §11 pkt 4. |
| E1-D19 | 2026-12-09 | Każda wersja wniosku ma datę i godzinę złożenia (`zlozono`). | Dostępna od razu na potrzeby scenariuszy; obecnie nie wpływa na remisy — w Rzeszowie nie stosuje się kolejności zgłoszeń (E1-D20), a PO przewiduje ją tylko w art. 136 ust. 5, 141 ust. 5, 145 ust. 4, 146 ust. 2, 147 ust. 5 — nie dla szkół z art. 134. |
| E1-D20 | 2026-12-09 | Każdy oddział ma własną listę „kryteriów ex-aequo”, jak w systemie VULCAN. Rodzaje: problemy zdrowotne (etap 2), kryteria art. 131 ust. 2 (etap 3), suma procentowa E8, punkty za osiągnięcia, ocena z przedmiotu, ocena zachowania. Domyślnie lista ustawowa (etapy 2–3). | Odwzorowuje praktykę Rzeszowa: portal `rzeszowprojekt.edu.com.pl` (181 oddziałów), ok. 40 regulaminów (`agent-outputs/fact-check/2026-12-09-remisy-progi-rzeszow.md`). Wszystkie kryteria wylicza się z istniejących faktów o kandydacie. Pozwala porównać wariant „tylko ustawa” z „praktyką szkół”. |
| E1-D21 | 2026-12-09 | Kontener `Nabor` zbiera komplet danych jednego naboru przed przydziałem: szkoły, oddziały, kandydatów, wnioski (wszystkie wersje i rundy) oraz parametry naboru (`max_szkol`, `max_oddzialow_w_szkole`, `seed_losowania`). Jest wyjściem generatora i wejściem każdego silnika przydziału. | Jedno wejście dla różnych silników — wyniki porównywalne, bo każdy dostaje te same dane i to samo losowanie; jedno miejsce na komplet danych (zapis, odczyt, walidacja powiązań); standaryzacja formatu między modułami (podstawa kontraktu dane–silnik, E1-D1). Wynik silnika to osobny model `Przydzial`. |
| E1-D22 | 2026-12-09 | Religia/etyka jest całkowicie pominięta: nie ma jej w modelu ani w ocenach, nie liczy się do średniej. | Zgodne z obecnym prawem (rozp. Dz.U. 2024 poz. 438); scenariusz wyroku TK U 11/24 nie jest badany. |
| E1-D23 | 2026-12-09 | Generator oddaje nabór w formacie niezależnym od języka (na razie JSON `nabor/v0`; wczytanie odtwarza identyczny `Nabor`). Docelowo generator, silniki (np. 3) i moduł metryk działają w osobnych kontenerach i wymieniają się plikami lub komunikatami; kontrakt (JSON ze schematem albo protobuf) ustalamy przy architekturze. | Silniki mogą być w innych językach (E1-D1); jeden format = porównywalne wejście dla wszystkich. |
| E1-D24 | 2026-12-09 | Szkoły generator kalibruje na danych VULCAN Rzeszów 2026 (oddziały ogólnodostępne): liczba szkół wg typu, liczba oddziałów na szkołę, pojemności oddziałów i prestiż szkoły = średnia punktów przyjętych. Źródło zapisane w `data/zrodla/vulcan-rzeszow-stat-2024-2026.json`. Sposób wyboru 25 szkół (filtry): `etap-1/generator.md`, „Jak wybrano szkoły do kalibracji”. | „Prestiż” jest w praktyce widoczny w progach i średnich przyjętych; dane operatora są publiczne (moduł statystyk). |
| E1-D25 | 2026-12-09 | Rozkłady cech kandydatów (wyniki E8, oceny, zachowanie) mają odpowiadać danym rzeczywistym (CKE/OKE, województwo podkarpackie); zdolność kandydata generowana z rozkładu normalnego, z którego wynikają wszystkie cechy (E1-D13). | Unikamy sztucznego przesunięcia populacji (np. zbyt wielu dobrych uczniów). Do czasu researchu obowiązuje E1-Z7. |
| E1-D26 | 2026-12-09 | Model preferencji kandydata: u = w_prestiż·prestiż − w_poziom·(prestiż − zdolność)² + w_profil·dopasowanie profilu + szum; prestiż mierzony pozycją na skali miejsc (ważoną pojemnością). Kandydat wpisuje 3 szkoły o najwyższej użyteczności, w każdej do 2 najlepszych oddziałów (liczbę oddziałów i wagę prestiżu zmieniło E1-D30). | Kandydat wybiera oddziały „najlepsze pod swoje predyspozycje”; kwadratowa kara za poziom zapobiega temu, by wszyscy celowali w te same szkoły, a dopasowanie profilu — by oblegany był jeden kierunek. Wagi są parametrami scenariusza. |
| E1-D27 | 2026-12-09 | Wyniki E8 generowane transformacją kwantylową: kształt rozkładu = krajowa skala centylowa CKE 2026 (polski, matematyka, angielski; `data/zrodla/cke-e8-2026-centyle.json`), przesunięta w skali ukrytej tak, by średnie równały się średnim Rzeszowa 2026 (72,4 / 65,6 / 82,5). | Realne rozkłady są skośne (angielski: mediana 85, dominanta 100) — rozkład normalny tego nie oddaje. Średnie Rzeszowa są wtórne (Mapa Wyników CIE przez portale); kształt dla Rzeszowa przyjęty jak krajowy (założenie). |
| E1-D28 | 2026-12-10 | Oceny na świadectwie: kształt rozkładu z E1-Z7 (5/20/35/30/10%) zostaje, ale generator przesuwa cechę ukrytą ocen o δ dobrane bisekcją na stałej próbie (seed kalibracji 20261210, 20 000 kandydatów) tak, by udział świadectw z wyróżnieniem (§19: średnia ≥ 4,75 i zachowanie ≥ bardzo dobre) = cel z E1-Z8. Wynik: δ ≈ 0,67, oceny 2/3/4/5/6 ≈ 1/8/25/39/27%, wyróżnienia 52–54% (seedy 0–4). | Porównanie P7: wyróżnienia 20,6% wobec 56,1% w VULCAN. Auto-kalibracja (jak δ dla E8, E1-D27) utrzymuje cel po zmianach modelu; wybór autora spośród: auto-kalibracja / ręczne tabele / tylko oceny. |
| E1-D29 | 2026-12-10 | Kolejność dokończenia generatora: najpierw A1 (oceny), A3 (wpisy na miejsce), A4 (seed losowania); potem A5–A7 (olimpijczycy, runda uzupełniająca, heterogeniczność rankingów); na końcu A2. A2 = tryb „wierna kopia Rzeszowa 2026” (25 szkół / 111 oddziałów z VULCAN) jako **domyślny**; obecne losowanie szkół z list empirycznych zostaje jako opcja (testy wrażliwości, skalowanie). | Decyzja autora (sesja 2026-12-10). |
| E1-D30 | 2026-12-10 | Wpisy we wnioskach (A3): kalibracja dwóch parametrów na dwa cele z VULCAN 2026 — wpisy na miejsce 6,07 i mediana chętnych na miejsce w oddziale 4,76: (1) liczba oddziałów wpisywanych w jednej szkole losowa per kandydat (zamiast stałych 2 z E1-D26), (2) siła skupienia popytu w modelu preferencji. Wartości: patrz `etap-1/generator.md` i porównanie P8. | Przy stałych 2 oddziałach: 5,3 wpisu i mediana 5,9; przy 3: 7,9 i 9,0 — oba cele idą w przeciwne strony, więc sama liczba oddziałów nie wystarcza. Zmienia E1-D26 w części „do 2 oddziałów”. |
| E1-D31 | 2026-12-10 | Osobny parametr scenariusza `seed_losowania` (losowanie remisów w silniku, E1-O7); domyślnie `None` = równy `seed`. CLI: `--seed-losowania`. | Pozwala zmieniać losowanie remisów przy tym samym naborze; zgodne wstecz. |
| E1-D32 | 2026-12-10 | Generator tworzy kandydatów z tytułem dającym pierwszeństwo (art. 132 PO): laureat/finalista olimpiady ogólnopolskiej albo laureat konkursu przedmiotowego kuratora. Udział łącznie = parametr scenariusza, domyślnie 2,1% kandydatów. Podział olimpiady / konkursy kuratora: E1-Z9. | VULCAN 2026: 2,1% „olimpijczyków” wśród zakwalifikowanych; założenie: liczba obejmuje oba rodzaje tytułów (semantyka pola nieudokumentowana). Parametr pozwala badać wpływ pierwszeństwa. |
| E1-D33 | 2026-12-10 | Zwolnienia z E8 z innych przyczyn (cały egzamin, art. 44zw; przedmiot, art. 44zz) generowane jako parametr scenariusza, domyślnie 0%. | Wpływ na przydział pomijalny; mechanizm przydaje się do testów modułu reguł (§8 rozp. 464). |
| E1-D34 | 2026-12-10 | Laureat/finalista olimpiady i laureat konkursu przedmiotowego kuratora z dziedziny będącej przedmiotem E8 (polski, matematyka, język obcy) **zawsze** dostaje zwolnienie z tego przedmiotu (art. 44zx, brak wyniku E8; 100% dolicza moduł reguł). Tytuły z innych dziedzin nie zwalniają. Każda generowana olimpiada jest „z wykazu” (art. 44zzzw). | Art. 44zx ust. 1 uso: „są zwolnieni” — z mocy prawa; ust. 3: równoznaczne z najwyższym wynikiem (fact-check 2026-12-02 na t.j. Dz.U. 2025 poz. 881). Finalista konkursu kuratora nie jest zwolniony. |
| E1-D35 | 2026-12-10 | Art. 44j uso: kandydat z tytułem laureata wojewódzkiego/ponadwojewódzkiego konkursu **przedmiotowego** albo laureata/finalisty **ogólnopolskiej olimpiady przedmiotowej** ma na świadectwie ocenę celującą (6) z przedmiotu tytułu. Tylko te tytuły (decyzja autora) — nie finaliści konkursów kuratora, nie konkursy tematyczne ani „inne zawody”; konkursy artystyczne poza modelem. Regułę sprawdza też walidacja (`K_44J_BRAK_CELUJACEJ`). | Brzmienie art. 44j zweryfikowane w t.j. Dz.U. 2025 poz. 881 i tekście ujednoliconym (stopka 2026-07-28): `agent-outputs/fact-check/2026-12-10-art-44j-uso.md`. „Najwyższa pozytywna ocena” = 6 przyjęte ze skali modelu (rozporządzenia o ocenianiu nie czytano ponownie). |
| E1-D36 | 2026-12-10 | Kandydat przyjęty w rundzie głównej kończy udział w naborze — nie uczestniczy w rundzie uzupełniającej. Runda uzupełniająca obejmuje tylko kandydatów nieprzyjętych w rundzie głównej. | Decyzja autora: kandydat, któremu odpowiada przydział z rundy głównej, nie ma powodu z niego rezygnować; zmiany listy preferencji są możliwe wcześniej, w oknie zmian wniosku (E1-D18). Rozstrzyga otwartą decyzję z `NASTEPNA-SESJA.md` (C). |
| E1-D37 | 2026-12-10 | A6 (wersje wniosku i runda uzupełniająca) w całości **po implementacji silnika** (i modułu reguł). Zmiana wniosku po wynikach E8 (wersja 2) będzie opierać się na **progach z lat poprzednich** (VULCAN 2024–2025, `data/zrodla/`): kandydat porównuje swoje punkty z progami i dopasowuje wniosek do szans. Kolejność prac nad generatorem (zmienia E1-D29): A7, potem A2; A6 po silniku. | Runda uzupełniająca zależy od wyniku rundy głównej (E1-D36) i wolnych miejsc; strategia z progami wymaga punktów 0–200 z modułu reguł. Decyzja autora. |
| E1-D38 | 2026-12-10 | A7 (zróżnicowanie rankingów) w kolejności: (1) model oddziału obsługuje pozycję punktowaną „najlepsza ocena z kilku przedmiotów” (`max(…)`, w tym „język obcy — najwyższa ocena”); (2) generator losuje rzeczywiste zestawy przedmiotów punktowanych z VULCAN 2026 według profilu; (3) pomiar zróżnicowania rankingów na rzeczywistych zestawach; dopiero potem wybór pokrętła A7. | VULCAN 2026 (`scoredSubjects`, 111 oddziałów): ten sam profil ma w różnych szkołach różne przedmioty; 23 oddziały stosują `max(…)`; ok. 27 różnych zestawów (33 z rozróżnieniem kolejności), prawie zawsze z językiem obcym. Wstępny pomiar na profilach generatora: rankingi oddziałów prawie wspólne (Spearman ≥ 0,95 nawet przy ocenach niezależnych od zdolności). Decyzja autora. |

### Założenia

| Id | Data | Założenie | Uzasadnienie / konsekwencja |
| --- | --- | --- | --- |
| E1-Z1 | 2026-12-09 | Modelujemy tylko złożone wnioski, bez „prawdziwych” preferencji. Limit szkół we wniosku to parametr (domyślnie 3). | Metryki liczone wobec wniosku; dłuższe listy (art. 156 ust. 1: organ może zwiększyć limit) to zmiana parametru. |
| E1-Z2 | 2026-12-09 | Warunki przyjęcia z art. 134 ust. 1 pkt 2–6 PO (zaświadczenia lekarskie, orzeczenia) spełnia każdy kandydat. | Filtry dokumentowe, nie kryteria rankingu. |
| E1-Z3 | 2026-12-09 | Zgoda rodziców, stan zdrowia i obywatelstwo (art. 137 ust. 1, art. 143 ust. 1) nie są modelowane. | Brak wpływu na badane właściwości przydziału. |
| E1-Z4 | 2026-12-09 | Wszyscy kandydaci to uczniowie bez orzeczenia o potrzebie kształcenia specjalnego. | Kryterium remisowe „niepełnosprawność kandydata” (art. 131 ust. 2 pkt 2) pozostaje — to inne orzeczenie. |
| E1-Z6 | 2026-12-09 | Kryteria ex-aequo oddziału stosuje się kolejno: następne kryterium tylko przy dalszym remisie. Kryteria z art. 131 ust. 2 w etapie 3 liczą się łącznie, z jednakową wartością (art. 131 ust. 3). | Nie ustalono, czy silnik VULCAN stosuje listę kolejno czy łącznie; kolejność odpowiada brzmieniu regulaminów (np. ZS nr 1 pkt 3). |
| E1-Z7 | 2026-12-09 | Tymczasowe parametry kandydatów w generatorze v0 (wartości przyjęte, nie zmierzone): rozkład ocen 2–6: 5/20/35/30/10%; zachowanie, osiągnięcia (≈15–19%), wolontariat 30%, kryteria remisowe; korelacja przedmiotów E8 przez wspólną zdolność (wychodzi ok. 0,56–0,66; CKE nie publikuje korelacji). Liczba kandydatów = 0,9 × liczba miejsc. E8 nie jest już tymczasowe (E1-D27); rozkład ocen (poziom) i zachowanie zastąpione przez E1-Z8 / E1-D28. | Rozkładu ocen na świadectwie nie publikuje się; wszystkie w `src/nabor/generator/kalibracja.py`. |
| E1-Z8 | 2026-12-10 | Cel kalibracji ocen: 53% **wszystkich** kandydatów ma świadectwo z wyróżnieniem (VULCAN: 56,1% wśród zakwalifikowanych; przy 0,9 kandydata na miejsce kandydaci ≈ zakwalifikowani). Zachowanie: 80% co najmniej bardzo dobre (1–6: 0,5/1,5/5/13/37/43%), waga zdolności w zachowaniu 0,6 (było 0,4). Zastępuje E1-Z7 w części ocen i zachowania. | Brak danych o ocenach i zachowaniu na świadectwach; bez podniesienia zachowania cel ~50% był nieosiągalny (przy 60% ≥ bardzo dobre wychodziło 36%). Liczba niezakwalifikowanych w VULCAN nieznana. |
| E1-Z9 | 2026-12-10 | Tytuły z pierwszeństwem: 90% to laureaci konkursów przedmiotowych kuratora (szczebel wojewódzki), 10% laureaci/finaliści olimpiad ogólnopolskich (w tym 40% laureatów — przyjęte bez danych); dziedziny E8 ok. 1/3 tytułów. Ocena celująca laureata z art. 44j uso **nie** jest generowana do czasu weryfikacji tekstu przepisu w akcie (decyzja autora; po weryfikacji zastąpione przez E1-D35). | Research 2026-12-10 (`agent-outputs/research/2026-12-10-laureaci-olimpiady-kuratorium.md`): Podkarpacie 2025/26 — 340 laureatów konkursów kuratora (źródło wtórne); olimpiad juniorskich niewiele; podział szacunkowy 90–95 / 5–10%, dziedziny E8 25–40%; pewność niska. |
| E1-Z10 | 2026-12-10 | Pozycja punktowana „max(…)” i „język obcy — najwyższa ocena” (lepsza z pierwszego i drugiego języka) są zgodne z art. 134 ust. 2 pkt 2 PO — przyjmujemy praktykę szkół z VULCAN. „Język angielski” w danych VULCAN = `JEZYK_OBCY` (pierwszy język obcy) w modelu. | Przepis mówi o „dwóch obowiązkowych zajęciach wskazanych przez dyrektora”; `max(…)` to interpretacja stosowana w Rzeszowie, nie sprawdzona prawnie. Model nie rozróżnia, który język jest angielskim. |

### Ograniczenia

| Id | Data | Ograniczenie | Dlaczego nie wpływa na cel pracy |
| --- | --- | --- | --- |
| E1-O1 | 2026-12-09 | Bez oddziałów i szkół przysposabiających do pracy. | Inna siatka przedmiotów i inny tryb przyjęć. |
| E1-O2 | 2026-12-09 | Bez lokalizacji szkół i odległości. | Nie jest kryterium przydziału w przepisach; wpływ na preferencje zastępuje generator. |
| E1-O3 | 2026-12-09 | Bez nieotwierania oddziału przy zbyt małej liczbie chętnych. | Decyzja organizacyjna po przydziale, nie element oceny efektywności algorytmów. |
| E1-O4 | 2026-12-09 | Bez zmian liczby miejsc w trakcie naboru (w tym w rekrutacji uzupełniającej). | Pojemność oddziału jest stałą wejściową. |
| E1-O5 | 2026-12-09 | Edukacja zdrowotna i religia/etyka poza pulą przedmiotów punktowanych. | Rozp. Dz.U. 2025 poz. 363 (edukacja zdrowotna nieobowiązkowa w 2025/26) i 2024 poz. 438. |
| E1-O6 | 2026-12-09 | Tylko oddziały ogólnodostępne (art. 134 PO). Poza zakresem: z predyspozycjami, dwujęzyczne, międzynarodowe, sportowe, mistrzostwa sportowego, przygotowania wojskowego, mundurowe, integracyjne dla kandydatów z orzeczeniem — oraz ich sprawdziany wstępne. | Dla algorytmu sprawdzian zmienia tylko dopuszczalność kandydata i zróżnicowanie rankingów — oba efekty kontroluje generator (E1-D12). Do opisania w pracy: model nie odtwarza proporcji miejsc w tych oddziałach w rzeczywistym naborze. |
| E1-O7 | 2026-12-09 | **Ograniczenie systemu:** gdy lista kryteriów ex-aequo się wyczerpie, w rzeczywistości decyduje komisja rekrutacyjna (np. ZS nr 1 pkt 3; klauzule ogólne: I LO pkt IX.3, II LO, ZSEl §7.4). Swobodnej decyzji komisji nie da się odwzorować — model zastępuje ją losowaniem z numerem losowym ze scenariusza (E1-D9). | Losowanie nie jest praktyką Rzeszowa (brak w regulaminach i konfiguracji oddziałów) — to zastępstwo modelowe, do opisania w pracy. Remis po wyczerpaniu listy jest rzadki; wpływ sprawdzić w eksperymentach (np. liczba takich remisów). |

### Odwołane

| Id | Data | Treść | Zastąpione przez |
| --- | --- | --- | --- |
| E1-X1 | 2026-12-09 | Model zawiera wszystkie typy oddziałów z PO; reguły zaczynają od ogólnodostępnego. | E1-O6 |
| E1-X2 | 2026-12-09 | Typ oddziału jako słownik prawny (9 typów). | E1-O6 |
| E1-X3 | 2026-12-09 | Encja `WynikSprawdzianu` (kandydat × szkoła) dodana razem z regułami typów nieogólnodostępnych. | E1-O6 |
| E1-X4 | 2026-12-09 | Usunięcie etykiety profilu oddziału. | E1-D11 |
| E1-X5 | 2026-12-09 | Wniosek bez daty złożenia, z możliwością dodania jej później. | E1-D19 |
| E1-X6 | 2026-12-09 | E1-Z5 (tymczasowe): remis po etapie 3 rozstrzyga losowanie. | E1-D20, E1-Z6, E1-O7 |
| E1-X7 | 2026-12-09 | E1-D7: opcjonalna ocena z religii/etyki i przełącznik w regułach. | E1-D22 |
