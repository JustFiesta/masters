# Następna sesja — stan i co zostało

Ostatnia aktualizacja: 2026-12-09. Aktualizować na koniec każdej sesji.

## Prompt na start (skopiuj do nowej sesji)

```text
Kontynuujemy pracę magisterską (prototyp silnika przydziału kandydatów do szkół, Rzeszów).
Przeczytaj najpierw: docs/NASTEPNA-SESJA.md (stan i lista zadań), docs/PLAN-PRACY.md,
docs/DECYZJE.md (decyzje E0/E1), docs/etap-1/generator.md i docs/etap-1/porownania-historia.md.
Uruchom `uv run pytest -q` i `uv run python -m nabor.generator` żeby potwierdzić stan.
Potem streść mi krótko stan i zaproponuj, od którego zadania z listy „Do zrobienia” zaczynamy.
Pracujemy krok po kroku z moją akceptacją; decyzje od razu do DECYZJE.md, plan i pliki etapów na bieżąco.
```

## Stan na koniec sesji 2026-12-09

- **Modele** (`src/nabor/model/`): kandydat, szkoła/oddział, wniosek, kontener `Nabor`; walidacja 21 reguł (`walidacja.md`). Religia/etyka usunięta (E1-D22).
- **Generator v0.2** (`src/nabor/generator/`, opis `docs/etap-1/generator.md`): szkoły kalibrowane na VULCAN Rzeszów 2026 (E1-D24), kandydaci z cech ukrytych, E8 z centyli CKE 2026 przesuniętych do średnich Rzeszowa (E1-D27), wnioski z modelu preferencji (E1-D26), zapis JSON `nabor/v0` (E1-D23).
- **Porównania z rzeczywistością**: `uv run python -m nabor.generator.porownanie`; historia P1–P7 w `docs/etap-1/porownania-historia.md`.
- **Testy**: 60, wszystkie przechodzą (`uv run pytest`).
- **Dane źródłowe**: `data/zrodla/` (VULCAN JSON, PDF-y CKE, wyciąg centyli).
- **Git**: część zmian w stage u użytkownika; niezacommitowane: `porownanie.py`, `porownania-historia.md`, `porownanie-generator-rzeczywistosc.md`, `data/porownania/`, ostatnie zmiany w docs.

## Do zrobienia

### A. Generator (dokończenie prototypu) — szczegóły: tabela „Do dodania” w `generator.md`

1. **Rozkład ocen za niski** — wyróżnienia 21% kandydatów vs 56% zakwalifikowanych w VULCAN (P7). Skalibrować E1-Z7 na ten wskaźnik.
2. **Tryb „wierna kopia Rzeszowa 2026”** — dokładnie 25 szkół / 111 oddziałów z VULCAN (pojemności, prestiż, przedmioty punktowane), losowani tylko kandydaci. Zaproponowane, czeka na decyzję użytkownika.
3. Mniej wpisów na miejsce niż w VULCAN (5,3 vs 6,1) — rozważyć więcej oddziałów na szkołę we wniosku.
4. Rozdzielić seed generatora od `seed_losowania` (losowanie remisów w silniku).
5. Olimpiady, laureaci, zwolnienia z E8 (art. 44zx) — VULCAN: 2,1% olimpijczyków wśród zakwalifikowanych.
6. Wersje wniosku i runda uzupełniająca (E1-D18); strategia kandydata (progi z lat poprzednich).
7. Heterogeniczność rankingów jako jawny parametr (E1-D12).

### B. Następny etap wg uzgodnionej kolejności (krok 3)

8. **Architektura, stack i moduły całej aplikacji**: generator → silniki (np. 3, mogą być w innych językach) → moduł metryk; docelowo kontenery (E1-D23).
9. **Kontrakt danych generator ↔ silnik** (JSON Schema vs protobuf) i **model wyniku `Przydzial`**.
10. **Moduł reguł** (punkty 0–200 wg rozp. 464/2025, wyróżnienie §19, pierwszeństwo laureatów, remisy wg list ex-aequo) — silniki go potrzebują; jeszcze nie istnieje.

### C. Otwarte decyzje (pytać użytkownika)

- Czy kandydat przyjęty w rundzie głównej może brać udział w uzupełniającej?
- Mechanizm referencyjny (DA / IA / inny) — E0-D3: wybór jest założeniem.
- Docelowy format kontraktu (JSON ze schematem czy protobuf).
- Etap 0: „wynik niesprawiedliwy, ale zgodny z regułami” — przykłady; wybór algorytmów do porównania.
