"""Uruchomienie: uv run python -m nabor.generator --seed 1 --wyjscie wyniki/nabor-seed1.json"""

import argparse
from collections import Counter

from nabor.generator.generuj import WERSJA_GENERATORA, ParametryScenariusza, generuj
from nabor.io_json import zapisz
from nabor.model.walidacja import waliduj


def main() -> None:
    parser = argparse.ArgumentParser(description="Generator syntetycznego naboru (prototyp v0).")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--szkoly", choices=("rzeszow2026", "losowe"), default="rzeszow2026",
                        help="rzeszow2026 = wierna kopia VULCAN 2026 (domyślnie); losowe = szkoły losowane z list empirycznych")
    parser.add_argument("--seed-losowania", type=int, default=None, help="losowanie remisów w silniku (domyślnie = --seed)")
    parser.add_argument("--kandydaci-na-miejsce", type=float, default=None)
    parser.add_argument("--max-szkol", type=int, default=3)
    parser.add_argument("--wyjscie", default=None, help="ścieżka pliku JSON (bez niej: tylko podsumowanie)")
    a = parser.parse_args()

    pola = {"seed": a.seed, "seed_losowania": a.seed_losowania, "szkoly": a.szkoly, "max_szkol": a.max_szkol}
    if a.kandydaci_na_miejsce is not None:
        pola["kandydaci_na_miejsce"] = a.kandydaci_na_miejsce
    p = ParametryScenariusza(**pola)
    nabor = generuj(p)

    bledy = waliduj(nabor)
    miejsca = sum(o.pojemnosc for o in nabor.oddzialy)
    pierwszy = Counter(w.oddzialy[0] for w in nabor.wnioski)
    print(f"szkoły: {len(nabor.szkoly)}, oddziały: {len(nabor.oddzialy)}, miejsca: {miejsca}, "
          f"kandydaci: {len(nabor.kandydaci)}, wnioski: {len(nabor.wnioski)}")
    print(f"walidacja: {'OK' if not bledy else f'{len(bledy)} błędów, np. {bledy[0]}'}")
    print(f"oddziały wskazane jako 1. wybór: {len(pierwszy)} z {len(nabor.oddzialy)}; "
          f"najczęstszy: {pierwszy.most_common(1)[0]}")
    if a.wyjscie:
        zapisz(nabor, a.wyjscie, meta={"generator": WERSJA_GENERATORA, "scenariusz": p.jako_slownik()})
        print(f"zapisano: {a.wyjscie}")


if __name__ == "__main__":
    main()
