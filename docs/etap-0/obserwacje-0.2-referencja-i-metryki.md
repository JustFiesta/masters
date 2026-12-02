# Etap 0 — obserwacje: zadanie 0.2, referencja i to, co mierzymy

Data: 2026-12-02. Status: robocze, nieodobrzone przez autora ani promotora. Dokument zapisuje ustalenia z rozmowy; nie zamyka żadnego zadania z `etap-0-wyniki.md`.

---

## 1. Zadanie 0.2 nie zostanie wykonane

- Ustalenie mechanizmu przydziału w systemie referencyjnym (VULCAN, operator naboru w Rzeszowie) uznajemy za niemożliwe w zakresie tej pracy. Autor potwierdził, że nie ma szans na uzyskanie dokumentacji.
- Konsekwencja: mechanizm referencyjny jest założeniem, a nie ustaleniem. Praca nie twierdzi, że opisuje VULCAN.

## 2. Referencja jest założeniem wyboru

- Wybór referencji nie musi wynikać z ustaleń o systemie. Autor dopuścił wybór DA, losowy lub inny, pod warunkiem jawnego zapisu.
- Rekomendacja (do zatwierdzenia): DA jako referencja stabilna, opisana w literaturze, z IA jako drugim punktem odniesienia, żeby wynik nie zależał od jednego wyboru.
- Wybór nie może być losowy bez uzasadnienia. Uzasadnienie (standard stabilny, opisany w literaturze, zgodny z progami punktowymi z art. 158 ust. 4 — hipoteza, nie ustalenie prawne) musi trafić do pracy.

### Warianty referencji

| Wariant | Plusy | Minusy |
|---|---|---|
| A. DA jako referencja | Stabilny przydział, dobrze opisany w literaturze. | Wnioski dotyczą DA, nie systemu. |
| B. DA i IA jako referencje (rekomendacja) | Wynik nie zależy od jednego wyboru; oba podejścia są realnie stosowane. | Więcej pracy, dłuższy opis. |
| C. Referencja „zgodna z regułami" | Nie wymaga wiedzy o systemie; opisuje wymagania wprost. | Wymaga precyzyjnej definicji, trudniejszej niż się wydaje. |

## 3. Co mierzymy

Na danych syntetycznych, przy parametrach odpowiadających polskim regułom:

1. **Uzasadnioną zazdrość:** liczba par uczniów z zazdrością oraz liczba uczniów, których ona dotyczy.
2. **Efektywność Pareto:** czy przydział można poprawić bez szkody dla nikogo.
3. **Rozkład wyborów:** ilu uczniów dostaje 1., 2., 3. wybór i ilu nie dostaje żadnego.
4. **Liczbę nieprzydzielonych** oraz ich udział w podgrupach (laureaci, oddziały dwujęzyczne).
5. **Czas i skalowalność** przy rosnącej liczbie uczniów i szkół.
6. **Wrażliwość na parametry:** rozkład punktów, korelacja preferencji z wynikami, liczba miejsc.

## 4. Co praca może wnieść

1. **Ilościowy koszt stabilności przy limicie 3 szkół.** Literatura mówi, że DA traci odporność na manipulację przy krótkich listach. Nie wiemy, ile efektywności tracimy w realistycznych warunkach. Symulacja może to zmierzyć.
2. **Kiedy zgodne z regułami wyniki wyglądają niesprawiedliwie.** Można zmierzyć, jak często „gorszy wynik, lepsza szkoła" pojawia się przy stabilnym przydziale i jak często wynika to z priorytetu ustawowego lub z punktów per oddział.
3. **Powtarzalny model reguł z parametrami**, użyteczny także przy dalszych badaniach. Ma wartość nawet wtedy, gdy wyniki będą neutralne.

Wynik „DA wypada dobrze, nic nie trzeba zmieniać" jest dopuszczalnym wynikiem pracy i nie może być ukrywany.

## 5. Ograniczenia

- Wyniki zależą od rozkładów w danych syntetycznych. Trzeba testować kilka rozkładów i raportować zakres wyników, a nie jedną liczbę.
- Praca opisuje, jak mechanizmy zachowują się przy zadanych regułach. Nie opisuje intencji ustawodawcy, bo ustawodawca nie wybrał algorytmu, tylko zapisał reguły (priorytety, limit 3 szkół, punkty per oddział, remisy, etapy).
- Teza pracy nie może twierdzić, że system w Rzeszowie jest błędny lub poprawny.

## 6. Decyzje do podjęcia (nieotwarte)

1. Referencje: wariant A, B czy C? (rekomendacja: B)
2. Zakres metryk: wszystkie z pkt 3, czy zaczynamy od zazdrości, efektywności Pareto i rozkładu wyborów?
3. Czy promotor akceptuje pracę opartą na referencji założonej, a nie ustalonej?

Do czasu decyzji nie zamykamy zadania 0.2 w `etap-0-wyniki.md` i nie zmieniamy sekcji 11 pkt 6 i 8.
