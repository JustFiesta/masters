# Następna sesja — stan i co zostało

Ostatnia aktualizacja: 2026-12-10. Aktualizować na koniec każdej sesji (zasada w `CLAUDE.md`).

## Prompt na start (skopiuj do nowej sesji)

```text
Kontynuujemy pracę magisterską (prototyp silnika przydziału kandydatów do szkół, Rzeszów).
Przeczytaj najpierw: docs/NASTEPNA-SESJA.md (stan i lista zadań), docs/PLAN-PRACY.md,
docs/DECYZJE.md (decyzje E0/E1), docs/etap-1/generator.md, docs/etap-1/generator-wzory.md
(wzory i pokrętła generatora) i docs/etap-1/porownania-historia.md.
Uruchom `uv run pytest -q` i `uv run python -m nabor.generator` żeby potwierdzić stan.
Potem streść mi krótko stan i zaproponuj, od którego zadania z listy „Do zrobienia” zaczynamy.
Pracujemy krok po kroku z moją akceptacją; decyzje od razu do DECYZJE.md, plan i pliki etapów na bieżąco.
```

## Stan na koniec sesji 2026-12-10

- **Modele** (`src/nabor/model/`): kandydat, szkoła/oddział, wniosek, kontener `Nabor`; walidacja 22 reguł (`walidacja.md`, w tym art. 44j: `K_44J_BRAK_CELUJACEJ`).
- **E1-D53 — dokument wzorów generatora** `docs/etap-1/generator-wzory.md` (żywy: aktualizować przy każdej zmianie wzoru, stałej lub parametru, razem z `generator.md`); w `generator.md` poprawione nieaktualne wartości (54%, 0,85, 0,9, 1,2, 33 testy).
- **E1-D52 — etap generatora zakończony (na razie), stan v0.9.** Wyróżnienia zostają 54% kandydatów, mediana średniej 4,82 zaakceptowana.
- **E1-D51 / E1-O8** — raport ocen z sekcją E8 a oceny; mediana średniej ucznia 4,82 nie spada bez obniżenia wyróżnień do ≤ 52% (P20).
- **E1-D50** — zachowanie silnie związane z ocenami (99% przy średniej ≥ 4,75), szóstki z łatwych ok. 30% na przedmiot (47% uczniów z ≥ 1 szóstką), r = 0,8, E8 nadal ze średnich Rzeszowa; cel wyróżnień 54% kandydatów ≈ 56,7% przyjętych (E1-D49). Przyjęci LO / T / BS: 84 / 24 / 0,6% wyróżnień, 159 / 118 / 63 pkt; oceny 2–6: 1,6 / 9,5 / 19,8 / 56,6 / 12,5%; mediana średniej 4,82 (P19).
- **E1-D48** — szóstki w przedmiotach głównych ok. 9% (kształt 11/29/30/29/1); oceny 2–6 ogółem 1,2 / 8,1 / 17,9 / 55,1 / 17,8%; udział 2–4 ograniczony do ok. 27% przez 56% wyróżnień (P18).
- **E1-D47** — szóstki z WF/plastyki/muzyki/techniki głównie u zdolniejszych (własny kształt, waga zdolności 0,9), przedmioty główne z cięższym dolnym ogonem, `waga_zdolnosci_w_ocenach` 0,85; religia pominięta (E1-Z13). Przyjęci LO / T / BS: wyróżnienia 84,9 / 26,3 / 0,4%, punkty 160 / 119 / 64 (VULCAN 89 / 27 / 0; 160 / 116 / 63). Same piątki 0,2%, z ≥ 1 szóstką 63%. Otwarte: LO −4 pp, wypełnienie miejsc.
- **E1-D46** — dopasowanie do VULCAN wg typu szkoły (P16): kształt ocen 5/16/21/57,5/0,5%, r = 0,85, cel wyróżnień 56%. Wyróżnienia LO / T / BS 84 / 27 / 0,7% (VULCAN 89 / 27 / 0), punkty 160 / 122 / 70 (160 / 116 / 63). Otwarte: wypełnienie miejsc (odpływ po kwalifikacji w VULCAN?), 16% uczniów z samymi piątkami (koszt dopasowania BS).
- **Generator v0.9** — `zgodnosc_ocen_z_e8` = 0,7: wyróżnienia wśród przyjętych do techników 28% (VULCAN 27%); miernik „przyjęci wg typu szkoły” z przybliżonego przydziału (`przydzial_przyblizony.py`, nie silnik). Otwarte: licea 79% vs 89% i wypełnienie miejsc (generator LO 99% / T 70% / BS 35% vs VULCAN 89 / 83 / 57%) — P15.
- **Generator v0.8** — rozkład ocen: parametr `oszczednosc_szostek` (0 = szeroki, 1 = oszczędny, domyślnie 1), przesunięcia przedmiotów (E1-D43, E1-Z12); research ocen bez danych (`agent-outputs/research/2026-12-10-rozklad-ocen-sp.md`). Możliwe źródło danych: wniosek o informację publiczną (KO Rzeszów / UM Rzeszów) o liczbę świadectw z wyróżnieniem.
- **Generator v0.7** — premia za popularność oddziałów (E1-D41): popularność oddział po oddziale vs VULCAN Spearman 0,98 (P13); po zmianie parametrów preferencji przeliczyć `uv run python -m nabor.generator.kalibruj_popularnosc`.
- **Generator v0.6** — domyślnie wierna kopia Rzeszowa 2026 (25 szkół / 111 oddziałów VULCAN, prawdziwe nazwy, kryteria ex-aequo z portalu; E1-D40, E1-Z11), tryb `losowe` jako opcja; P12: popularność oddziałów vs VULCAN Spearman 0,72.
- **Generator v0.5** — oddziały z rzeczywistych zestawów VULCAN 2026, pozycje punktowane „max” (E1-D38), JSON `nabor/v1`; pomiar P10: rankingi oddziałów prawie wspólne (Spearman ≥ 0,99) — hipoteza do promotora.
- **Generator v0.4** — A5: tytuły z pierwszeństwem (2,1%, 90% kuratorium / 10% olimpiady) i zwolnienia z E8 z art. 44zx (E1-D32–D34, E1-Z9); ocena celująca z art. 44j (E1-D35); P9.
- **Generator v0.3** (`src/nabor/generator/`, opis `docs/etap-1/generator.md`): szkoły kalibrowane na VULCAN Rzeszów 2026 (E1-D24), E8 z centyli CKE (E1-D27), **oceny kalibrowane automatycznie na 53% wyróżnień** (E1-D28, E1-Z8), **losowa liczba oddziałów na szkołę we wniosku (śr. 2,3) i `waga_prestizu` 1,2** — wpisy na miejsce i popyt LO/T/BS zgodne z VULCAN (E1-D30), **osobny `seed_losowania`** (E1-D31).
- **Porównania**: P1–P9 w `docs/etap-1/porownania-historia.md`; P8 = v0.3, P9 = v0.4. Pozostała rozbieżność: mediana chętnych na miejsce 5,8 vs 4,8 (kształt rozkładu).
- **Testy**: 93, wszystkie przechodzą.
- **Raport ocen** — `uv run python -m nabor.generator.raport_ocen <plik.json>` lub `--seed N [--oszczednosc-szostek t] [--waga-zdolnosci-w-ocenach w]`: strona HTML z rozkładem ocen per przedmiot, średnią ucznia, liczbą szóstek/piątek, układami ocen.
- **Decyzje sesji**: E1-D28–D53, E1-Z8–Z14 w `DECYZJE.md`. Generator: A1–A5, A7, A2 zrobione; A6 po silniku (E1-D29, E1-D37).
- **Git**: zmiany tej sesji niezacommitowane (kod generatora, testy, docs, `CLAUDE.md`, `data/porownania/generator-v0.3.json`).

## Do zrobienia

### A. Generator (dokończenie prototypu) — kolejność wg E1-D29 i E1-D37 (A7 → A2; A6 po silniku); szczegóły: tabela „Do dodania” w `generator.md`

1. ~~Rozkład ocen za niski~~ — zrobione (v0.3, E1-D28).
2. ~~Mniej wpisów na miejsce niż w VULCAN~~ — zrobione (v0.3, E1-D30). Otwarte: mediana chętnych na miejsce za wysoka (kształt rozkładu popularności).
3. ~~Rozdzielić seed generatora od `seed_losowania`~~ — zrobione (v0.3, E1-D31).
4. ~~Olimpiady, laureaci, zwolnienia z E8~~ — zrobione (v0.4). Art. 44j uso zweryfikowany i wdrożony (E1-D35). Otwarte: podział tytułów per przedmiot z PDF kuratorium `podsumowanie-konkursow_2025_2026.pdf` (narzędzia nie odczytały — ręcznie).
   A7 — zrobione (E1-D38, E1-D39): pozycje „max”, rzeczywiste zestawy VULCAN, parametr `waga_zdolnosci_w_ocenach`, miernik zróżnicowania rankingów (P10, P11).
   A2 — zrobione (v0.6, E1-D40).
   **Generator: etap zakończony na razie (E1-D52, v0.9). Zadania A zakończone poza A6 (po silniku). Odłożone: wypełnienie miejsc vs VULCAN, LO −4 pp / T −2,5 pp wyróżnień. Następne: część B** (architektura, kontrakt danych, moduł reguł).
5. **Po silniku i module reguł (E1-D37):** wersje wniosku (wersja 2 po wynikach E8 na podstawie progów VULCAN 2024–2025) i runda uzupełniająca (tylko nieprzyjęci, E1-D36).
6. ~~Heterogeniczność rankingów jako jawny parametr~~ — zrobione (E1-D39).
7. ~~Tryb „wierna kopia Rzeszowa 2026” jako domyślny~~ — zrobione (v0.6, E1-D40). Otwarte: kryteria ex-aequo VIII LO / T8 / T9 per oddział (E1-Z11). Popularność oddziałów — rozwiązane premią (E1-D41, P13).

### B. Następny etap wg uzgodnionej kolejności (krok 3)

8. **Architektura, stack i moduły całej aplikacji**: generator → silniki (np. 3, mogą być w innych językach) → moduł metryk; docelowo kontenery (E1-D23).
9. **Kontrakt danych generator ↔ silnik** (JSON Schema vs protobuf) i **model wyniku `Przydzial`**.
10. **Moduł reguł** (punkty 0–200 wg rozp. 464/2025, wyróżnienie §19, pierwszeństwo laureatów, remisy wg list ex-aequo) — silniki go potrzebują; jeszcze nie istnieje.

### C. Otwarte decyzje (pytać użytkownika)

- ~~Czy kandydat przyjęty w rundzie głównej może brać udział w uzupełniającej?~~ Nie (E1-D36).
- Mechanizm referencyjny (DA / IA / inny) — E0-D3: wybór jest założeniem.
- Docelowy format kontraktu (JSON ze schematem czy protobuf).
- Etap 0: „wynik niesprawiedliwy, ale zgodny z regułami” — przykłady; wybór algorytmów do porównania.
