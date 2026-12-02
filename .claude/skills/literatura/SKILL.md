---
name: literatura
description: "Użyj, gdy użytkownik chce zbadać temat w literaturze lub przepisach i dostać zweryfikowaną notatkę z bibliografią. Łańcuch: researcher, potem fact-checker. Wywołanie: /literatura <temat lub pytanie>."
argument-hint: "<temat lub pytanie>"
---

# Literatura

## Cel

Notatka z researchu na zadany temat, sprawdzona przez fact-checkera, z jawnie oznaczonym poziomem pewności i bibliografią.

## Kroki

1. Ustal temat z argumentu: `$ARGUMENTS`. Jeśli jest pusty lub zbyt szeroki (np. „matching”) — zaproponuj 2–3 zawężenia i zapytaj użytkownika.
2. Wywołaj subagenta `researcher` z tematem, oczekiwaną głębokością i ewentualnymi źródłami podanymi przez użytkownika. Wynik: notatka w `agent-outputs/research/`.
3. Wywołaj subagenta `fact-checker` na tej notatce. Wynik: raport w `agent-outputs/fact-check/`.
4. Jeśli raport zawiera werdykty `BŁĘDNE` lub `PRZESTARZAŁE` — przekaż je researcherowi do jednej rundy poprawek, wskazując konkretne pozycje. Nie wykonuj więcej niż jednej rundy bez zgody użytkownika.
5. Przedstaw użytkownikowi TL;DR notatki, najważniejsze źródła, listę twierdzeń niezweryfikowanych i otwarte pytania oraz ścieżki do obu plików.

## Ograniczenia

- Nie przedstawiaj twierdzeń `NIEWERYFIKOWALNE` lub `[HIPOTEZA]` jako faktów.
- Nie formułuj pytań ani hipotez badawczych pracy.
- Wyniki są w `agent-outputs/` (poza gitem). Przypomnij, że to, co ma trafić do pracy, warto przenieść do śledzonej dokumentacji.
