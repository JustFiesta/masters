# Etap 1 — model kandydata

Opis modelu danych kandydata: jakie fakty przechowujemy, z jakiego przepisu wynikają i do czego służą. Decyzje i założenia są w `docs/DECYZJE.md` (odesłania `E1-…`). Stan: 2026-12-09. Kod: `src/nabor/model/kandydat.py`, słowniki: `src/nabor/model/katalogi.py`.

## Zasada

Kandydat to **same fakty z dokumentów** (świadectwo, zaświadczenie o wyniku E8, dyplomy), bez punktów i bez logiki prawnej (E1-D2). Punkty, wyróżnienie, pierwszeństwo i kolejność remisów liczy moduł reguł. Obiekty są niezmienne; wariant sytuacji tworzy się kopią: `replace(kandydat, wolontariat=True)`.

## Kandydat

| Pole | Typ | Podstawa | Do czego służy |
| --- | --- | --- | --- |
| `id` | tekst | — | identyfikator syntetyczny |
| `imie`, `nazwisko` | tekst | — | czytelność wyników; nie wpływa na przydział |
| `wyniki_e8` | przedmiot E8 → % (0–100, liczba całkowita) | rozp. 464 §3; CKE | punkty z egzaminu; brak przedmiotu = zwolnienie |
| `oceny` | przedmiot → ocena 1–6 albo „zwolniony” | rozp. 464 §4; art. 134 ust. 2 pkt 2 PO | punkty za polski, matematykę i 2 przedmioty oddziału; średnia do wyróżnienia (E1-D3, E1-D5); laureat konkursu przedmiotowego kuratora i laureat/finalista olimpiady ma 6 z przedmiotu tytułu (art. 44j uso, E1-D35 — pilnuje generator, walidacja tego nie sprawdza) |
| `zachowanie` | ocena zachowania 1–6 | §19 rozp. o ocenianiu | warunek wyróżnienia |
| `zwolnienia` | lista `Zwolnienie` | §8 rozp. 464; art. 44zw, 44zx, 44zz uso | przeliczenie ocen na punkty E8; laureaci olimpiad (E1-D4) |
| `osiagniecia` | lista `Osiagniecie` | rozp. 464 §6; art. 132, 134 ust. 2 pkt 4 PO | punkty za osiągnięcia (limit 18); pierwszeństwo laureatów (E1-D6) |
| `wolontariat` | tak/nie | rozp. 464 §7 | 3 pkt |
| `kryteria_remisowe` | zbiór kryteriów | art. 134 ust. 3 (etap 2), art. 131 ust. 2 pkt 1–7 (etap 3) | rozstrzyganie remisów |

Świadectwa z wyróżnieniem **nie ma** w modelu — wylicza je moduł reguł (E1-D3).

## Osiągnięcie

| Pole | Wartości | Po co |
| --- | --- | --- |
| `zawody_id` | tekst | §6 ust. 2: osiągnięcia z tych samych zawodów liczą się raz; liczenie „dwóch lub więcej tytułów” |
| `rodzaj` | olimpiada ogólnopolska / konkurs kuratora / konkurs z art. 22 ust. 6 uso / inne zawody | wiersz tabeli §6 ust. 1; art. 132 |
| `zakres` | przedmiotowy / tematyczny / interdyscyplinarny / artystyczny / sportowy / wiedzy | wiersz tabeli §6 ust. 1 |
| `szczebel` | międzynarodowy / krajowy / ponadwojewódzki / wojewódzki / powiatowy | wiersz tabeli §6 ust. 1 |
| `tytul` | laureat / finalista / wysokie miejsce | wiersz tabeli §6 ust. 1 |
| `dziedzina` | przedmiot albo brak | zwolnienie z E8 laureata olimpiady (art. 44zx uso) |

## Zwolnienie z E8

| Pole | Wartości |
| --- | --- |
| `podstawa` | cały egzamin (art. 44zw) / przedmiot (art. 44zz) / tytuł laureata lub finalisty (art. 44zx) |
| `przedmiot` | przedmiot E8 albo brak (= cały egzamin) |

## Słowniki

- **Przedmioty (17):** obowiązkowe zajęcia ze świadectwa SP 2025/26 wg rozp. Dz.U. 2025 poz. 363 — polski, język obcy, drugi język obcy, muzyka, plastyka, historia, WOS, przyroda, geografia, biologia, chemia, fizyka, matematyka, informatyka, technika, WF, EDB. Bez edukacji zdrowotnej i religii/etyki (E1-O5); religia/etyka nie występuje w modelu w ogóle (E1-D22).
- **Kryteria remisowe (8):** problemy zdrowotne (etap 2) + 7 kryteriów art. 131 ust. 2.

## Weryfikacja przepisów

Fact-check na tekstach aktów z Dz.U.: `agent-outputs/fact-check/2026-12-09-weryfikacja-model-kandydata.md`. Art. 44zw, 44zx, 44zy, 44zz uso zweryfikowane na tekście ustawy (t.j. Dz.U. 2025 poz. 881, s. 97–99) w `agent-outputs/fact-check/2026-12-02-zasady-rekrutacji-finalny.md`, poz. 1 i 4: zwolnienie z art. 44zx ust. 1 następuje z mocy prawa i jest równoznaczne z najwyższym wynikiem (ust. 3); dotyczy olimpiad z wykazu (art. 44zzzw) — generator zakłada, że każda generowana olimpiada jest w wykazie (E1-D34).

## Poza modelem

Patrz `docs/DECYZJE.md`, etap 1: założenia E1-Z2–Z4 i ograniczenia E1-O1–O6.
