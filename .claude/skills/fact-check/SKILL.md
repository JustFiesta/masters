---
name: fact-check
description: "Użyj, gdy użytkownik chce zweryfikować plik, fragment tekstu lub twierdzenie: źródła, cytowania, przepisy rekrutacyjne i poprawność matematyczną. Wywołanie: /fact-check <ścieżka pliku | tekst | temat>."
argument-hint: "<ścieżka pliku | tekst do sprawdzenia>"
---

# Fact-check

## Cel

Niezależna weryfikacja materiału wskazanego przez użytkownika, z raportem werdyktów zapisanym w `agent-outputs/fact-check/`.

## Kroki

1. Ustal przedmiot weryfikacji z argumentu: `$ARGUMENTS`. Jeśli jest pusty lub niejednoznaczny — zapytaj użytkownika, co sprawdzić, i nie zgaduj.
2. Jeśli to ścieżka — upewnij się, że plik istnieje. Jeśli to tekst — przekaż go dosłownie.
3. Wywołaj subagenta `fact-checker`, przekazując: przedmiot weryfikacji, informację, czy sprawdzać wszystkie twierdzenia, czy wskazany zakres, oraz kontekst (np. rok rekrutacji, jeśli użytkownik go podał).
4. Przedstaw użytkownikowi podsumowanie raportu: liczbę werdyktów w kategoriach, wszystkie `BŁĘDNE` i `PRZESTARZAŁE` oraz ścieżkę do pełnego raportu.
5. Nie wprowadzaj poprawek w sprawdzanym pliku automatycznie. Zaproponuj je i poczekaj na decyzję użytkownika.

## Ograniczenia

- Werdykt `NIEWERYFIKOWALNE` nie jest porażką — nie zamieniaj go na `POPRAWNE` w podsumowaniu.
- Raport ląduje w `agent-outputs/` (poza gitem). Przypomnij użytkownikowi, że istotne ustalenia warto przenieść do dokumentacji śledzonej w repozytorium.
