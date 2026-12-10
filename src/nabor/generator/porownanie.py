"""Porównanie danych z generatora z danymi rzeczywistymi (VULCAN Rzeszów 2026, CKE 2026).

Uruchomienie (z katalogu repozytorium):
    uv run python -m nabor.generator.porownanie                  # seedy 0–9
    uv run python -m nabor.generator.porownanie --seedy 30

Zapisuje:
    docs/etap-1/porownanie-generator-rzeczywistosc.md  — raport (tabele)
    data/porownania/generator-v<wersja>.json            — liczby (do analiz i wykresów)
Opis wskaźników i ich ograniczeń: w raporcie oraz docs/etap-1/generator.md.
"""

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

from nabor.generator import kalibracja as K
from nabor.generator import vulcan as V
from nabor.generator.generuj import WERSJA_GENERATORA, ParametryScenariusza, generuj
from nabor.generator.przydzial_przyblizony import wg_typu
from nabor.model.katalogi import Ocena, Przedmiot, PrzedmiotE8, RodzajZawodow, Tytul, TypSzkoly, Zachowanie, Zakres

REPO = Path(__file__).resolve().parents[3]
KWANTYLE = (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1)
_typ_z_nazwy = V.typ_z_nazwy


def _kw(x) -> list[float]:
    return [round(float(np.quantile(x, q)), 2) for q in KWANTYLE]


def wskazniki_vulcan(rok: int = 2026) -> dict:
    rekordy = V.rekordy(rok)
    miejsca = sum(r["numberOfOfferedPlaces"] for r in rekordy)
    zakwal = sum(r["qualifiedCandidatesCount"] for r in rekordy)
    chetni = [r["numberOfCandidatesTakingPartInQualifications"] / r["numberOfOfferedPlaces"] for r in rekordy]
    miejsca_typ, chetni_typ, szkoly_typ = Counter(), Counter(), {}
    for r in rekordy:
        t = _typ_z_nazwy(r["_school"]).value
        miejsca_typ[t] += r["numberOfOfferedPlaces"]
        chetni_typ[t] += r["numberOfCandidatesTakingPartInQualifications"]
        szkoly_typ.setdefault(t, set()).add(r["_school"])
    return {
        "szkoly": len({r["_school"] for r in rekordy}),
        "szkoly_wg_typu": {t: len(s) for t, s in szkoly_typ.items()},
        "oddzialy": len(rekordy),
        "miejsca": miejsca,
        "udzial_miejsc_wg_typu": {t: round(m / miejsca, 3) for t, m in miejsca_typ.items()},
        "chetni_na_miejsce_wg_typu": {t: round(chetni_typ[t] / m, 2) for t, m in miejsca_typ.items()},
        "pojemnosc_kwantyle": _kw([r["numberOfOfferedPlaces"] for r in rekordy]),
        "chetni_na_miejsce_kwantyle": _kw(chetni),
        "wpisy_na_miejsce": round(sum(r["numberOfCandidatesTakingPartInQualifications"] for r in rekordy) / miejsca, 2),
        "zapelnienie": round(zakwal / miejsca, 3),
        "przyjeci_wg_typu": _vulcan_przyjeci_wg_typu(rekordy),
        "wyroznienia_wsrod_zakwalifikowanych": round(sum(r["certificatesWithDistinctionCount"] or 0 for r in rekordy) / zakwal, 3),
        "olimpijczycy_wsrod_zakwalifikowanych": round(sum(r["olympiansCount"] or 0 for r in rekordy) / zakwal, 4),
    }


def _ma_wyroznienie(k) -> bool:
    """§19 rozp. o ocenianiu: średnia ocen ≥ 4,75 i zachowanie co najmniej bardzo dobre.
    Uproszczenie do czasu modułu reguł: średnia ze wszystkich ocen liczbowych ze świadectwa."""
    oceny = [int(w) for w in k.oceny.values() if not isinstance(w, str) and hasattr(w, "real")]
    return sum(oceny) / len(oceny) >= 4.75 and k.zachowanie >= Zachowanie.BARDZO_DOBRE


# Przybliżone punkty rekrutacyjne — TYLKO do miernika zróżnicowania rankingów, do czasu modułu reguł (B10).
# E8 × 0,35/0,35/0,3 (zwolniony = 100); oceny wg §4 rozp. 464 (6→18, 5→17, 4→14, 3→8, 2→2) z polskiego,
# matematyki i 2 pozycji oddziału (pozycja „max” = najlepsza ocena); wyróżnienie +7; wolontariat +3.
# Pomija osiągnięcia, pierwszeństwo (art. 132) i remisy.
_PKT_OCENA = {6: 18, 5: 17, 4: 14, 3: 8, 2: 2}


def _ocena_liczbowa(w) -> int:
    return int(w) if hasattr(w, "real") else 2  # „zwolniony” — przybliżenie: najniższa pozytywna


def zroznicowanie_rankingow(n) -> dict:
    """E1-D39: jak podobne są rankingi oddziałów o różnych zestawach przedmiotów punktowanych.
    Zwraca min i medianę korelacji Spearmana oraz wspólnej czołówki 30% po wszystkich parach zestawów."""
    from itertools import combinations

    k = n.kandydaci
    baza = np.array([
        0.35 * x.wyniki_e8.get(PrzedmiotE8.JEZYK_POLSKI, 100) + 0.35 * x.wyniki_e8.get(PrzedmiotE8.MATEMATYKA, 100)
        + 0.3 * x.wyniki_e8.get(PrzedmiotE8.JEZYK_OBCY, 100)
        + sum(_PKT_OCENA[_ocena_liczbowa(x.oceny[p])] for p in (Przedmiot.JEZYK_POLSKI, Przedmiot.MATEMATYKA))
        + 7 * _ma_wyroznienie(x) + 3 * x.wolontariat
        for x in k
    ])
    zestawy = sorted({frozenset(o.przedmioty_punktowane) for o in n.oddzialy}, key=str)
    punkty = {z: baza + np.array([sum(_PKT_OCENA[max(_ocena_liczbowa(x.oceny[p]) for p in poz)] for poz in z) for x in k])
              for z in zestawy}
    ranga = {z: np.argsort(np.argsort(v, kind="stable")) for z, v in punkty.items()}
    q = max(1, int(0.3 * len(k)))
    czolowka = {z: set(np.argsort(-v, kind="stable")[:q].tolist()) for z, v in punkty.items()}
    if len(zestawy) < 2:
        return {"zestawy": len(zestawy), "spearman_min": 1.0, "spearman_mediana": 1.0, "czolowka30_min": 1.0, "czolowka30_mediana": 1.0}
    rs = [float(np.corrcoef(ranga[a], ranga[b])[0, 1]) for a, b in combinations(zestawy, 2)]
    cz = [len(czolowka[a] & czolowka[b]) / q for a, b in combinations(zestawy, 2)]
    return {"zestawy": len(zestawy), "spearman_min": round(min(rs), 4), "spearman_mediana": round(float(np.median(rs)), 4),
            "czolowka30_min": round(min(cz), 3), "czolowka30_mediana": round(float(np.median(cz)), 3)}


def _chetni_per_oddzial_vs_vulcan(n, wpisy) -> dict | None:
    """Tylko tryb rzeszow2026 (E1-D40): oddziały generatora w tej samej kolejności co V.oddzialy().
    Korelacja (Spearman i Pearson) chętnych na miejsce w oddziale: generator vs VULCAN 2026."""
    wzory = V.oddzialy()
    if len(n.oddzialy) != len(wzory) or any(o.pojemnosc != w.pojemnosc for o, w in zip(n.oddzialy, wzory)):
        return None
    rzecz = np.array([r["numberOfCandidatesTakingPartInQualifications"] / r["numberOfOfferedPlaces"] for r in V.rekordy()])
    gen = np.array([wpisy[o.id] / o.pojemnosc for o in n.oddzialy])
    ranga = lambda x: np.argsort(np.argsort(x, kind="stable"))
    return {"spearman": round(float(np.corrcoef(ranga(rzecz), ranga(gen))[0, 1]), 3),
            "pearson": round(float(np.corrcoef(rzecz, gen)[0, 1]), 3)}


def wskazniki_generatora(seed: int) -> dict:
    n = generuj(ParametryScenariusza(seed=seed))
    typ_szkoly = {s.id: s.typ.value for s in n.szkoly}
    miejsca = sum(o.pojemnosc for o in n.oddzialy)
    wpisy = Counter(o for w in n.wnioski for o in w.oddzialy)
    pierwsze = Counter(typ_szkoly[next(o.szkola_id for o in n.oddzialy if o.id == w.oddzialy[0])] for w in n.wnioski)
    miejsca_typ, wpisy_typ = Counter(), Counter()
    for o in n.oddzialy:
        miejsca_typ[typ_szkoly[o.szkola_id]] += o.pojemnosc
        wpisy_typ[typ_szkoly[o.szkola_id]] += wpisy[o.id]
    przedmioty_e8 = sorted(PrzedmiotE8, key=lambda p: p.value)
    e8 = np.array([[k.wyniki_e8.get(p, np.nan) for p in przedmioty_e8] for k in n.kandydaci], dtype=float)
    return {
        "szkoly": len(n.szkoly),
        "oddzialy": len(n.oddzialy),
        "miejsca": miejsca,
        "kandydaci": len(n.kandydaci),
        "udzial_miejsc_wg_typu": {t: round(m / miejsca, 3) for t, m in miejsca_typ.items()},
        "chetni_na_miejsce_wg_typu": {t: round(wpisy_typ[t] / m, 2) for t, m in miejsca_typ.items()},
        "udzial_pierwszych_wyborow_wg_typu": {t: round(pierwsze[t] / len(n.wnioski), 3) for t in miejsca_typ},
        "pojemnosc_kwantyle": _kw([o.pojemnosc for o in n.oddzialy]),
        "chetni_na_miejsce_kwantyle": _kw([wpisy[o.id] / o.pojemnosc for o in n.oddzialy]),
        "wpisy_na_miejsce": round(sum(wpisy.values()) / miejsca, 2),
        "e8_srednia": dict(zip((p.value for p in przedmioty_e8), np.nanmean(e8, 0).round(1).tolist())),
        "e8_mediana": dict(zip((p.value for p in przedmioty_e8), np.nanmedian(e8, 0).tolist())),
        "tytuly_pierwszenstwa_wsrod_kandydatow": round(sum(any(
            o.rodzaj in (RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA, RodzajZawodow.KONKURS_KURATORA) and o.zakres is Zakres.PRZEDMIOTOWY
            and (o.rodzaj is RodzajZawodow.OLIMPIADA_OGOLNOPOLSKA or o.tytul is Tytul.LAUREAT) for o in k.osiagniecia)
            for k in n.kandydaci) / len(n.kandydaci), 4),
        "zroznicowanie_rankingow": zroznicowanie_rankingow(n),
        "chetni_per_oddzial_vs_vulcan": _chetni_per_oddzial_vs_vulcan(n, wpisy),
        "zwolnieni_z_e8_wsrod_kandydatow": round(sum(bool(k.zwolnienia) for k in n.kandydaci) / len(n.kandydaci), 4),
        "wyroznienia_wsrod_kandydatow": round(sum(map(_ma_wyroznienie, n.kandydaci)) / len(n.kandydaci), 3),
        **_rozklad_ocen(n),
        "przyjeci_wg_typu": wg_typu(n),
    }


def _vulcan_przyjeci_wg_typu(rekordy) -> dict:
    """Zakwalifikowani wg typu szkoły: wyróżnienia, średnie punkty (ważone liczbą zakwalifikowanych), wypełnienie."""
    a: dict[str, list] = {}
    for r in rekordy:
        t = _typ_z_nazwy(r["_school"]).value
        x = a.setdefault(t, [0, 0, 0.0, 0])
        q = r["qualifiedCandidatesCount"] or 0
        x[0] += r["certificatesWithDistinctionCount"] or 0
        x[1] += q
        x[2] += (r["averageScore"] or 0) * q
        x[3] += r["numberOfOfferedPlaces"]
    return {t: {"przyjeci": m, "miejsca": mi, "wypelnienie": round(m / mi, 3), "wyroznienia": round(w / m, 3),
                "srednie_punkty": round(s / m, 1)} for t, (w, m, s, mi) in a.items()}


def _rozklad_ocen(n) -> dict:
    """Rozkład wszystkich ocen ze świadectw i odsetek kandydatów z ≥ 1 szóstką (E1-D43)."""
    oceny = [int(o) for k in n.kandydaci for o in k.oceny.values() if isinstance(o, Ocena)]
    return {
        "udzial_ocen": {str(o): round(oceny.count(o) / len(oceny), 3) for o in range(2, 7)},
        "kandydaci_z_szostka": round(sum(any(o == Ocena.CELUJACY for o in k.oceny.values()) for k in n.kandydaci) / len(n.kandydaci), 3),
    }


def _srednia_z_seedow(wyniki: list[dict]) -> dict:
    """Średnia i zakres (min–max) każdej wartości liczbowej po seedach."""
    def agreguj(wartosci):
        if wartosci[0] is None:
            return None
        if isinstance(wartosci[0], dict):
            return {k: agreguj([w[k] for w in wartosci]) for k in wartosci[0]}
        if isinstance(wartosci[0], list):
            return [agreguj([w[i] for w in wartosci]) for i in range(len(wartosci[0]))]
        a = np.array(wartosci, dtype=float)
        return {"srednia": round(float(a.mean()), 3), "min": round(float(a.min()), 3), "max": round(float(a.max()), 3)}
    return agreguj(wyniki)


def _f(x, nawias=True) -> str:
    if isinstance(x, dict) and "srednia" in x:
        s = f"{x['srednia']:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        if nawias and x["min"] != x["max"]:
            s += f" ({x['min']:g}–{x['max']:g})".replace(".", ",")
        return s
    return f"{x:g}".replace(".", ",") if isinstance(x, (int, float)) else str(x)


def _pct(x) -> str:
    if isinstance(x, dict):
        return f"{100 * x['srednia']:.1f}% ({100 * x['min']:.1f}–{100 * x['max']:.1f})".replace(".", ",")
    return f"{100 * x:.1f}%".replace(".", ",")


def raport(v: dict, g: dict, seedy: list[int]) -> str:
    cke = json.loads(K.ZRODLO_CENTYLI_E8.read_text(encoding="utf-8"))["parametry"]
    w = []
    w.append("# Porównanie: generator vs dane rzeczywiste\n")
    w.append(f"Plik generowany automatycznie — **nie edytować ręcznie**. Odtworzenie: "
             f"`uv run python -m nabor.generator.porownanie --seedy {len(seedy)}`.\n")
    w.append(f"- Data: {date.today().isoformat()}; generator v{WERSJA_GENERATORA}; scenariusz domyślny; "
             f"seedy {seedy[0]}–{seedy[-1]} ({len(seedy)} prób). Wartość generatora = średnia z prób (w nawiasie min–max).")
    w.append("- Rzeczywistość: VULCAN Rzeszów 2026, oddziały ogólnodostępne z miejscami "
             "(`data/zrodla/vulcan-rzeszow-stat-2024-2026.json`; filtr opisany w `generator.md`); "
             "E8: CKE 2026 kraj (źródło pierwotne) i średnie Rzeszowa (wtórne).")
    w.append("- Liczby surowe: `data/porownania/generator-v" + WERSJA_GENERATORA + ".json`.")
    w.append("- Historia wszystkich porównań (także wcześniejszych wersji generatora): `porownania-historia.md`.\n")

    w.append("## 1. Struktura szkół\n")
    w.append("| Wskaźnik | VULCAN 2026 | Generator |\n| --- | --- | --- |")
    w.append(f"| Szkoły | {v['szkoly']} | {_f(g['szkoly'])} |")
    w.append(f"| Oddziały | {v['oddzialy']} | {_f(g['oddzialy'])} |")
    w.append(f"| Miejsca | {v['miejsca']} | {_f(g['miejsca'])} |")
    for t in TypSzkoly:
        w.append(f"| Udział miejsc: {t.value} | {_pct(v['udzial_miejsc_wg_typu'].get(t.value, 0))} | "
                 f"{_pct(g['udzial_miejsc_wg_typu'][t.value])} |")
    w.append("\n**Pojemność oddziału (kwantyle 0 / 10 / 25 / 50 / 75 / 90 / 100%)**\n")
    w.append("| | " + " | ".join(f"{int(q * 100)}%" for q in KWANTYLE) + " |\n" + "| --- " * (len(KWANTYLE) + 1) + "|")
    w.append("| VULCAN | " + " | ".join(_f(x) for x in v["pojemnosc_kwantyle"]) + " |")
    w.append("| Generator | " + " | ".join(_f(x, False) for x in g["pojemnosc_kwantyle"]) + " |\n")

    w.append("## 2. Popyt na oddziały\n")
    w.append("Chętni = kandydaci, którzy wpisali oddział na dowolnej pozycji wniosku.\n")
    w.append("| Chętni na miejsce | " + " | ".join(f"{int(q * 100)}%" for q in KWANTYLE) + " |\n" + "| --- " * (len(KWANTYLE) + 1) + "|")
    w.append("| VULCAN | " + " | ".join(_f(x) for x in v["chetni_na_miejsce_kwantyle"]) + " |")
    w.append("| Generator | " + " | ".join(_f(x, False) for x in g["chetni_na_miejsce_kwantyle"]) + " |\n")
    w.append("| Wskaźnik | VULCAN 2026 | Generator |\n| --- | --- | --- |")
    w.append(f"| Wpisy we wnioskach na 1 miejsce | {_f(v['wpisy_na_miejsce'])} | {_f(g['wpisy_na_miejsce'])} |")
    for t in TypSzkoly:
        w.append(f"| Chętni na miejsce: {t.value} | {_f(v['chetni_na_miejsce_wg_typu'].get(t.value, 0))} | "
                 f"{_f(g['chetni_na_miejsce_wg_typu'][t.value])} |")
    for t in TypSzkoly:
        w.append(f"| 1. wybór vs udział miejsc: {t.value} | — (brak w danych) | "
                 f"{_pct(g['udzial_pierwszych_wyborow_wg_typu'][t.value])} vs {_pct(g['udzial_miejsc_wg_typu'][t.value])} |")
    w.append("")

    w.append("## 3. Kandydaci\n")
    w.append("| Wskaźnik | Rzeczywistość | Generator |\n| --- | --- | --- |")
    rzeszow = K.E8_SREDNIA_DOCELOWA
    for p, klucz in (("jezyk_polski", "jezyk_polski"), ("matematyka", "matematyka"), ("jezyk_obcy", "jezyk_angielski")):
        w.append(f"| E8 {p}: średnia | Rzeszów {_f(rzeszow[p])} (kraj {cke[klucz]['srednia']}) | {_f(g['e8_srednia'][p])} |")
        w.append(f"| E8 {p}: mediana | kraj {cke[klucz]['mediana']} (Rzeszów: brak) | {_f(g['e8_mediana'][p])} |")
    w.append(f"| Świadectwa z wyróżnieniem | {_pct(v['wyroznienia_wsrod_zakwalifikowanych'])} zakwalifikowanych | "
             f"{_pct(g['wyroznienia_wsrod_kandydatow'])} kandydatów |")
    w.append("| Oceny na świadectwie: udział 2 / 3 / 4 / 5 / 6 | brak danych (E1-Z7) | "
             + " / ".join(_pct(g["udzial_ocen"][str(o)]) for o in range(2, 7)) + " |")
    w.append(f"| Kandydaci z co najmniej jedną szóstką | brak danych | {_pct(g['kandydaci_z_szostka'])} |")
    w.append(f"| Olimpijczycy / tytuły z pierwszeństwem (art. 132) | {_pct(v['olimpijczycy_wsrod_zakwalifikowanych'])} zakwalifikowanych | "
             f"{_pct(g['tytuly_pierwszenstwa_wsrod_kandydatow'])} kandydatów |")
    w.append(f"| Zwolnieni z E8 (dowolna podstawa) | — | {_pct(g['zwolnieni_z_e8_wsrod_kandydatow'])} kandydatów |")
    w.append(f"| Zapełnienie miejsc | {_pct(v['zapelnienie'])} | — (wymaga silnika przydziału) |\n")
    c = g.get("chetni_per_oddzial_vs_vulcan")
    if c:
        w.append("**Oddział po oddziale (tryb wiernej kopii, E1-D40):** korelacja chętnych na miejsce w każdym z 111 oddziałów, "
                 f"generator vs VULCAN 2026 — Spearman {_f(c['spearman'])}, Pearson {_f(c['pearson'])} (1 = ten sam porządek popularności).\n")
    w.append("**Przyjęci wg typu szkoły — PRZYBLIŻONY przydział (E1-D44):** generator: odroczona akceptacja na przybliżonych "
             "punktach (`przydzial_przyblizony.py`: bez osiągnięć, pierwszeństwa, remisów i rundy uzupełniającej) — miernik "
             "pomocniczy do czasu silnika; VULCAN: zakwalifikowani w oddziałach ogólnodostępnych.\n")
    w.append("| Typ szkoły | Wyróżnienia: VULCAN | generator | Średnie punkty: VULCAN | generator | Wypełnienie miejsc: VULCAN | generator |")
    w.append("| --- | --- | --- | --- | --- | --- | --- |")
    for t, vv in v["przyjeci_wg_typu"].items():
        gg = g["przyjeci_wg_typu"].get(t)
        if gg:
            w.append(f"| {t} | {_pct(vv['wyroznienia'])} | {_pct(gg['wyroznienia'])} | {_f(vv['srednie_punkty'])} | "
                     f"{_f(gg['srednie_punkty'])} | {_pct(vv['wypelnienie'])} | {_pct(gg['wypelnienie'])} |")
    w.append("")
    z = g["zroznicowanie_rankingow"]
    w.append("## 4. Zróżnicowanie rankingów oddziałów (E1-D39)\n")
    w.append("Pary zestawów przedmiotów punktowanych w wygenerowanym naborze; **przybliżone punkty** (E8, oceny §4 z polskiego, "
             "matematyki i 2 pozycji z „max”, wyróżnienie, wolontariat; bez osiągnięć, pierwszeństwa i remisów) — do czasu modułu reguł. "
             "1 = identyczne rankingi. Danych rzeczywistych do porównania brak.\n")
    w.append("| Wskaźnik | Generator |\n| --- | --- |")
    w.append(f"| Liczba różnych zestawów | {_f(z['zestawy'])} |")
    def _f3(x):
        return (f"{x['srednia']:.3f} ({x['min']:.3f}–{x['max']:.3f})" if isinstance(x, dict) else f"{x:.3f}").replace(".", ",")
    w.append(f"| Spearman: min / mediana | {_f3(z['spearman_min'])} / {_f3(z['spearman_mediana'])} |")
    w.append(f"| Wspólna czołówka 30%: min / mediana | {_pct(z['czolowka30_min'])} / {_pct(z['czolowka30_mediana'])} |\n")

    w.append("## Jak czytać i ograniczenia\n")
    w.append("- **Semantyka pól VULCAN nie jest udokumentowana.** „Chętni” (`numberOfCandidatesTakingPartInQualifications`) "
             "mogą obejmować kandydatów spoza Rzeszowa; „wyróżnienia” i „olimpijczycy” są liczone wśród zakwalifikowanych "
             "do oddziału — w generatorze wśród wszystkich kandydatów, bo przydziału jeszcze nie ma. Porównania są orientacyjne.")
    w.append("- **Wyróżnienie w generatorze** liczone uproszczenie: średnia wszystkich ocen ze świadectwa ≥ 4,75 "
             "i zachowanie ≥ bardzo dobre (§19 rozp. o ocenianiu); docelowo liczy je moduł reguł (E1-D3).")
    w.append("- Wskaźniki wymagające przydziału (progi, średnia przyjętych, zapełnienie) da się porównać dopiero po "
             "implementacji silnika — wtedy dopisać je do tego skryptu.")
    w.append("- Rozkład ocen ze świadectwa jest założeniem (E1-Z7, E1-Z8); od v0.3 generator kalibruje go na udział wyróżnień (E1-D28), więc ten wskaźnik nie jest już niezależnym sprawdzianem.")
    return "\n".join(w) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Porównanie generatora z danymi rzeczywistymi.")
    parser.add_argument("--seedy", type=int, default=10, help="liczba prób (seedy 0..N-1)")
    a = parser.parse_args()
    seedy = list(range(a.seedy))
    v = wskazniki_vulcan()
    g = _srednia_z_seedow([wskazniki_generatora(s) for s in seedy])

    json_plik = REPO / "data" / "porownania" / f"generator-v{WERSJA_GENERATORA}.json"
    json_plik.parent.mkdir(parents=True, exist_ok=True)
    json_plik.write_text(json.dumps({
        "data": date.today().isoformat(), "wersja_generatora": WERSJA_GENERATORA,
        "scenariusz": ParametryScenariusza().jako_slownik(), "seedy": seedy,
        "kwantyle": list(KWANTYLE), "vulcan_2026": v, "generator": g,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    md_plik = REPO / "docs" / "etap-1" / "porownanie-generator-rzeczywistosc.md"
    md_plik.write_text(raport(v, g, seedy), encoding="utf-8")
    print(f"zapisano: {md_plik.relative_to(REPO)}, {json_plik.relative_to(REPO)}")


if __name__ == "__main__":
    main()
