"""Raport rozkładu ocen kandydatów (świadectwo) — do oceny realizmu generatora (E1-D43).

Uruchomienie (z katalogu repozytorium):
    uv run python -m nabor.generator.raport_ocen wyniki/nabor-seed1.json
    uv run python -m nabor.generator.raport_ocen --seed 1 --oszczednosc-szostek 0.5
    uv run python -m nabor.generator.raport_ocen wyniki/nabor-seed1.json --wyjscie wyniki/oceny.html

Wypisuje tabelę w terminalu i zapisuje stronę HTML (domyślnie obok pliku wejściowego albo w wyniki/)
z wykresami: rozkład ocen 2–6 per przedmiot, statystyki per przedmiot (średnia, mediana, odchylenie,
min, max), rozkład średniej ucznia, liczba szóstek i piątek na ucznia, typowe „profile” świadectw.
Bez zależności poza numpy; strona działa offline (dane osadzone w pliku).
"""

import sys
import argparse
import html
from collections import Counter
from pathlib import Path

import numpy as np

from nabor.model.katalogi import Ocena, Przedmiot, PrzedmiotE8

OCENY = (2, 3, 4, 5, 6)
NAZWY_OCEN = {2: "dopuszczający (2)", 3: "dostateczny (3)", 4: "dobry (4)", 5: "bardzo dobry (5)", 6: "celujący (6)"}
NAZWY_PRZEDMIOTOW = {
    "jezyk_polski": "j. polski", "jezyk_obcy": "j. obcy", "drugi_jezyk_obcy": "drugi j. obcy", "muzyka": "muzyka",
    "plastyka": "plastyka", "historia": "historia", "wos": "WOS", "przyroda": "przyroda", "geografia": "geografia",
    "biologia": "biologia", "chemia": "chemia", "fizyka": "fizyka", "matematyka": "matematyka",
    "informatyka": "informatyka", "technika": "technika", "wychowanie_fizyczne": "WF",
    "edukacja_dla_bezpieczenstwa": "EDB",
}
PROG_WYROZNIENIA = 4.75
# Egzamin ósmoklasisty: przedmiot E8 → przedmiot na świadectwie (do porównania ocena–wynik)
E8 = ((PrzedmiotE8.JEZYK_POLSKI, Przedmiot.JEZYK_POLSKI, "j. polski"),
      (PrzedmiotE8.MATEMATYKA, Przedmiot.MATEMATYKA, "matematyka"),
      (PrzedmiotE8.JEZYK_OBCY, Przedmiot.JEZYK_OBCY, "j. obcy"))
KOSZE_SREDNIEJ = (2.0, 3.0, 3.5, 4.0, 4.25, 4.5, 4.75, 5.0, 5.25, 5.5, 6.01)


def _nazwa(p: Przedmiot) -> str:
    return NAZWY_PRZEDMIOTOW.get(p.value, p.value)


def statystyki(nabor) -> dict:
    """Wszystkie liczby raportu (bez HTML) — używane też w terminalu i testach."""
    przedmioty = list(nabor.kandydaci[0].oceny)
    per_przedmiot = {}
    for p in przedmioty:
        x = np.array([int(k.oceny[p]) for k in nabor.kandydaci if isinstance(k.oceny.get(p), Ocena)])
        per_przedmiot[p] = {
            "n": len(x), "srednia": float(x.mean()), "mediana": float(np.median(x)), "odchylenie": float(x.std()),
            "min": int(x.min()), "max": int(x.max()), "udzialy": {o: float(np.mean(x == o)) for o in OCENY},
        }
    uczniowie = [[int(v) for v in k.oceny.values() if isinstance(v, Ocena)] for k in nabor.kandydaci]
    srednie = np.array([np.mean(u) for u in uczniowie])
    szostki = Counter(u.count(6) for u in uczniowie)
    piatki = Counter(u.count(5) for u in uczniowie)
    profile = Counter(
        "same " + str(u[0]) if len(set(u)) == 1 else "tylko " + " i ".join(map(str, sorted(set(u)))) if len(set(u)) == 2
        else f"od {min(u)} do {max(u)}" for u in uczniowie)
    wszystkie = np.concatenate([np.array(u) for u in uczniowie])
    zach = np.array([int(k.zachowanie) for k in nabor.kandydaci])
    return {
        **_statystyki_e8(nabor, srednie),
        "n": len(uczniowie), "przedmioty": przedmioty, "liczba_przedmiotow": len(przedmioty), "per_przedmiot": per_przedmiot,
        "ogolem": {o: float(np.mean(wszystkie == o)) for o in OCENY},
        "srednie": srednie, "szostki": szostki, "piatki": piatki, "profile": profile,
        "z_szostka": float(np.mean([6 in u for u in uczniowie])),
        "same_piatki": float(np.mean([set(u) == {5} for u in uczniowie])),
        "wyroznienia": float(np.mean((srednie >= PROG_WYROZNIENIA - 1e-9) & (zach >= 5))),
        "srednia_srednich": float(srednie.mean()), "mediana_srednich": float(np.median(srednie)),
        "min_srednia": float(srednie.min()), "max_srednia": float(srednie.max()),
    }


def _wzorcowe_e8() -> dict:
    """CKE 2026 (kraj: średnia, mediana, odchylenie) i średnie Rzeszowa (OKE) — dane odniesienia."""
    import json

    from nabor.generator import kalibracja as K

    cke = json.loads(K.ZRODLO_CENTYLI_E8.read_text(encoding="utf-8"))["parametry"]
    return {pe: {"kraj": cke[K.KLUCZ_CENTYLI_E8[pe.value]], "rzeszow_srednia": K.E8_SREDNIA_DOCELOWA[pe.value]}
            for pe, _, _ in E8}


def _korelacja(a, b) -> float:
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 else float("nan")


def _statystyki_e8(nabor, srednie: np.ndarray) -> dict:
    """Wyniki E8 (%) a oceny: statystyki per przedmiot vs CKE, średni wynik E8 wg średniej ocen ucznia
    i wg oceny z tego samego przedmiotu, korelacje. Zwolnieni z danego przedmiotu E8 są pomijani."""
    kand = nabor.kandydaci
    wzor = _wzorcowe_e8()
    e8, wg_sredniej, wg_oceny, kor = {}, {}, {}, {}
    kosz = np.digitize(srednie, KOSZE_SREDNIEJ[1:-1])
    for pe, pocena, nazwa in E8:
        maska = np.array([pe in k.wyniki_e8 for k in kand])
        wyn = np.array([k.wyniki_e8[pe] for k in kand if pe in k.wyniki_e8], dtype=float)
        e8[pe] = {"nazwa": nazwa, "n": len(wyn), "srednia": float(wyn.mean()), "mediana": float(np.median(wyn)),
                  "q1": float(np.quantile(wyn, 0.25)), "q3": float(np.quantile(wyn, 0.75)),
                  "min": float(wyn.min()), "max": float(wyn.max()), "odchylenie": float(wyn.std()), **wzor[pe]}
        wg_sredniej[pe] = [(float(wyn[kosz[maska] == b].mean()) if np.any(kosz[maska] == b) else None,
                            int(np.sum(kosz[maska] == b))) for b in range(len(KOSZE_SREDNIEJ) - 1)]
        oc = np.array([int(k.oceny[pocena]) if isinstance(k.oceny.get(pocena), Ocena) else 0 for k in kand])[maska]
        wg_oceny[pe] = {o: (float(wyn[oc == o].mean()), float(np.median(wyn[oc == o])), int(np.sum(oc == o)))
                        for o in OCENY if np.any(oc == o)}
        kor[pe] = {"srednia_ocen": _korelacja(srednie[maska], wyn), "ocena_z_przedmiotu": _korelacja(oc[oc > 0], wyn[oc > 0])}
    pelni = [k for k in kand if all(pe in k.wyniki_e8 for pe, _, _ in E8)]
    pkt = np.array([0.35 * k.wyniki_e8[E8[0][0]] + 0.35 * k.wyniki_e8[E8[1][0]] + 0.3 * k.wyniki_e8[E8[2][0]] for k in pelni])
    sr_p = np.array([np.mean([int(v) for v in k.oceny.values() if isinstance(v, Ocena)]) for k in pelni])
    return {"e8": e8, "e8_wg_sredniej": wg_sredniej, "e8_wg_oceny": wg_oceny, "e8_korelacje": kor,
            "korelacja_srednia_punkty_e8": _korelacja(sr_p, pkt)}


def _pct(x: float, miejsca: int = 1) -> str:
    return f"{100 * x:.{miejsca}f}%".replace(".", ",")


def _l(x: float, miejsca: int = 2) -> str:
    return f"{x:.{miejsca}f}".replace(".", ",")


def tekst(s: dict) -> str:
    w = [f"Kandydaci: {s['n']}, przedmiotów na świadectwie: {s['liczba_przedmiotow']}",
         "Ogółem 2/3/4/5/6: " + " / ".join(_pct(s["ogolem"][o]) for o in OCENY),
         f"Średnia ucznia: średnio {_l(s['srednia_srednich'])}, mediana {_l(s['mediana_srednich'])}, "
         f"min {_l(s['min_srednia'])}, max {_l(s['max_srednia'])}",
         f"Z ≥ 1 szóstką: {_pct(s['z_szostka'])}; same piątki: {_pct(s['same_piatki'])}; wyróżnienie: {_pct(s['wyroznienia'])}",
         "",
         f"{'przedmiot':<14}{'średnia':>8}{'mediana':>8}{'odch.':>7}{'min':>5}{'max':>5}   " + "".join(f"{o:>7}" for o in OCENY)]
    for p in s["przedmioty"]:
        d = s["per_przedmiot"][p]
        w.append(f"{_nazwa(p):<14}{_l(d['srednia']):>8}{_l(d['mediana'], 1):>8}{_l(d['odchylenie']):>7}{d['min']:>5}{d['max']:>5}   "
                 + "".join(f"{_pct(d['udzialy'][o]):>7}" for o in OCENY))
    w += ["", "Egzamin ósmoklasisty (%) — generator vs CKE 2026 (kraj) / Rzeszów (OKE, średnia):",
          f"{'przedmiot':<12}{'średnia':>9}{'mediana':>9}{'Q1':>6}{'Q3':>6}{'odch.':>7}   kraj śr/med/odch   Rzeszów śr"]
    for pe, d in s["e8"].items():
        k = d["kraj"]
        w.append(f"{d['nazwa']:<12}{_l(d['srednia'], 1):>9}{_l(d['mediana'], 1):>9}{d['q1']:>6.0f}{d['q3']:>6.0f}"
                 f"{_l(d['odchylenie'], 1):>7}   {k['srednia']:>4}/{k['mediana']}/{k['odchylenie']:<9}{_l(d['rzeszow_srednia'], 1):>8}")
    w += ["", "Średni wynik E8 (%) wg średniej ocen ucznia:",
          f"{'średnia ocen':<14}{'n':>6}" + "".join(f"{d['nazwa']:>12}" for d in s["e8"].values())]
    for b in range(len(KOSZE_SREDNIEJ) - 1):
        n = next(iter(s["e8_wg_sredniej"].values()))[b][1]
        w.append(f"{_przedzial(b):<14}{n:>6}" + "".join(
            f"{(_l(v[b][0], 1) if v[b][0] is not None else '—'):>12}" for v in s["e8_wg_sredniej"].values()))
    w += ["", "Korelacja (Pearson): wynik E8 z oceną z tego przedmiotu / ze średnią ocen:"]
    for pe, k in s["e8_korelacje"].items():
        w.append(f"  {s['e8'][pe]['nazwa']:<12}{_l(k['ocena_z_przedmiotu'])} / {_l(k['srednia_ocen'])}")
    w.append(f"  punkty za E8 (0,35/0,35/0,3) ze średnią ocen: {_l(s['korelacja_srednia_punkty_e8'])}")
    return "\n".join(w)


def _przedzial(b: int) -> str:
    a, z = KOSZE_SREDNIEJ[b], KOSZE_SREDNIEJ[b + 1]
    return f"{_l(a)}–{_l(min(z, 6.0))}" if z < 6 else f"{_l(a)}–6,00"


# --- HTML -------------------------------------------------------------------------------------------

_CSS = """
.viz-root { color-scheme: light;
  --surface-1:#ffffff; --surface-2:#f6f6f6; --text-primary:#191919; --text-secondary:#666666; --grid:#e4e4e4; --rule:#c8c8c8;
  --s1:#257de0; --s2:#f47230; --s3:#00b894;
  --series-1:#257de0; --g2:#84b9f3; --g3:#519ced; --g4:#257de0; --g5:#1b64be; --g6:#0f4a96; }
@media (prefers-color-scheme: dark) { :root:where(:not([data-theme="light"])) .viz-root { color-scheme: dark;
  --surface-1:#191919; --surface-2:#222222; --text-primary:#efefef; --text-secondary:#9c9c9c; --grid:#333333; --rule:#4a4a4a;
  --s1:#338ced; --s2:#e76624; --s3:#00a888;
  --series-1:#338ced; --g2:#1757ac; --g3:#2370cd; --g4:#338ced; --g5:#6aabf1; --g6:#9dc8f7; } }
:root[data-theme="dark"] .viz-root { color-scheme: dark;
  --surface-1:#191919; --surface-2:#222222; --text-primary:#efefef; --text-secondary:#9c9c9c; --grid:#333333; --rule:#4a4a4a;
  --s1:#338ced; --s2:#e76624; --s3:#00a888;
  --series-1:#338ced; --g2:#1757ac; --g3:#2370cd; --g4:#338ced; --g5:#6aabf1; --g6:#9dc8f7; }
body { margin:0; background:var(--surface-1); }
.viz-root { background:var(--surface-1); color:var(--text-primary); font:14px/1.45 system-ui, sans-serif; max-width:1080px; margin:0 auto; padding:24px; }
h1 { font-size:22px; margin:0 0 4px; } h2 { font-size:17px; margin:32px 0 4px; }
.sub { color:var(--text-secondary); margin:0 0 12px; }
.tiles { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:16px 0; }
.tile { background:var(--surface-2); border-radius:8px; padding:12px 14px; }
.tile .v { font-size:26px; font-weight:600; } .tile .l { color:var(--text-secondary); font-size:13px; }
svg { width:100%; height:auto; display:block; overflow:visible; }
svg text { fill:var(--text-secondary); font-size:12px; } svg .lab { fill:var(--text-primary); }
.legend { display:flex; gap:16px; flex-wrap:wrap; color:var(--text-secondary); font-size:13px; margin:6px 0; }
.legend i { display:inline-block; width:12px; height:12px; border-radius:3px; margin-right:6px; vertical-align:-1px; }
table { border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums; font-size:13px; }
th, td { padding:5px 8px; text-align:right; border-bottom:1px solid var(--grid); } th:first-child, td:first-child { text-align:left; }
th { color:var(--text-secondary); font-weight:500; }
.hit { fill:transparent; } .hit:hover + .mark, .mark:hover { opacity:.8; }
#tip { position:fixed; pointer-events:none; background:var(--surface-1); color:var(--text-primary); border:1px solid var(--rule);
  border-radius:6px; padding:6px 9px; font-size:12px; box-shadow:0 2px 8px rgba(0,0,0,.15); display:none; white-space:pre; z-index:9; }
details { margin-top:8px; } summary { cursor:pointer; color:var(--text-secondary); }
"""

_JS = """
const tip=document.getElementById('tip');
document.querySelectorAll('[data-tip]').forEach(el=>{
  el.addEventListener('mousemove',e=>{tip.textContent=el.dataset.tip;tip.style.display='block';
    const x=Math.min(e.clientX+14, innerWidth-tip.offsetWidth-8); tip.style.left=x+'px'; tip.style.top=(e.clientY+14)+'px';});
  el.addEventListener('mouseleave',()=>tip.style.display='none');});
"""


def _e(x) -> str:
    return html.escape(str(x), quote=True)


def _slupek(x: float, y: float, w: float, h: float, r: float = 4) -> str:
    """Ścieżka słupka zaokrąglonego tylko od strony wartości (góra), zakotwiczonego w osi."""
    if h <= 0:
        return ""
    r = min(r, w / 2, h)
    return (f"M{x:.1f},{y + h:.1f}V{y + r:.1f}Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}H{x + w - r:.1f}"
            f"Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f}V{y + h:.1f}Z")


def _rozklad_przedmiotow_svg(s: dict) -> str:
    """Poziome słupki 100% (skumulowane) — rozkład ocen 2–6 w każdym przedmiocie."""
    lewy, szer, wys, odstep = 120, 900, 20, 8
    wiersze = [("ogółem", s["ogolem"], s["n"] * s["liczba_przedmiotow"])] + [
        (_nazwa(p), s["per_przedmiot"][p]["udzialy"], s["per_przedmiot"][p]["n"]) for p in s["przedmioty"]]
    h = 24 + len(wiersze) * (wys + odstep)
    out = [f'<svg viewBox="0 0 {lewy + szer + 10} {h}" role="img" aria-label="Rozkład ocen w przedmiotach">']
    for t in (0, 0.25, 0.5, 0.75, 1):
        x = lewy + t * szer
        out.append(f'<line x1="{x}" x2="{x}" y1="16" y2="{h - 4}" stroke="var(--grid)"/>'
                   f'<text x="{x}" y="11" text-anchor="middle">{int(t * 100)}%</text>')
    for i, (nazwa, udz, n) in enumerate(wiersze):
        y = 22 + i * (wys + odstep) + (6 if i else 0)
        if i == 1:
            out.append(f'<line x1="0" x2="{lewy + szer}" y1="{y - 7}" y2="{y - 7}" stroke="var(--rule)"/>')
        out.append(f'<text class="lab" x="{lewy - 10}" y="{y + wys / 2 + 4}" text-anchor="end"'
                   f'{" font-weight=&quot;600&quot;" if i == 0 else ""}>{_e(nazwa)}</text>')
        x = lewy
        for o in OCENY:
            w = udz[o] * szer
            if w <= 0:
                continue
            opis = f"{nazwa}: {NAZWY_OCEN[o]}\n{_pct(udz[o])} ({round(udz[o] * n)} z {n})"
            # 2 px przerwy między segmentami; zaokrąglone tylko skrajne końce
            out.append(f'<rect x="{x + 1:.1f}" y="{y}" width="{max(w - 2, 0.5):.1f}" height="{wys}" rx="2" '
                       f'fill="var(--g{o})" data-tip="{_e(opis)}"/>')
            x += w
    out.append("</svg>")
    return "".join(out)


def _histogram_svg(etykiety: list[str], wartosci: list[float], n: int, tytul: str, opis_jedn: str,
                   linia: tuple[float, str] | None = None, co_ile_etykieta: int = 1) -> str:
    """Pionowe słupki jednej serii (udział kandydatów)."""
    lewy, szer, wys, dol = 44, 950, 220, 34
    k = len(wartosci)
    krok = szer / k
    ymax = max(wartosci) * 1.1 or 1
    skala = 10 ** np.floor(np.log10(ymax * 100)) / 100
    podz = [t for t in np.arange(0, ymax, skala * (2 if ymax / skala > 6 else 1))]
    out = [f'<svg viewBox="0 0 {lewy + szer + 10} {wys + dol + 8}" role="img" aria-label="{_e(tytul)}">']
    for t in podz:
        y = 8 + wys - t / ymax * wys
        out.append(f'<line x1="{lewy}" x2="{lewy + szer}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--grid)"/>'
                   f'<text x="{lewy - 6}" y="{y + 4:.1f}" text-anchor="end">{_pct(t, 0)}</text>')
    for i, (et, v) in enumerate(zip(etykiety, wartosci)):
        x = lewy + i * krok
        hgt = v / ymax * wys
        opis = f"{opis_jedn} {et}\n{_pct(v)} kandydatów ({round(v * n)})"
        out.append(f'<rect class="hit" x="{x:.1f}" y="8" width="{krok:.1f}" height="{wys}" data-tip="{_e(opis)}"/>')
        out.append(f'<path class="mark" d="{_slupek(x + 1, 8 + wys - hgt, krok - 2, hgt)}" fill="var(--series-1)" data-tip="{_e(opis)}"/>')
        if i % co_ile_etykieta == 0:
            out.append(f'<text x="{x + krok / 2:.1f}" y="{wys + 24}" text-anchor="middle">{_e(et)}</text>')
    out.append(f'<line x1="{lewy}" x2="{lewy + szer}" y1="{8 + wys}" y2="{8 + wys}" stroke="var(--rule)"/>')
    if linia:
        x = lewy + linia[0] * szer
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="2" y2="{8 + wys}" stroke="var(--text-secondary)" stroke-dasharray="4 3"/>'
                   f'<text class="lab" x="{x + 6:.1f}" y="14">{_e(linia[1])}</text>')
    out.append("</svg>")
    return "".join(out)


def _e8_linie_svg(s: dict) -> str:
    """Średni wynik E8 (%) w koszykach średniej ocen ucznia — 3 serie (przedmioty), wspólna oś 0–100%."""
    lewy, szer, wys, dol, prawy = 44, 840, 240, 36, 120
    k = len(KOSZE_SREDNIEJ) - 1
    krok = szer / k
    y = lambda v: 8 + wys - v / 100 * wys
    out = [f'<svg viewBox="0 0 {lewy + szer + prawy} {wys + dol + 8}" role="img" aria-label="Wynik E8 wg średniej ocen">']
    for t in (0, 25, 50, 75, 100):
        out.append(f'<line x1="{lewy}" x2="{lewy + szer}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="var(--grid)"/>'
                   f'<text x="{lewy - 6}" y="{y(t) + 4:.1f}" text-anchor="end">{t}%</text>')
    for b in range(k):
        out.append(f'<text x="{lewy + (b + 0.5) * krok:.1f}" y="{wys + 26}" text-anchor="middle">{_e(_przedzial(b))}</text>')
    koniec = []
    for i, (pe, ser) in enumerate(s["e8_wg_sredniej"].items(), start=1):
        nazwa = s["e8"][pe]["nazwa"]
        pkt = [(lewy + (b + 0.5) * krok, y(v), v, n, b) for b, (v, n) in enumerate(ser) if v is not None]
        out.append(f'<polyline fill="none" stroke="var(--s{i})" stroke-width="2" points="'
                   + " ".join(f"{x:.1f},{yy:.1f}" for x, yy, *_ in pkt) + '"/>')
        for x, yy, v, n, b in pkt:
            opis = f"{nazwa}, średnia ocen {_przedzial(b)}\nśredni wynik E8 {_l(v, 1)}% (n = {n})"
            out.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="4" fill="var(--s{i})" stroke="var(--surface-1)" stroke-width="2"/>'
                       f'<circle class="hit" cx="{x:.1f}" cy="{yy:.1f}" r="11" data-tip="{_e(opis)}"/>')
        koniec.append((pkt[-1][1], pkt[-1][0], nazwa))
    # etykiety na końcu linii — rozsunięte w pionie (min. 14 px), żeby się nie nakładały
    koniec.sort()
    for j in range(1, len(koniec)):
        if koniec[j][0] - koniec[j - 1][0] < 14:
            koniec[j] = (koniec[j - 1][0] + 14, *koniec[j][1:])
    for yy, x, nazwa in koniec:
        out.append(f'<text class="lab" x="{x + 10:.1f}" y="{yy + 4:.1f}">{_e(nazwa)}</text>')
    out.append(f'<line x1="{lewy}" x2="{lewy + szer}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="var(--rule)"/></svg>')
    return "".join(out)


def _sekcja_e8(s: dict) -> str:
    wiersze = "".join(
        f"<tr><td>{_e(d['nazwa'])}</td><td>{_l(d['srednia'], 1)}</td><td>{_l(d['mediana'], 1)}</td><td>{d['q1']:.0f}–{d['q3']:.0f}</td>"
        f"<td>{_l(d['odchylenie'], 1)}</td><td>{d['kraj']['srednia']}</td><td>{d['kraj']['mediana']}</td><td>{d['kraj']['odchylenie']}</td>"
        f"<td>{_l(d['rzeszow_srednia'], 1)}</td></tr>" for d in s["e8"].values())
    legenda = "".join(f'<span><i style="background:var(--s{i})"></i>{_e(d["nazwa"])}</span>' for i, d in enumerate(s["e8"].values(), 1))
    wg_oceny = "".join(
        f"<tr><td>{_e(s['e8'][pe]['nazwa'])}</td>" + "".join(
            f"<td>{_l(t[o][0], 1)} <span style='color:var(--text-secondary)'>({t[o][2]})</span></td>" if o in t else "<td>—</td>"
            for o in OCENY) + "</tr>" for pe, t in s["e8_wg_oceny"].items())
    kor = "".join(f"<tr><td>{_e(s['e8'][pe]['nazwa'])}</td><td>{_l(k['ocena_z_przedmiotu'])}</td><td>{_l(k['srednia_ocen'])}</td></tr>"
                  for pe, k in s["e8_korelacje"].items())
    dane = "".join(f"<tr><td>{_e(_przedzial(b))}</td><td>{next(iter(s['e8_wg_sredniej'].values()))[b][1]}</td>" + "".join(
        f"<td>{_l(v[b][0], 1) if v[b][0] is not None else '—'}</td>" for v in s["e8_wg_sredniej"].values()) + "</tr>"
        for b in range(len(KOSZE_SREDNIEJ) - 1))
    return f"""
<h2>Egzamin ósmoklasisty a oceny</h2>
<p class="sub">Wyniki E8 w procentach; zwolnieni z danego przedmiotu pominięci. Odniesienie: CKE 2026 (kraj) i średnie Rzeszowa (OKE) —
generator kalibruje średnie do Rzeszowa, kształt rozkładu do krajowych centyli.</p>
<table><thead><tr><th>przedmiot</th><th>średnia</th><th>mediana</th><th>Q1–Q3</th><th>odch.</th>
<th>kraj: średnia</th><th>kraj: mediana</th><th>kraj: odch.</th><th>Rzeszów: średnia</th></tr></thead><tbody>{wiersze}</tbody></table>

<h2>Średni wynik egzaminu wg średniej ocen ucznia</h2>
<div class="legend">{legenda}</div>
{_e8_linie_svg(s)}
<details><summary>Dane wykresu (tabela)</summary><table><thead><tr><th>średnia ocen</th><th>uczniów</th>
{"".join(f"<th>{_e(d['nazwa'])}</th>" for d in s["e8"].values())}</tr></thead><tbody>{dane}</tbody></table></details>

<h2>Średni wynik egzaminu wg oceny z tego przedmiotu</h2>
<p class="sub">Np. uczniowie z oceną 4 z matematyki — średni wynik E8 z matematyki (w nawiasie liczba uczniów).</p>
<table><thead><tr><th>przedmiot</th>{"".join(f"<th>ocena {o}</th>" for o in OCENY)}</tr></thead><tbody>{wg_oceny}</tbody></table>

<h2>Korelacje ocen z egzaminem</h2>
<p class="sub">Współczynnik Pearsona (1 = pełna zgodność). Punkty za E8 (0,35/0,35/0,3) ze średnią ocen: {_l(s['korelacja_srednia_punkty_e8'])}.</p>
<table><thead><tr><th>przedmiot E8</th><th>z oceną z tego przedmiotu</th><th>ze średnią ocen</th></tr></thead><tbody>{kor}</tbody></table>
"""


def strona(s: dict, tytul: str, opis: str) -> str:
    n, m = s["n"], s["liczba_przedmiotow"]
    kafle = [(_pct(s["z_szostka"]), "ma co najmniej jedną szóstkę"), (_pct(s["same_piatki"]), "ma same piątki"),
             (_pct(s["ogolem"][6]), "wszystkich ocen to szóstki"), (_pct(s["wyroznienia"]), "ma świadectwo z wyróżnieniem"),
             (_l(s["mediana_srednich"]), f"mediana średniej ucznia (min {_l(s['min_srednia'])}, max {_l(s['max_srednia'])})")]
    legenda = "".join(f'<span><i style="background:var(--g{o})"></i>{_e(NAZWY_OCEN[o])}</span>' for o in OCENY)

    # histogram średniej ucznia: koszyki 0,1 od 2,0 do 6,0
    kosz = np.arange(2.0, 6.0001, 0.1)
    ile = np.histogram(np.clip(s["srednie"], 2, 5.9999), bins=kosz)[0] / n
    et_sr = [_l(a, 1) for a in kosz[:-1]]
    hist_sr = _histogram_svg(et_sr, list(ile), n, "Rozkład średniej ocen ucznia", "średnia od",
                             linia=((PROG_WYROZNIENIA - 2) / 4, "próg wyróżnienia 4,75"), co_ile_etykieta=5)
    hist_6 = _histogram_svg([str(i) for i in range(m + 1)], [s["szostki"][i] / n for i in range(m + 1)], n,
                            "Liczba szóstek na świadectwie", "szóstek:")
    hist_5 = _histogram_svg([str(i) for i in range(m + 1)], [s["piatki"][i] / n for i in range(m + 1)], n,
                            "Liczba piątek na świadectwie", "piątek:")

    wiersze = []
    for p in s["przedmioty"]:
        d = s["per_przedmiot"][p]
        wiersze.append(f"<tr><td>{_e(_nazwa(p))}</td><td>{_l(d['srednia'])}</td><td>{_l(d['mediana'], 1)}</td>"
                       f"<td>{_l(d['odchylenie'])}</td><td>{d['min']}</td><td>{d['max']}</td>"
                       + "".join(f"<td>{_pct(d['udzialy'][o])}</td>" for o in OCENY) + "</tr>")
    wiersze.append(f"<tr><td><b>ogółem</b></td><td colspan=5></td>" + "".join(f"<td><b>{_pct(s['ogolem'][o])}</b></td>" for o in OCENY) + "</tr>")
    profile = "".join(f"<tr><td>{_e(k)}</td><td>{_pct(v / n)}</td><td>{v}</td></tr>" for k, v in s["profile"].most_common(12))

    return f"""<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(tytul)}</title><style>{_CSS}</style></head>
<body><div class="viz-root">
<h1>{_e(tytul)}</h1><p class="sub">{_e(opis)} · {n} kandydatów · {m} przedmiotów na świadectwie (bez wpisów „zwolniony”)</p>
<div class="tiles">{"".join(f'<div class="tile"><div class="v">{v}</div><div class="l">{_e(l)}</div></div>' for v, l in kafle)}</div>

<h2>Rozkład ocen w przedmiotach</h2>
<p class="sub">Udział ocen 2–6 wśród kandydatów; najedź na segment, żeby zobaczyć liczby.</p>
<div class="legend">{legenda}</div>
{_rozklad_przedmiotow_svg(s)}

<h2>Statystyki per przedmiot</h2>
<table><thead><tr><th>przedmiot</th><th>średnia</th><th>mediana</th><th>odch. std</th><th>min</th><th>max</th>
{"".join(f"<th>{o}</th>" for o in OCENY)}</tr></thead><tbody>{"".join(wiersze)}</tbody></table>

<h2>Średnia ocen ucznia</h2>
<p class="sub">Średnia ze wszystkich ocen na świadectwie; koszyki co 0,1. Wyróżnienie wymaga też zachowania co najmniej bardzo dobrego.</p>
{hist_sr}

<h2>Ile szóstek ma uczeń</h2>
{hist_6}

<h2>Ile piątek ma uczeń</h2>
{hist_5}

{_sekcja_e8(s)}

<h2>Profile świadectw</h2>
<p class="sub">Jakie oceny występują na świadectwie (12 najczęstszych układów).</p>
<table><thead><tr><th>układ ocen</th><th>udział</th><th>kandydatów</th></tr></thead><tbody>{profile}</tbody></table>

<details><summary>Dane histogramów (tabela)</summary>
<table><thead><tr><th>liczba</th><th>szóstek: udział</th><th>piątek: udział</th></tr></thead><tbody>
{"".join(f"<tr><td>{i}</td><td>{_pct(s['szostki'][i] / n)}</td><td>{_pct(s['piatki'][i] / n)}</td></tr>" for i in range(m + 1))}
</tbody></table></details>
</div><div id="tip"></div><script>{_JS}</script></body></html>"""


def main() -> None:
    from nabor.generator.generuj import ParametryScenariusza, generuj
    from nabor.io_json import wczytaj

    parser = argparse.ArgumentParser(description="Raport rozkładu ocen kandydatów (HTML + tabela w terminalu).")
    parser.add_argument("plik", nargs="?", help="plik naboru JSON (bez niego: generuj z --seed)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--oszczednosc-szostek", type=float, default=None)
    parser.add_argument("--waga-zdolnosci-w-ocenach", type=float, default=None)
    parser.add_argument("--zgodnosc-ocen-z-e8", type=float, default=None)
    parser.add_argument("--wyjscie", default=None, help="ścieżka HTML (domyślnie obok pliku lub wyniki/oceny-seedN.html)")
    a = parser.parse_args()

    if a.plik:
        nabor, opis = wczytaj(a.plik), f"plik {a.plik}"
        wyjscie = Path(a.wyjscie or Path(a.plik).with_name(Path(a.plik).stem + "-oceny.html"))
    else:
        pola = {"seed": a.seed}
        if a.oszczednosc_szostek is not None:
            pola["oszczednosc_szostek"] = a.oszczednosc_szostek
        if a.zgodnosc_ocen_z_e8 is not None:
            pola["zgodnosc_ocen_z_e8"] = a.zgodnosc_ocen_z_e8
        if a.waga_zdolnosci_w_ocenach is not None:
            pola["waga_zdolnosci_w_ocenach"] = a.waga_zdolnosci_w_ocenach
        p = ParametryScenariusza(**pola)
        nabor = generuj(p)
        opis = f"seed {p.seed}, oszczednosc_szostek {p.oszczednosc_szostek}, waga_zdolnosci_w_ocenach {p.waga_zdolnosci_w_ocenach}, zgodnosc_ocen_z_e8 {p.zgodnosc_ocen_z_e8}"
        wyjscie = Path(a.wyjscie or f"wyniki/oceny-seed{a.seed}.html")
    s = statystyki(nabor)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # konsola Windows (cp1250) nie zna „≥”
    print(tekst(s))
    wyjscie.parent.mkdir(parents=True, exist_ok=True)
    wyjscie.write_text(strona(s, "Rozkład ocen kandydatów", opis), encoding="utf-8")
    print(f"\nzapisano: {wyjscie}")


if __name__ == "__main__":
    main()
