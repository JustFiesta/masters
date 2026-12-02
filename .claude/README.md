# Konfiguracja Claude Code

`../CLAUDE.md` jest automatycznie ładowanym, wspólnym kontekstem projektu. Import `@.claude/starting-prompt.md` dołącza pełną treść promptu startowego do kontekstu każdej nowej sesji Claude Code rozpoczętej w tym repozytorium. Plik nie uruchamia się jako osobna komenda — jest ładowany jako część instrukcji projektu.

## Struktura

- `settings.json` — wspólne ustawienia projektu: zezwala na WebSearch, odczytowe komendy git i zapis w `agent-outputs/`; blokuje odczyt `.env`/sekretów oraz `git push`. Ustawienia osobiste trzymaj w `settings.local.json` (ignorowany przez git).
- `agents/` — wyspecjalizowani subagenci (opis niżej).
- `skills/` — komendy slash: `/fact-check`, `/literatura`.
- `templates/agent.md`, `templates/skill/SKILL.md` — wzory nowych agentów i skills.

## Agenci

| Agent | Model | Rola | Zapisuje do |
|---|---|---|---|
| `researcher` | sonnet | Przegląd literatury i przepisów, przystępne wyjaśnienia | `agent-outputs/research/` |
| `fact-checker` | opus | Weryfikacja źródeł, cytowań, przepisów i matematyki; tylko raport | `agent-outputs/fact-check/` |
| `developer` | sonnet | Implementacja i testy prototypu według zatwierdzonej specyfikacji | kod + `agent-outputs/dev/` |
| `statystyk` | opus | Metryki, plan eksperymentów, analiza wyników | `agent-outputs/statystyka/` |
| `architekt` | opus | Moduły, model danych, interfejsy, opcje stosu (ADR) | `agent-outputs/architektura/` |

Wywołanie: Claude sam dobiera agenta na podstawie pola `description` albo poproś wprost, np. „użyj agenta statystyk, żeby zdefiniować metrykę justified envy”. Lista agentów: `/agents`.

Typowy przepływ: `researcher` → `fact-checker` → (`statystyk` dla metryk) → `architekt` → `developer` → `fact-checker`/`statystyk` do weryfikacji wyników.

## agent-outputs/

Katalog roboczy agentów, ignorowany przez git. To, co ma zostać w pracy (ustalenia, zaakceptowane ADR, bibliografia), przenoś ręcznie do śledzonej dokumentacji.
