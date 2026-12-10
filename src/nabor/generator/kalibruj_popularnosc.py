"""Kalibracja premii za popularność oddziałów (E1-D41) — tryb wiernej kopii Rzeszowa 2026.

Uruchomienie (z katalogu repozytorium; ok. 1 minuty):
    uv run python -m nabor.generator.kalibruj_popularnosc
    uv run python -m nabor.generator.kalibruj_popularnosc --iteracje 10 --seedy 3

Co robi: każdy oddział dostaje stałą α (wspólną dla wszystkich kandydatów), dodawaną do użyteczności
w modelu preferencji. Pętla: wygeneruj nabory (seedy 0..N-1) z bieżącymi α → policz chętnych na miejsce
w każdym oddziale (średnia z seedów) → α += 0,5·ln(chętni VULCAN / chętni generatora). Na koniec ocena
na innych seedach (N..2N-1) i zapis do data/kalibracja/atrakcyjnosc-oddzialow-2026.json razem z
parametrami scenariusza, dla których policzono premie. Opis: docs/etap-1/generator.md.
Przeliczyć po każdej zmianie parametrów preferencji lub generatora wpływającej na wnioski.
"""

import argparse
import json
from collections import Counter
from datetime import date

import numpy as np

from nabor.generator import kalibracja as K
from nabor.generator import vulcan as V
from nabor.generator.generuj import WERSJA_GENERATORA, ParametryScenariusza, generuj

KROK = 0.5          # tłumienie poprawki (0–1); 1 = pełna poprawka logarytmiczna w jednym kroku
MIN_CHETNI = 0.1    # zabezpieczenie logarytmu


def _chetni_na_miejsce(premie: dict[str, float], seedy: range) -> tuple[list[str], np.ndarray]:
    wyniki = []
    for s in seedy:
        n = generuj(ParametryScenariusza(seed=s), premie=premie)
        wpisy = Counter(o for w in n.wnioski for o in w.oddzialy)
        ids = [o.id for o in n.oddzialy]
        wyniki.append([wpisy[o.id] / o.pojemnosc for o in n.oddzialy])
    return ids, np.mean(wyniki, axis=0)


def _ocena(cel: np.ndarray, gen: np.ndarray) -> dict:
    ranga = lambda x: np.argsort(np.argsort(x, kind="stable"))
    return {"spearman": round(float(np.corrcoef(ranga(cel), ranga(gen))[0, 1]), 3),
            "pearson": round(float(np.corrcoef(cel, gen)[0, 1]), 3),
            "kwantyle_50_75_90_100": [round(float(x), 2) for x in np.quantile(gen, [0.5, 0.75, 0.9, 1])]}


def kalibruj(iteracje: int = 8, liczba_seedow: int = 3) -> dict:
    cel = np.array([r["numberOfCandidatesTakingPartInQualifications"] / r["numberOfOfferedPlaces"] for r in V.rekordy()])
    premie: dict[str, float] = {}
    for it in range(iteracje):
        ids, gen = _chetni_na_miejsce(premie, range(liczba_seedow))
        print(f"iteracja {it + 1}/{iteracje}: Spearman {_ocena(cel, gen)['spearman']}", flush=True)
        premie = {oid: premie.get(oid, 0.0) + KROK * float(np.log(max(c, MIN_CHETNI) / max(g, MIN_CHETNI)))
                  for oid, c, g in zip(ids, cel, gen)}
    _, test = _chetni_na_miejsce(premie, range(liczba_seedow, 2 * liczba_seedow))
    p = ParametryScenariusza()
    return {
        "opis": "Premie za popularność oddziałów (E1-D41): stała α dodawana do użyteczności oddziału, "
                "dopasowana do liczby chętnych na miejsce w VULCAN 2026. Tylko tryb szkoly='rzeszow2026'. "
                "Plik generowany: uv run python -m nabor.generator.kalibruj_popularnosc",
        "data": date.today().isoformat(),
        "wersja_generatora": WERSJA_GENERATORA,
        "iteracje": iteracje,
        "seedy_kalibracji": list(range(liczba_seedow)),
        "parametry": {k: v for k, v in p.jako_slownik().items() if k not in K.PARAMETRY_BEZ_WPLYWU_NA_PREMIE},
        "ocena_na_seedach_testowych": {"seedy": list(range(liczba_seedow, 2 * liczba_seedow)), **_ocena(cel, test)},
        "premie": {oid: round(a, 4) for oid, a in premie.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Kalibracja premii za popularność oddziałów (E1-D41).")
    parser.add_argument("--iteracje", type=int, default=8)
    parser.add_argument("--seedy", type=int, default=3, help="liczba seedów do kalibracji (tyle samo do testu)")
    a = parser.parse_args()
    wynik = kalibruj(a.iteracje, a.seedy)
    K.PLIK_PREMII_POPULARNOSCI.parent.mkdir(parents=True, exist_ok=True)
    K.PLIK_PREMII_POPULARNOSCI.write_text(json.dumps(wynik, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"zapisano: {K.PLIK_PREMII_POPULARNOSCI}; test: {wynik['ocena_na_seedach_testowych']}")


if __name__ == "__main__":
    main()
