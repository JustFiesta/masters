"""Zapis i odczyt naboru w formacie JSON — format niezależny od języka (E1-D23).

Tymczasowy format wymiany generator → silniki ("nabor/v0"); docelowy kontrakt (JSON z
wersjonowanym schematem albo protobuf) ustalamy przy architekturze. Enumy zapisujemy jako
ich wartości tekstowe, daty w ISO 8601. Opis: docs/etap-1/generator.md.
"""

import json
from datetime import datetime
from pathlib import Path

from nabor.model.kandydat import Kandydat, Osiagniecie, Zwolnienie
from nabor.model.katalogi import (
    Adnotacja,
    KryteriumRemisowe,
    Ocena,
    PodstawaZwolnienia,
    Przedmiot,
    PrzedmiotE8,
    RodzajKryteriumExAequo,
    RodzajZawodow,
    Runda,
    Szczebel,
    Tytul,
    TypSzkoly,
    Zachowanie,
    Zakres,
)
from nabor.model.nabor import Nabor, ParametryNaboru
from nabor.model.szkola import KryteriumExAequo, Oddzial, Szkola
from nabor.model.wniosek import Wniosek

FORMAT = "nabor/v1"
FORMATY_ODCZYTU = ("nabor/v0", FORMAT)  # v1: pozycje punktowane jako listy przedmiotów (E1-D38)


def _wpis(w) -> int | str:
    return w.value if isinstance(w, Adnotacja) else int(w)


def nabor_do_slownika(nabor: Nabor, meta: dict | None = None) -> dict:
    return {
        "format": FORMAT,
        "meta": meta or {},
        "parametry": {
            "max_szkol": nabor.parametry.max_szkol,
            "max_oddzialow_w_szkole": nabor.parametry.max_oddzialow_w_szkole,
            "seed_losowania": nabor.parametry.seed_losowania,
        },
        "szkoly": [{"id": s.id, "nazwa": s.nazwa, "typ": s.typ.value} for s in nabor.szkoly],
        "oddzialy": [
            {
                "id": o.id,
                "szkola_id": o.szkola_id,
                "profil": o.profil,
                "pojemnosc": o.pojemnosc,
                "przedmioty_punktowane": [[p.value for p in pozycja] for pozycja in o.przedmioty_punktowane],
                "kryteria_ex_aequo": [
                    {"rodzaj": k.rodzaj.value, "przedmiot": k.przedmiot.value if k.przedmiot else None}
                    for k in o.kryteria_ex_aequo
                ],
            }
            for o in nabor.oddzialy
        ],
        "kandydaci": [
            {
                "id": k.id,
                "imie": k.imie,
                "nazwisko": k.nazwisko,
                "wyniki_e8": {p.value: v for p, v in k.wyniki_e8.items()},
                "oceny": {p.value: _wpis(w) for p, w in k.oceny.items()},
                "zachowanie": int(k.zachowanie),
                "zwolnienia": [
                    {"podstawa": z.podstawa.value, "przedmiot": z.przedmiot.value if z.przedmiot else None}
                    for z in k.zwolnienia
                ],
                "osiagniecia": [
                    {
                        "zawody_id": o.zawody_id,
                        "rodzaj": o.rodzaj.value,
                        "zakres": o.zakres.value,
                        "szczebel": o.szczebel.value,
                        "tytul": o.tytul.value,
                        "dziedzina": o.dziedzina.value if o.dziedzina else None,
                    }
                    for o in k.osiagniecia
                ],
                "wolontariat": k.wolontariat,
                "kryteria_remisowe": sorted(kr.value for kr in k.kryteria_remisowe),
            }
            for k in nabor.kandydaci
        ],
        "wnioski": [
            {
                "kandydat_id": w.kandydat_id,
                "oddzialy": list(w.oddzialy),
                "zlozono": w.zlozono.isoformat(),
                "runda": w.runda.value,
                "wersja": w.wersja,
            }
            for w in nabor.wnioski
        ],
    }


def _opcj(enum, wartosc):
    return enum(wartosc) if wartosc is not None else None


def nabor_ze_slownika(d: dict) -> Nabor:
    if d.get("format") not in FORMATY_ODCZYTU:
        raise ValueError(f"nieobsługiwany format: {d.get('format')!r} (obsługiwane: {', '.join(FORMATY_ODCZYTU)})")
    return Nabor(
        szkoly=tuple(Szkola(s["id"], s["nazwa"], TypSzkoly(s["typ"])) for s in d["szkoly"]),
        oddzialy=tuple(
            Oddzial(
                id=o["id"],
                szkola_id=o["szkola_id"],
                profil=o["profil"],
                pojemnosc=o["pojemnosc"],
                przedmioty_punktowane=tuple(
                    (Przedmiot(p),) if isinstance(p, str) else tuple(Przedmiot(x) for x in p)
                    for p in o["przedmioty_punktowane"]
                ),
                kryteria_ex_aequo=tuple(
                    KryteriumExAequo(RodzajKryteriumExAequo(k["rodzaj"]), _opcj(Przedmiot, k["przedmiot"]))
                    for k in o["kryteria_ex_aequo"]
                ),
            )
            for o in d["oddzialy"]
        ),
        kandydaci=tuple(
            Kandydat(
                id=k["id"],
                imie=k["imie"],
                nazwisko=k["nazwisko"],
                wyniki_e8={PrzedmiotE8(p): v for p, v in k["wyniki_e8"].items()},
                oceny={
                    Przedmiot(p): Adnotacja(w) if isinstance(w, str) else Ocena(w) for p, w in k["oceny"].items()
                },
                zachowanie=Zachowanie(k["zachowanie"]),
                zwolnienia=tuple(
                    Zwolnienie(PodstawaZwolnienia(z["podstawa"]), _opcj(PrzedmiotE8, z["przedmiot"]))
                    for z in k["zwolnienia"]
                ),
                osiagniecia=tuple(
                    Osiagniecie(
                        o["zawody_id"], RodzajZawodow(o["rodzaj"]), Zakres(o["zakres"]),
                        Szczebel(o["szczebel"]), Tytul(o["tytul"]), _opcj(Przedmiot, o["dziedzina"]),
                    )
                    for o in k["osiagniecia"]
                ),
                wolontariat=k["wolontariat"],
                kryteria_remisowe=frozenset(KryteriumRemisowe(kr) for kr in k["kryteria_remisowe"]),
            )
            for k in d["kandydaci"]
        ),
        wnioski=tuple(
            Wniosek(
                kandydat_id=w["kandydat_id"],
                oddzialy=tuple(w["oddzialy"]),
                zlozono=datetime.fromisoformat(w["zlozono"]),
                runda=Runda(w["runda"]),
                wersja=w["wersja"],
            )
            for w in d["wnioski"]
        ),
        parametry=ParametryNaboru(**d["parametry"]),
    )


def zapisz(nabor: Nabor, sciezka: str | Path, meta: dict | None = None) -> None:
    Path(sciezka).parent.mkdir(parents=True, exist_ok=True)
    with open(sciezka, "w", encoding="utf-8") as f:
        json.dump(nabor_do_slownika(nabor, meta), f, ensure_ascii=False, indent=1)


def wczytaj(sciezka: str | Path) -> Nabor:
    with open(sciezka, encoding="utf-8") as f:
        return nabor_ze_slownika(json.load(f))
