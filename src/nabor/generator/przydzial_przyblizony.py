"""Przybliżony przydział — TYLKO do kalibracji i porównania generatora z VULCAN (E1-D44), do czasu silnika.

Odroczona akceptacja (kandydaci proponują wg wniosku, oddział trzyma najlepszych do pojemności) na
PRZYBLIŻONYCH punktach rekrutacyjnych: E8 × 0,35/0,35/0,3 (zwolniony = 100), oceny z polskiego,
matematyki i 2 pozycji oddziału (6→18, 5→17, 4→14, 3→8, 2→2; pozycja „max” = najlepsza ocena),
wyróżnienie +7, wolontariat +3. Pomija osiągnięcia, pierwszeństwo (art. 132), kryteria ex-aequo
i rundę uzupełniającą. Nie jest mechanizmem referencyjnym ani wynikiem pracy — to miernik pomocniczy.
"""

from collections import defaultdict, deque

from nabor.model.katalogi import Przedmiot, PrzedmiotE8, Zachowanie

PKT_OCENA = {6: 18, 5: 17, 4: 14, 3: 8, 2: 2}


def _ocena(w) -> int:
    return int(w) if hasattr(w, "real") else 2  # „zwolniony” — przybliżenie: najniższa pozytywna


def ma_wyroznienie(k) -> bool:
    """§19 rozp. o ocenianiu (uproszczenie): średnia ocen liczbowych ≥ 4,75 i zachowanie ≥ bardzo dobre."""
    oceny = [int(w) for w in k.oceny.values() if not isinstance(w, str) and hasattr(w, "real")]
    return sum(oceny) / len(oceny) >= 4.75 and k.zachowanie >= Zachowanie.BARDZO_DOBRE


def punkty_bazowe(k) -> float:
    """Część punktów wspólna dla wszystkich oddziałów."""
    return (0.35 * k.wyniki_e8.get(PrzedmiotE8.JEZYK_POLSKI, 100) + 0.35 * k.wyniki_e8.get(PrzedmiotE8.MATEMATYKA, 100)
            + 0.3 * k.wyniki_e8.get(PrzedmiotE8.JEZYK_OBCY, 100)
            + sum(PKT_OCENA[_ocena(k.oceny[p])] for p in (Przedmiot.JEZYK_POLSKI, Przedmiot.MATEMATYKA))
            + 7 * ma_wyroznienie(k) + 3 * k.wolontariat)


def punkty(k, oddzial, baza: float | None = None) -> float:
    b = punkty_bazowe(k) if baza is None else baza
    return b + sum(PKT_OCENA[max(_ocena(k.oceny[p]) for p in poz)] for poz in oddzial.przedmioty_punktowane)


def przydziel(nabor) -> dict[str, list[tuple[float, str]]]:
    """Zwraca {id oddziału: [(punkty, id kandydata), …]} — przyjęci, malejąco wg punktów."""
    kand = {k.id: k for k in nabor.kandydaci}
    odd = {o.id: o for o in nabor.oddzialy}
    baza = {kid: punkty_bazowe(k) for kid, k in kand.items()}
    lista = {w.kandydat_id: list(w.oddzialy) for w in nabor.wnioski}
    nastepny = defaultdict(int)
    trzyma: dict[str, list[tuple[float, str]]] = defaultdict(list)
    wolni = deque(lista)
    while wolni:
        c = wolni.popleft()
        if nastepny[c] >= len(lista[c]):
            continue
        oid = lista[c][nastepny[c]]
        nastepny[c] += 1
        trzyma[oid].append((punkty(kand[c], odd[oid], baza[c]), c))
        trzyma[oid].sort(key=lambda t: (-t[0], t[1]))
        if len(trzyma[oid]) > odd[oid].pojemnosc:
            wolni.append(trzyma[oid].pop()[1])
    return dict(trzyma)


def wg_typu(nabor) -> dict[str, dict]:
    """Przyjęci, udział wyróżnień i średnie punkty przyjętych wg typu szkoły (klucz: TypSzkoly.value)."""
    przyjeci = przydziel(nabor)
    typ = {s.id: s.typ.value for s in nabor.szkoly}
    odd = {o.id: o for o in nabor.oddzialy}
    kand = {k.id: k for k in nabor.kandydaci}
    a: dict[str, list] = defaultdict(lambda: [0, 0, 0.0, 0])
    for o in nabor.oddzialy:
        a[typ[o.szkola_id]][3] += o.pojemnosc
    for oid, lista in przyjeci.items():
        t = typ[odd[oid].szkola_id]
        for pkt, c in lista:
            a[t][0] += ma_wyroznienie(kand[c])
            a[t][1] += 1
            a[t][2] += pkt
    return {t: {"przyjeci": m, "miejsca": mi, "wypelnienie": round(m / mi, 3) if mi else None,
                "wyroznienia": round(w / m, 3) if m else None, "srednie_punkty": round(s / m, 1) if m else None}
            for t, (w, m, s, mi) in a.items()}
