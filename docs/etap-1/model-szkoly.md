# Etap 1 — model szkoły i oddziału

Opis modelu danych szkoły i oddziału: jakie fakty przechowujemy, z jakiego przepisu wynikają i do czego służą. Decyzje i założenia są w `docs/DECYZJE.md` (odesłania `E1-…`). Stan: 2026-12-09. Kod: `src/nabor/model/szkola.py`, słowniki: `src/nabor/model/katalogi.py`.

## Zasada

Szkoła i oddział to **fakty ustalane przez dyrektora lub organ prowadzący** (regulamin, ogłoszenie naboru), bez logiki prawnej (E1-D2). Struktura jest płaska: oddział wskazuje szkołę przez `szkola_id`, a całość zbiera kontener naboru (E1-D10). Obiekty są niezmienne; wariant sytuacji tworzy się kopią: `replace(oddzial, pojemnosc=25)`.

Nie są polami modelu:
- **popularność / prestiż szkoły** — założenie generatora do tworzenia preferencji, nie fakt o szkole (E1-D9);
- **typ oddziału** — wszystkie oddziały są ogólnodostępne (art. 134 PO); pozostałe typy i ich sprawdziany są poza zakresem (E1-O6);
- **lokalizacja** (E1-O2).

## Szkoła

| Pole | Typ | Podstawa | Do czego służy |
| --- | --- | --- | --- |
| `id` | tekst | — | identyfikator syntetyczny |
| `nazwa` | tekst | — | czytelność wyników |
| `typ` | liceum / technikum / branżowa I stopnia | art. 18 ust. 1 pkt 2 lit. a–c PO, art. 134 ust. 1 | generator (różne preferencje) i analiza podgrup; reguły przyjęcia są dla wszystkich trzech typów te same (art. 134) |

## Oddział

| Pole | Typ | Podstawa | Do czego służy |
| --- | --- | --- | --- |
| `id` | tekst | — | identyfikator unikalny w całym naborze; to oddział, nie szkoła, jest jednostką przydziału |
| `szkola_id` | tekst | — | przynależność do szkoły; limit szkół we wniosku liczy się po szkołach (art. 156 ust. 1 PO) |
| `profil` | tekst (np. „mat-fiz”, „technik informatyk”) | ustala dyrektor; nie jest kategorią prawną | analiza wyników w podgrupach; nie wpływa na przydział (E1-D11) |
| `pojemnosc` | liczba całkowita > 0 | PO nie określa liczby miejsc w oddziale; podaje ją regulamin szkoły (np. regulamin I LO, pkt IV.13 — [WTÓRNE], etap-0-wyniki §1) | liczba miejsc; stała w trakcie naboru (E1-O4) |
| `kryteria_ex_aequo` | lista `KryteriumExAequo` (domyślnie: lista ustawowa) | art. 134 ust. 3–4 PO; konfiguracja oddziałów w VULCAN (portal `rzeszowprojekt.edu.com.pl`) | rozstrzyganie remisów punktowych w tym oddziale (E1-D20); patrz niżej |
| `przedmioty_punktowane` | dokładnie 2 pozycje; pozycja = 1 lub więcej przedmiotów, liczy się najlepsza ocena (E1-D38) | art. 134 ust. 2 pkt 2 PO („do danego oddziału tej szkoły”); dyrektor ogłasza je do końca lutego (art. 154 ust. 4 pkt 3 PO); rozp. 464 §4 | punkty za oceny są liczone per oddział; źródło zróżnicowania rankingów między oddziałami (E1-D12) |

**Oddział = grupa rekrutacyjna, nie klasa.** W danych VULCAN jednostką naboru (z własnym limitem miejsc) jest grupa rekrutacyjna. Klasa w szkole ma zwykle 20–35 uczniów, ale grupa może być jej częścią (klasa wielozawodowa w technikum lub szkole branżowej, np. Technikum nr 13: technik leśnik 9 + ochrona środowiska 12 + architektura krajobrazu 15 miejsc) albo kilkoma klasami rekrutowanymi razem (np. II LO „1a/1g biol-chem” 68 = 2 × 34; Technikum nr 6 „technik informatyk” 102 = 3 × 34). Pojemność grup w VULCAN 2026 (111 grup ogólnodostępnych): min 9, Q1 20, mediana 34, średnia 35,8, Q3 35, max 102; 62 grupy po 30–35 miejsc (50 po 34), 29 grup po 9–20 (prawie wyłącznie technika i branżowe), 20 grup po 51–102. W 2024: min 9, mediana 30, max 86; w 2025: min 14, mediana 34, max 102. Dla algorytmu przydziału właściwą jednostką jest grupa — to ona ma limit miejsc.

Przedmioty punktowane:
- polski i matematyka liczą się zawsze i **nie są** wpisywane do pola;
- oba przedmioty pochodzą z puli obowiązkowych zajęć SP (słownik `Przedmiot`, 17 pozycji; bez edukacji zdrowotnej i religii/etyki — E1-O5);
- muszą być różne od siebie oraz od polskiego i matematyki — sprawdzi to walidacja (E1-D8);
- **pozycja „max”** (E1-D38, E1-Z10): pozycja może wymieniać kilka przedmiotów — liczy się najlepsza ocena z nich, np. `(BIOLOGIA, CHEMIA)` = „max(biologia, chemia)”; „język obcy — najwyższa ocena” = `(JEZYK_OBCY, DRUGI_JEZYK_OBCY)`. Tak robi 23 ze 111 oddziałów w VULCAN 2026, a 80 ze 111 punktuje „najwyższą ocenę z języka obcego”. Pozycje są rozłączne. Pojedynczy przedmiot konstruktor zamienia na pozycję jednoelementową;
- w Rzeszowie 2026 ten sam profil ma w różnych szkołach różne przedmioty (np. mat-fiz-ang: fizyka, informatyka albo max(fizyka, informatyka)); prawie każdy oddział punktuje język obcy, więc oddziały różnią się zwykle **jednym** przedmiotem.

## Kryteria ex-aequo

Gdy kandydaci mają równą liczbę punktów, oddział stosuje swoją listę kryteriów **kolejno** — następne tylko przy dalszym remisie (E1-Z6). Gdy lista się wyczerpie, w rzeczywistości decyduje komisja; model zastępuje to losowaniem (ograniczenie systemu, E1-O7).

| Rodzaj | Podstawa | Wylicza się z |
| --- | --- | --- |
| problemy zdrowotne | etap 2, art. 134 ust. 3 PO | `Kandydat.kryteria_remisowe` |
| kryteria art. 131 ust. 2 | etap 3, art. 134 ust. 4 PO; łącznie, jednakowa wartość (art. 131 ust. 3) | `Kandydat.kryteria_remisowe` (liczba spełnionych) |
| suma procentowa E8 | praktyka szkół (m.in. II, VI, VIII, IX, XIV LO, Technikum nr 1 i 9) | `Kandydat.wyniki_e8` |
| punkty za osiągnięcia | praktyka szkół (m.in. II, V LO) | `Kandydat.osiagniecia` |
| ocena z przedmiotu (wskazanego) | praktyka szkół (m.in. Technikum nr 7, 8) | `Kandydat.oceny` |
| ocena zachowania | regulamin ZSEl | `Kandydat.zachowanie` |

Domyślna lista `KRYTERIA_USTAWOWE` zawiera tylko etapy 2–3 (wariant „tylko ustawa”). Źródło praktyki: `agent-outputs/fact-check/2026-12-09-remisy-progi-rzeszow.md`.

## Przykład

```python
Szkola(id="s1", nazwa="I LO", typ=TypSzkoly.LICEUM)
Oddzial(id="s1-a", szkola_id="s1", profil="mat-fiz", pojemnosc=32,
        przedmioty_punktowane=(Przedmiot.FIZYKA, Przedmiot.JEZYK_OBCY))
Oddzial(id="s1-b", szkola_id="s1", profil="biol-chem-ang", pojemnosc=34,
        przedmioty_punktowane=((Przedmiot.JEZYK_OBCY, Przedmiot.DRUGI_JEZYK_OBCY), (Przedmiot.BIOLOGIA, Przedmiot.CHEMIA)))
```

Kandydat do oddziału `s1-a` dostaje punkty za oceny z polskiego, matematyki, fizyki i języka obcego. Ten sam kandydat w oddziale biol-chem (biologia, chemia) może mieć inny wynik — dlatego ranking jest liczony per oddział.

## Poza modelem

Patrz `docs/DECYZJE.md`, etap 1: ograniczenia E1-O1–O6 (m.in. oddziały nieogólnodostępne, nieotwieranie oddziału, zmiany liczby miejsc, lokalizacja).
