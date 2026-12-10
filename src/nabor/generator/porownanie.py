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
from nabor.generator.generuj import WERSJA_GENERATORA, ParametryScenariusza, generuj
from nabor.model.katalogi import PrzedmiotE8, RodzajZawodow, Tytul, TypSzkoly, Zachowanie, Zakres

REPO = Path(__file__).resolve().parents[3]
VULCAN = REPO / "data" / "zrodla" / "vulcan-rzeszow-stat-2024-2026.json"
KWANTYLE = (0, 0.1, 0.25, 0.5, 0.75, 0.9, 1)
TYPY = {"liceum": TypSzkoly.LICEUM, "technikum": TypSzkoly.TECHNIKUM, "branżowa": TypSzkoly.BRANZOWA_I_STOPNIA}


def _typ_z_nazwy(nazwa: str) -> TypSzkoly:
    n = nazwa.lower()
    return next(t for klucz, t in TYPY.items() if klucz in n)


def _kw(x) -> list[float]:
    return [round(float(np.quantile(x, q)), 2) for q in KWANTYLE]


def wskazniki_vulcan(rok: int = 2026) -> dict:
    rekordy = [r for r in json.loads(VULCAN.read_text(encoding="utf-8"))
               if r["_year"] == rok and r["specificType"] == "GENERAL_AVAILABILITY" and r["numberOfOfferedPlaces"]]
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
        "wyroznienia_wsrod_zakwalifikowanych": round(sum(r["certificatesWithDistinctionCount"] or 0 for r in rekordy) / zakwal, 3),
        "olimpijczycy_wsrod_zakwalifikowanych": round(sum(r["olympiansCount"] or 0 for r in rekordy) / zakwal, 4),
    }


def _ma_wyroznienie(k) -> bool:
    """§19 rozp. o ocenianiu: średnia ocen ≥ 4,75 i zachowanie co najmniej bardzo dobre.
    Uproszczenie do czasu modułu reguł: średnia ze wszystkich ocen liczbowych ze świadectwa."""
    oceny = [int(w) for w in k.oceny.values() if not isinstance(w, str) and hasattr(w, "real")]
    return sum(oceny) / len(oceny) >= 4.75 and k.zachowanie >= Zachowanie.BARDZO_DOBRE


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
        "zwolnieni_z_e8_wsrod_kandydatow": round(sum(bool(k.zwolnienia) for k in n.kandydaci) / len(n.kandydaci), 4),
        "wyroznienia_wsrod_kandydatow": round(sum(map(_ma_wyroznienie, n.kandydaci)) / len(n.kandydaci), 3),
    }


def _srednia_z_seedow(wyniki: list[dict]) -> dict:
    """Średnia i zakres (min–max) każdej wartości liczbowej po seedach."""
    def agreguj(wartosci):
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
    w.append(f"| Olimpijczycy / tytuły z pierwszeństwem (art. 132) | {_pct(v['olimpijczycy_wsrod_zakwalifikowanych'])} zakwalifikowanych | "
             f"{_pct(g['tytuly_pierwszenstwa_wsrod_kandydatow'])} kandydatów |")
    w.append(f"| Zwolnieni z E8 (dowolna podstawa) | — | {_pct(g['zwolnieni_z_e8_wsrod_kandydatow'])} kandydatów |")
    w.append(f"| Zapełnienie miejsc | {_pct(v['zapelnienie'])} | — (wymaga silnika przydziału) |\n")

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
