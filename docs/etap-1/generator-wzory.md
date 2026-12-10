# Generator — wzory i parametry (technikalia liczenia danych)

Żywy dokument: **aktualizować przy każdej zmianie wzoru, stałej lub parametru generatora** (E1-D53). Opisuje, *jak* generator liczy każdą wartość i *którym pokrętłem* można ją zmienić. Historia zmian, uzasadnienia i porównania z VULCAN są w [`generator.md`](generator.md) i [`porownania-historia.md`](porownania-historia.md), decyzje w [`../DECYZJE.md`](../DECYZJE.md).

**Stan: generator v0.9, 2026-12-10 (E1-D52).** Kod: `src/nabor/generator/generuj.py` (wzory), `src/nabor/generator/kalibracja.py` (stałe), `src/nabor/generator/vulcan.py` (dane szkół), `src/nabor/generator/kalibruj_popularnosc.py` (premie α). Liczby „seed 1” policzono na parametrach domyślnych.

TL;DR: każdy kandydat ma ukrytą **zdolność z** i **orientację o** (ścisła / przyrodnicza / humanistyczna). Z nich, z dodatkiem losowego szumu, powstają ukryte „cechy” o rozkładzie normalnym. Cechy zamienia się na widoczne dane: wyniki E8 przez skalę centylową CKE, oceny i zachowanie przez progi. Przesunięcia δ dobiera się automatycznie, tak żeby średnie E8 zgadzały się z Rzeszowem, a udział wyróżnień wynosił 54%. Wnioski powstają z funkcji użyteczności kandydat × oddział.

---

## 0. Słowniczek (potrzebny do wzorów)

| Pojęcie | Znaczenie | Przykład |
| --- | --- | --- |
| N(0, 1) | rozkład normalny („dzwon”) o średniej 0 i odchyleniu 1. Ok. 68% wartości leży w [−1, 1], ok. 95% w [−2, 2] | zdolność z = 1,0 → kandydat lepszy od ok. 84% innych |
| ε | świeża, niezależna liczba losowa z N(0, 1) (szum). Każde ε we wzorach losuje się osobno | — |
| Φ(x) | dystrybuanta N(0, 1): jaki odsetek populacji ma wartość ≤ x | Φ(0) = 0,5; Φ(1) ≈ 0,84; Φ(1,28) ≈ 0,90 |
| Φ⁻¹(p) | odwrotność: przy jakiej wartości odsetek osiąga p | Φ⁻¹(0,9) ≈ 1,28 |
| cecha ukryta | liczba z N(0, 1), której nikt nie widzi; widoczna wartość (ocena, wynik %) powstaje z niej przez przeliczenie | cecha 1,5 → ocena 5 |
| próg (model progowy) | granice na osi cechy między kolejnymi kategoriami: cecha < t₁ → 2, t₁ ≤ cecha < t₂ → 3 … | jak progi punktowe na oceny w sprawdzianie |
| δ (delta) | przesunięcie dodawane do cechy, by przesunąć cały rozkład w górę lub w dół bez zmiany kształtu | δ = +0,5: wszyscy „o pół odchylenia lepsi” |
| bisekcja | szukanie liczby przez wielokrotne dzielenie przedziału na pół: za mało → idź w górę, za dużo → w dół | 40–50 kroków daje dokładność ≈ 10⁻¹² |
| Poisson(λ) | losowa liczba całkowita ≥ 0 o średniej λ (liczba „zdarzeń”) | Poisson(1,3): 0 (27%), 1 (35%), 2 (23%), 3+ (14%) |
| iloczyn skalarny a·b | dla wektorów długości 1: cosinus kąta, od −1 (przeciwne) do 1 (zgodne) | orientacja ścisła · profil mat-fiz ≈ 1 |
| k̂ | wektor k znormalizowany do długości 1 | (0,6; 0; 0) → (1; 0; 0) |

---

## 1. Kolejność obliczeń

```text
ParametryScenariusza
   │  rng = generator liczb losowych numpy z ziarnem `seed`
   ▼
1. Szkoły i oddziały          (wierna kopia: bez losowania; tryb losowy: z rng)
2. Premie α oddziałów         (z pliku kalibracji; bez losowania)
3. Liczba kandydatów          n = round(kandydaci_na_miejsce × Σ pojemności)
4. Kandydaci: z, o → E8 → oceny i zachowanie → szansa osiągnięć → tytuły → zwolnienia → reszta per kandydat
5. Wnioski: użyteczność u(kandydat, oddział) → wybór szkół i oddziałów → data złożenia
   ▼
Nabor  (cechy ukryte z, o, prestiż, orientacja, α NIE trafiają do wyniku — E1-D9)
```

Wszystko losuje jeden generator `rng`, w stałej kolejności, więc ten sam `seed` i te same parametry dają identyczny nabór. Zmiana dowolnego parametru, który zmienia liczbę losowań (np. `kandydaci_na_miejsce`), zmienia też dalsze losowania. Takie dwa nabory nie są więc „tą samą populacją z jedną różnicą”.

Dwie wielkości nie zależą od `seed`: przesunięcie δ ocen (§3.4, liczone na stałej próbie) i δ E8 (§3.3, liczone na stałej siatce). Są częścią modelu, nie losowania.

---

## 2. Szkoły i oddziały

### 2.1 Tryb `rzeszow2026` (domyślny) — bez losowania

Źródło: `data/zrodla/vulcan-rzeszow-stat-2024-2026.json`, rok 2026, oddziały ogólnodostępne z miejscami > 0 → 25 szkół, 111 oddziałów, 3972 miejsca (filtr: `generator.md`, „Jak wybrano szkoły”).

| Wielkość | Wzór / źródło |
| --- | --- |
| szkoła, typ, nazwa | 1:1 z VULCAN; typ z nazwy („Liceum” / „Technikum” / „Branżowa”) |
| id oddziału | `s<nr szkoły>-<oznaczenie VULCAN>`, np. `s001-1A` |
| pojemność, profil, przedmioty punktowane | 1:1 z VULCAN; „max(a, b)” → pozycja z kilkoma przedmiotami; „język obcy – najwyższa ocena” → (język obcy, drugi język obcy) |
| kryteria ex-aequo | ustawowe + dopisane wg portalu naboru (`vulcan.kryteria_ex_aequo`, przybliżenia E1-Z11) |
| **prestiż szkoły** P_s (ukryty) | średnia `averageScore` (średni wynik punktowy przyjętych, skala 0–200) wszystkich oddziałów szkoły. Wspólny dla oddziałów jednej szkoły. Zakres: 50,6 (Branżowa nr 9) – 174,6 (II LO) |
| **orientacja oddziału** r_d (ukryta) | patrz niżej |

**Orientacja oddziału** — wektor (ścisła, przyrodnicza, humanistyczna) długości 1:

```text
r_d = Σ k_p  /  |Σ k_p|        suma po przedmiotach: rozszerzenia oddziału ∪ przedmioty punktowane,
                               bez języków obcych; k_p = ORIENTACJA_PRZEDMIOTU[p]
brak takich przedmiotów (albo suma = 0)  →  r_d = (1, 1, 1)/√3   („neutralny”)
```

Orientacje przedmiotów (`kalibracja.ORIENTACJA_PRZEDMIOTU`, założenie):

| Przedmiot | (ścisła, przyrodnicza, humanistyczna) |
| --- | --- |
| matematyka, fizyka, informatyka | (1, 0, 0) |
| technika | (0,6, 0, 0) |
| chemia | (0,4, 0,6, 0) |
| biologia, przyroda | (0, 1, 0) |
| geografia | (0, 0,7, 0,3) |
| polski, historia, WOS | (0, 0, 1) |
| język obcy, drugi język obcy | (0, 0, 0,6) |
| muzyka, plastyka | (0, 0, 0,3) |
| WF, EDB | (0, 0, 0) — brak orientacji |

Przykład: oddział z rozszerzeniem biologia + chemia → (0, 1, 0) + (0,4, 0,6, 0) = (0,4, 1,6, 0) → po normalizacji ≈ (0,24, 0,97, 0): mocno przyrodniczy, lekko ścisły.

### 2.2 Tryb `losowe`

Dla każdego typu `liczba_szkol[typ]` szkół (domyślnie 9 LO / 12 T / 4 BS). Dla każdej szkoły:

| Wielkość | Wzór |
| --- | --- |
| prestiż | P_s = losowa wartość z `kalibracja.PRESTIZ[typ]` + N(0; 5) |
| liczba oddziałów | losowa wartość z `ODDZIALY_NA_SZKOLE[typ]` |
| oddziały | wzory z rzeczywistych oddziałów VULCAN tego typu, w losowej kolejności bez powtórzeń (gdy zabraknie — od początku) |
| pojemność | losowana z `POJEMNOSCI[typ]` z wagami = liczba wystąpień |
| kryteria ex-aequo | ustawowe; z p = `udzial_szkol_z_kryteriami_praktyki` (0,35) + suma % E8, z tego z p = 0,5 + ocena z matematyki |

Premii α w tym trybie nie ma.

---

## 3. Kandydaci

### 3.1 Liczba kandydatów

```text
n = round(kandydaci_na_miejsce × Σ pojemności oddziałów)       domyślnie: round(0,9 × 3972) = 3575
```

### 3.2 Cechy bazowe i ogólny wzór cechy

Dla każdego kandydata i:

```text
z_i  ~ N(0, 1)          zdolność ogólna
o_i  ~ N(0, I₃)         orientacja: 3 niezależne liczby N(0, 1) (ścisła, przyrodnicza, humanistyczna)
ô_i  = o_i / |o_i|      orientacja jako kierunek (długość 1) — używana w tytułach i wnioskach
```

Prawie każda widoczna wartość powstaje z **cechy ukrytej** liczonej jednym wzorem (`_cecha`):

```text
cecha = w · z  +  0,3 · (o · k̂)  +  √max(1 − w² − 0,09; 0,05) · ε
        └ zdolność ┘  └ orientacja ┘   └ szum (dopełnia wariancję do 1) ┘
```

- `w` — waga zdolności (różna dla E8, ocen, zachowania);
- `k` — kierunek przedmiotu z tabeli orientacji; liczy się tylko **kierunek**, nie długość (technika (0,6, 0, 0) działa jak matematyka). Gdy k = (0, 0, 0) (WF, EDB, zachowanie), składnik orientacji znika, a w pierwiastku nie odejmuje się 0,09;
- wariancja: w² + 0,3² + (1 − w² − 0,09) = 1, więc cecha ma rozkład N(0, 1). Dolna granica 0,05 pod pierwiastkiem działa dopiero przy w > 0,95.

**Intuicja.** Korelacja cechy ze zdolnością wynosi w. Przy w = 0,8 dwóch uczniów o tej samej zdolności nadal różni się wynikiem — szum ma odchylenie √0,27 ≈ 0,52.

### 3.3 Wyniki egzaminu ósmoklasisty (E8) — E1-D27

Dla polskiego, matematyki i języka obcego osobno:

```text
c      = cecha(w = 0,8, k = kierunek przedmiotu)          polski (0,0,1); matematyka (1,0,0); obcy (0,0,0,6)
q      = 100 · Φ(c + δ_E8)                                 „centyl” kandydata, 0–100
wynik% = najmniejszy wynik ze skali CKE 2026, którego centyl ≥ q      (transformacja kwantylowa)
```

- Skala centylowa: `data/zrodla/cke-e8-2026-centyle.json` (kraj, język obcy = angielski). Kształt rozkładu jest więc krajowy, a wynik to zawsze liczba całkowita, którą CKE faktycznie publikuje.
- **δ_E8** dobiera bisekcja (50 kroków, przedział [−3, 3]) na stałej siatce 4000 kwantyli N(0, 1) tak, by średnia wyników = średnia Rzeszowa 2026 (`E8_SREDNIA_DOCELOWA`: 72,4 / 65,6 / 82,5). Obecnie δ = 0,494 (polski), 0,471 (matematyka), 0,460 (obcy).
- Wynik seed 1: średnie 72,2 / 65,2 / 82,3, mediany 73 / 70 / 95.
- Zwolnienie z przedmiotu (§3.6) → brak wyniku w `wyniki_e8` (100% dolicza moduł reguł).

Przykład (bez szumu, orientacja 0): z = 1 → c = 0,8 → polski: q = 100 · Φ(1,294) ≈ 90,2 → **87%**. Ten sam kandydat z matematyki 90%, z angielskiego 98%. Kandydat przeciętny (c = 0): 76 / 73 / 95%. Słaby (c = −1): 56 / 33 / 56%.

### 3.4 Oceny ze świadectwa — E1-D28, E1-D43–D50, E1-Z12, E1-Z14

17 obowiązkowych przedmiotów (`Przedmiot`, bez religii — E1-Z13). Trzy kroki.

**Krok 1 — zdolność „świadectwowa” (E1-D44).** Oceny zależą od zdolności mierzonej egzaminem tylko częściowo:

```text
z_sw = r · z + √(1 − r²) · u          u ~ N(0, 1) — „łagodność oceniania” (szkoła, nauczyciel)
r    = zgodnosc_ocen_z_e8 = 0,8
```

z_sw nadal ma rozkład N(0, 1), więc ogólny rozkład ocen się nie zmienia. Zmienia się tylko to, *kto* ma dobre oceny: przy r < 1 część uczniów o średnim E8 ma wysokie oceny i odwrotnie. Z z_sw liczy się też zachowanie.

**Krok 2 — cecha oceny z przedmiotu p:**

```text
c_p = cecha(z → z_sw, w = w_p, k = kierunek przedmiotu p)
w_p = 0,9   dla przedmiotów „łatwych”: WF, plastyka, muzyka, technika   (WAGA_Z_LATWE, E1-D47)
w_p = 0,85  dla pozostałych                                             (waga_zdolnosci_w_ocenach)
```

**Krok 3 — z cechy na ocenę 2–6 (model progowy, „ordered probit”):**

```text
przedmioty główne:  x = c_p + δ_oc + s_p      progi z kształtu K(t)
przedmioty łatwe:   x = c_p + δ_oc            progi z kształtu ROZKLAD_OCEN_LATWE
ocena = 2 + liczba progów, które x przekroczyło
```

- **Progi** z kształtu {2: f₂, …, 6: f₆}: t_k = Φ⁻¹(f₂ + … + f_k), dla k = 2…5. Kształt mówi, jaki byłby rozkład ocen *przed* przesunięciem δ.
- **Kształt przedmiotów głównych** (E1-D43): mieszanka dwóch skrajnych kształtów, t = `oszczednosc_szostek`:

  ```text
  K(t) = (1 − t) · SZEROKI + t · OSZCZĘDNY
  SZEROKI   = {2: 5%,  3: 20%, 4: 35%, 5: 30%, 6: 10%}
  OSZCZĘDNY = {2: 11%, 3: 29%, 4: 30%, 5: 29%, 6: 1%}       (E1-D48)
  ```

  Domyślnie t = 1, więc progi wynoszą −1,227 / −0,253 / 0,524 / 2,326.
- **Kształt łatwych** (E1-Z14, E1-D50): {2: 3%, 3: 8%, 4: 21%, 5: 60%, 6: 8%} → progi −1,881 / −1,227 / −0,468 / 1,405. Na łatwe przedmioty `oszczednosc_szostek` nie działa. `ROZKLAD_OCEN_LATWE = None` wyłącza osobny kształt.
- **s_p — przesunięcie przedmiotu** (E1-Z12, `PRZESUNIECIE_PRZEDMIOTU`): matematyka, fizyka, chemia −0,2; reszta głównych 0. Stałe +0,3 dla łatwych są w kodzie, ale nieużywane, dopóki łatwe mają własny kształt.
- **δ_oc — kalibracja wyróżnień** (E1-D28, E1-D49): bisekcja (40 kroków, [−3, 3]) na stałej próbie 20 000 kandydatów (`SEED_KALIBRACJI` = 20261210) tak, by **54% kandydatów** (`UDZIAL_WYROZNIEN_DOCELOWY`) miało świadectwo z wyróżnieniem. Wartość zależy tylko od `waga_zdolnosci_w_ocenach` i `oszczednosc_szostek` (pamięć podręczna). Obecnie **δ_oc = 0,885**.
- **Ocena celująca z art. 44j** (E1-D35): kandydat z tytułem laureata konkursu przedmiotowego kuratora albo laureata/finalisty olimpiady ma 6 z przedmiotu tytułu, niezależnie od wylosowanej oceny.

**Jak δ przekłada się na oceny.** Ponieważ c_p ~ N(0, 1), udział danej oceny łatwo policzyć ręcznie:

| Przedmiot | szóstka, gdy | udział 6 | dwójka, gdy | udział 2 |
| --- | --- | --- | --- | --- |
| polski (s = 0) | c > 2,326 − 0,885 = 1,44 | 1 − Φ(1,44) ≈ 7,5% | c < −1,227 − 0,885 = −2,11 | ≈ 1,7% |
| matematyka (s = −0,2) | c > 1,64 | ≈ 5,0% | c < −1,91 | ≈ 2,8% |
| WF (łatwy) | c > 1,405 − 0,885 = 0,52 | ≈ 30% | c < −2,77 | ≈ 0,3% |

Wynik seed 1, wszystkie oceny: 2 / 3 / 4 / 5 / 6 = 1,5 / 9,4 / 20,1 / 56,8 / 12,2%.

Przykład (bez szumu, orientacja 0): z = 1 → z_sw = 0,8 → c_polski = 0,85 · 0,8 = 0,68 → x = 1,565 → między 0,524 a 2,326 → **5**. Matematyka: x = 1,365 → **5**. WF: c = 0,72, x = 1,605 > 1,405 → **6**.

### 3.5 Zachowanie i wyróżnienie

```text
c_zach   = cecha(z → z_sw, w = 0,9 (WAGA_Z_ZACHOWANIA), k = (0,0,0))     bez δ
zachowanie: progi z ROZKLAD_ZACHOWANIA = {1: 0,5%, 2: 1,5%, 3: 5%, 4: 13%, 5: 37%, 6: 43%}
            → progi −2,576 / −2,054 / −1,476 / −0,842 / 0,176         (1 = naganne … 6 = wzorowe)
```

Rozkład zachowania jest więc dokładnie taki jak w tabeli (80% co najmniej bardzo dobre). Waga 0,9 wiąże je mocno z ocenami: uczeń ze średnią ≥ 4,75 ma zachowanie ≥ bardzo dobre w ok. 99% przypadków (E1-D50).

**Wyróżnienie** (§19 rozp. o ocenianiu, w generatorze uproszczone): średnia 17 ocen ≥ 4,75 **i** zachowanie ≥ 5. Średnia z 17 ocen zmienia się skokami co 1/17 ≈ 0,059, dlatego mediana średniej wynosi 4,82 (E1-O8).

### 3.6 Tytuły dające pierwszeństwo i zwolnienia z E8 — E1-D32–D34, E1-Z9

**Kto dostaje tytuł:**

```text
talent_i = z_i + 0,5 · ε
tytuł dostaje dokładnie round(udzial_tytulow_pierwszenstwa × n) kandydatów o najwyższym talencie
           domyślnie round(0,021 × 3575) = 75
```

**Dziedzina tytułu** (10 przedmiotów z `DZIEDZINY_TYTULOW`): losowanie z wagami

```text
waga_d = waga_bazowa_d · exp(2 · k̂_d · ô_i)       waga_bazowa: 1,0; informatyka i WOS 0,5
```

Przykład: kandydat o czysto ścisłej orientacji (ô = (1, 0, 0)): matematyka i fizyka dostają wagę e² ≈ 7,4, biologia 1,0, polski 1,0. Matematyka i fizyka mają więc ok. 7 razy większą szansę niż biologia (chemia ≈ 3, bo ma też składnik przyrodniczy).

**Rodzaj tytułu:** z p = `UDZIAL_OLIMPIAD_W_TYTULACH` (0,10) olimpiada ogólnopolska (laureat z p = 0,4, inaczej finalista); w pozostałych 90% laureat wojewódzkiego konkursu przedmiotowego kuratora.

**Zwolnienia:**
- tytuł z polskiego, matematyki lub języka obcego → zwolnienie z tego przedmiotu E8 (art. 44zx, z mocy prawa) → brak wyniku;
- `udzial_zwolnien_innych` (domyślnie 0): każdy kandydat bez tytułu z tym p dostaje zwolnienie — z p = 0,5 z całego egzaminu (art. 44zw), inaczej z jednego losowego przedmiotu (art. 44zz).

### 3.7 Pozostałe osiągnięcia, wolontariat, kryteria remisowe (placeholdery, E1-Z7)

```text
p_osiągnięcia(z) = 1 / (1 + exp(−(logit(0,15) + z)))          logit(0,15) = ln(0,15/0,85) ≈ −1,73
```

Szansa rośnie ze zdolnością: z = 0 → 15%, z = 1 → 32%, z = −1 → 6%. Jeśli kandydat ma osiągnięcie:
- 70%: „inne zawody”, wysokie miejsce; zakres wiedzy / sportowy / artystyczny po 1/3; szczebel powiatowy / wojewódzki / krajowy = 50 / 35 / 15%;
- 30%: konkurs kuratora tematyczny, szczebel wojewódzki; finalista 70%, laureat 30%.

Tytuł z §3.6 jest dopisywany do tych osiągnięć. Wynik seed 1: 19,9% kandydatów ma co najmniej jedno osiągnięcie.

| Wielkość | Wzór |
| --- | --- |
| wolontariat | p = 0,30 (`P_WOLONTARIAT`), niezależnie |
| kryteria remisowe | każde osobno z p z `P_KRYTERIA_REMISOWE`: wielodzietność 15%, samotne wychowywanie 8%, niepełnosprawność rodzica 3%, problemy zdrowotne / niepełnosprawność kandydata / rodzeństwa po 2%, piecza zastępcza 1%, niepełnosprawność obojga rodziców 0,5% |
| imię, nazwisko | losowo z 16-elementowych list (bez znaczenia dla przydziału) |

---

## 4. Wnioski — model preferencji (E1-D26, E1-D30, E1-D41)

### 4.1 Prestiż oddziału na skali miejsc

Prestiż szkoły (punkty 0–200) przelicza się na tę samą skalę co zdolność z, czyli N(0, 1). Pozwala to porównać „poziom oddziału” z „poziomem ucznia”:

```text
1. posortuj oddziały rosnąco wg prestiżu szkoły
2. dla każdego oddziału: q = (suma pojemności oddziałów do niego włącznie − połowa jego pojemności) / wszystkie miejsca
3. Pr_d = Φ⁻¹(q)
```

Oddział, nad którym jest 90% słabszych miejsc, dostaje Pr ≈ 1,28 i „pasuje” do ucznia z z ≈ 1,28 (lepszego od 90% uczniów). Zakres: −2,86 (Branżowa nr 9) … +2,63 (II LO). Oddziały jednej szkoły mają ten sam prestiż szkoły, ale różne Pr, bo zajmują kolejne odcinki skali miejsc.

### 4.2 Użyteczność oddziału dla kandydata

```text
u(i, d) =  waga_prestizu · Pr_d                    ambicja: lepsza szkoła = lepiej       (1,2)
         − waga_poziomu  · (Pr_d − z_i)²           kara za oddział daleki od własnego poziomu  (1,0)
         + waga_profilu  · (ô_i · r_d)             dopasowanie profilu, od −1 do 1          (1,0)
         + szum_preferencji · ε                    indywidualny gust                        (0,5)
         + α_d                                     premia za popularność oddziału (tylko wierna kopia)
```

Bez szumu, profilu i α optimum wypada w Pr = z + waga_prestizu / (2 · waga_poziomu) = **z + 0,6**. Kandydat celuje więc ok. 0,6 odchylenia powyżej własnego poziomu („ambicja”). Przykład: uczeń przeciętny (z = 0) najchętniej wybiera oddziały na poziomie ok. 73. centyla miejsc (Φ(0,6) ≈ 0,73).

### 4.3 Premia za popularność α_d (E1-D41)

Jedna stała na oddział, wspólna dla wszystkich kandydatów, wczytywana z `data/kalibracja/atrakcyjnosc-oddzialow-2026.json`. Liczy ją skrypt `uv run python -m nabor.generator.kalibruj_popularnosc`:

```text
α_d ← 0                                                         start
powtórz 8 razy:
    wygeneruj nabory dla seedów 0–2 z bieżącymi α
    chętni_d = (liczba wniosków zawierających oddział d) / pojemność d      (średnia z 3 seedów)
    α_d ← α_d + 0,5 · ln( max(chętni VULCAN_d; 0,1) / max(chętni generatora_d; 0,1) )
sprawdź na seedach 3–5 i zapisz
```

Za mało chętnych → α rośnie, za dużo → maleje. Współczynnik 0,5 tłumi skoki. Stan pliku: 2026-12-10, v0.9, test na seedach 3–5: Spearman 0,989, Pearson 0,995. α od −0,96 do +1,47.

Generator ostrzega, gdy parametry wpływające na wnioski (`waga_*`, `szum_preferencji`, `srednio_oddzialow_na_szkole`, `kandydaci_na_miejsce`, `max_szkol`, `max_oddzialow_we_wniosku`, `szkoly`) różnią się od zapisanych w pliku. Lista parametrów pomijanych w tym sprawdzeniu: `kalibracja.PARAMETRY_BEZ_WPLYWU_NA_PREMIE`.

### 4.4 Budowa listy we wniosku (E1-D16, E1-D30)

```text
m_i = min(1 + Poisson(srednio_oddzialow_na_szkole − 1), max_oddzialow_we_wniosku)    = min(1 + Poisson(1,3), 6)
dla każdej szkoły s:  najlepsze_s = m_i oddziałów szkoły s o najwyższym u (lub wszystkie, gdy szkoła ma mniej)
szkoły uporządkuj wg u ich najlepszego oddziału; weź max_szkol (3) pierwszych
lista = oddziały szkoły 1 (malejąco wg u), potem szkoły 2, potem szkoły 3     — bloki szkół
data złożenia = 18.05.2026 08:00 + jednostajnie losowa liczba sekund z okna do 12.06.2026 15:00
```

Liczba m_i jest losowana raz na kandydata, ta sama dla wszystkich jego szkół. Wynik seed 1: średnio 6,72 oddziału na wniosek, zawsze 3 szkoły.

---

## 5. Pokrętła — co zmienić, żeby uzyskać efekt

### 5.1 Parametry scenariusza (`ParametryScenariusza`, bez zmiany kodu)

| Parametr | Domyślnie | Gdzie we wzorach | Efekt zwiększenia | Po zmianie przelicz α? |
| --- | --- | --- | --- | --- |
| `seed` | 0 | rng | inna próba z tych samych rozkładów | nie |
| `seed_losowania` | = `seed` | tylko zapis w `ParametryNaboru` | inne losowanie remisów w silniku; nabór bez zmian | nie |
| `szkoly` | `rzeszow2026` | §2 | — (`losowe` = szkoły losowane, bez α) | — |
| `premia_popularnosci` | True | α_d w §4.2 | False = sam model preferencji | — |
| `liczba_szkol` | None | §2.2 | więcej szkół (tylko tryb losowy) | nie |
| `kandydaci_na_miejsce` | 0,9 | n w §3.1 | więcej kandydatów, większa konkurencja | **tak** |
| `max_szkol` | 3 | §4.4 | dłuższe wnioski; też limit prawny w naborze | **tak** |
| `srednio_oddzialow_na_szkole` | 2,3 | m_i w §4.4 | więcej oddziałów na szkołę we wniosku | **tak** |
| `max_oddzialow_we_wniosku` | 6 | m_i w §4.4 | wyższy sufit m_i | **tak** |
| `waga_prestizu` | 1,2 | §4.2 | większa ambicja, popyt bardziej skupiony na najlepszych | **tak** |
| `waga_poziomu` | 1,0 | §4.2 | kandydaci trzymają się bliżej własnego poziomu | **tak** |
| `waga_profilu` | 1,0 | §4.2 | profil ważniejszy | **tak** |
| `szum_preferencji` | 0,5 | §4.2 | preferencje bardziej przypadkowe | **tak** |
| `waga_zdolnosci_w_ocenach` (w) | 0,85 | w_p w §3.4 (główne) | oceny ucznia bardziej spójne, rankingi oddziałów bardziej podobne; δ_oc liczy się od nowa | nie |
| `oszczednosc_szostek` (t) | 1,0 | K(t) w §3.4 | mniej szóstek w głównych (0 = ok. 27% szóstek ogółem); δ_oc od nowa | nie |
| `zgodnosc_ocen_z_e8` (r) | 0,8 | z_sw w §3.4 | oceny silniej zgodne z E8; przy niższym r więcej wyróżnień w technikach | nie |
| `udzial_tytulow_pierwszenstwa` | 0,021 | §3.6 | więcej laureatów z pierwszeństwem | nie |
| `udzial_zwolnien_innych` | 0 | §3.6 | więcej zwolnień z E8 (testy modułu reguł) | nie |
| `udzial_szkol_z_kryteriami_praktyki` | 0,35 | §2.2 | więcej szkół z dodatkowymi kryteriami ex-aequo (tylko tryb losowy) | nie |

Z wiersza poleceń dostępne są tylko `--seed`, `--seed-losowania`, `--szkoly`, `--kandydaci-na-miejsce`, `--max-szkol`. Pozostałe parametry ustawia się w Pythonie, np. `generuj(ParametryScenariusza(seed=1, oszczednosc_szostek=0.5))`. Raport ocen przyjmuje dodatkowo `--oszczednosc-szostek`, `--waga-zdolnosci-w-ocenach`, `--zgodnosc-ocen-z-e8`.

### 5.2 Stałe kalibracji (`kalibracja.py`, zmiana w kodzie)

| Stała | Wartość | Gdzie | Pochodzenie |
| --- | --- | --- | --- |
| `E8_SREDNIA_DOCELOWA` | 72,4 / 65,6 / 82,5 | δ_E8 (§3.3) | średnie Rzeszowa 2026 (wtórne, CIE) |
| waga z w E8 | 0,8 | §3.3 (w kodzie `generuj.py`) | założenie; korelacje E8 między przedmiotami 0,56–0,66 |
| `UDZIAL_WYROZNIEN_DOCELOWY` | 0,54 | δ_oc (§3.4) | E1-D49: ≈ 56% przyjętych jak VULCAN |
| `ROZKLAD_OCEN_SZEROKI` / `OSZCZEDNY` | §3.4 | K(t) | założenie (E1-D43, E1-D48) |
| `ROZKLAD_OCEN_LATWE`, `PRZEDMIOTY_LATWE` | §3.4 | łatwe przedmioty | założenie (E1-Z14, E1-D50) |
| `WAGA_Z_LATWE` | 0,9 | w_p łatwych | E1-D47 |
| `PRZESUNIECIE_PRZEDMIOTU` | ścisłe −0,2 | s_p | założenie (E1-Z12) |
| `ROZKLAD_ZACHOWANIA`, `WAGA_Z_ZACHOWANIA` | §3.5; 0,9 | zachowanie | założenie (E1-Z8, E1-D50) |
| `PROG_SREDNIEJ_WYROZNIENIA`, `MIN_ZACHOWANIE_WYROZNIENIA` | 4,75; 5 | wyróżnienie | §19 rozporządzenia |
| `SEED_KALIBRACJI`, `PROBA_KALIBRACJI` | 20261210; 20 000 | δ_oc | stała próba |
| `ORIENTACJA_PRZEDMIOTU` | §2.1 | cechy, r_d, dziedziny tytułów | założenie |
| `UDZIAL_OLIMPIAD_W_TYTULACH`, `UDZIAL_LAUREATOW_W_OLIMPIADACH`, `DZIEDZINY_TYTULOW` | 0,10; 0,4; §3.6 | tytuły | research (E1-Z9) + założenie |
| `P_OSIAGNIECIE_SREDNIO`, `P_WOLONTARIAT`, `P_KRYTERIA_REMISOWE` | 0,15; 0,30; §3.7 | §3.7 | placeholdery (E1-Z7) |
| `PRESTIZ`, `POJEMNOSCI`, `ODDZIALY_NA_SZKOLE` | listy | tryb losowy | VULCAN 2026 |

Stałe zapisane wprost w `generuj.py` (bez nazwy w `kalibracja.py`): waga orientacji 0,3 i dolna granica szumu 0,05 (§3.2), waga z w E8 0,8, szum talentu 0,5 i współczynnik 2 w wagach dziedzin (§3.6), wpływ z na osiągnięcia (współczynnik 1,0) i podziały 70/30 (§3.7), okno dat złożenia (§4.4).

### 5.3 Po zmianie czego co się przelicza samo

| Zmiana | δ_E8 | δ_oc | α (plik) |
| --- | --- | --- | --- |
| skala CKE / `E8_SREDNIA_DOCELOWA` / waga z w E8 | samo | — | — |
| kształty ocen, wagi ocen, `UDZIAL_WYROZNIEN_DOCELOWY`, zachowanie | — | samo | nie trzeba |
| parametry preferencji, liczba kandydatów, budowa wniosku | — | — | **ręcznie**: `kalibruj_popularnosc` (generator ostrzega) |

---

## 6. Przybliżone punkty i przydział (miernik pomocniczy, nie silnik)

Do porównań z VULCAN przed powstaniem silnika (`przydzial_przyblizony.py`, E1-D44). **Nie jest to mechanizm referencyjny.**

```text
punkty ≈ 0,35·E8_polski + 0,35·E8_mat + 0,3·E8_obcy          (zwolniony z przedmiotu = 100)
       + pkt(polski) + pkt(matematyka) + pkt(pozycja 1) + pkt(pozycja 2)      pozycja „max” = najlepsza ocena
       + 7 · wyróżnienie + 3 · wolontariat
pkt(ocena): 6 → 18, 5 → 17, 4 → 14, 3 → 8, 2 → 2
```

Pomija osiągnięcia, pierwszeństwo laureatów, kryteria ex-aequo i rundę uzupełniającą. Przydział: odroczona akceptacja (kandydat proponuje kolejne oddziały z wniosku, oddział trzyma najlepszych do pojemności, remis wg id). Na nim liczone są „przyjęci wg typu szkoły” w raporcie porównania.

---

## 7. Znane uproszczenia

- Wyróżnienie liczone ze średniej wszystkich 17 ocen generatora (bez religii i zajęć dodatkowych).
- Kształty ocen, zachowania, osiągnięcia, wolontariat i kryteria remisowe to założenia, nie dane (E1-Z7, E1-Z8, E1-Z14). δ_oc dopasowuje tylko udział wyróżnień.
- Kształt rozkładu E8 przyjęto jak krajowy, a średnie jak w Rzeszowie. Kandydaci spoza miasta nie są modelowani osobno (E1-D50).
- Prestiż oddziału = prestiż szkoły (oddziały jednej szkoły różni tylko pozycja na skali miejsc, profil i α).
- Jedna runda, jedna wersja wniosku (A6 po silniku, E1-D37).

---

## 8. Jak aktualizować ten dokument

Przy każdej zmianie w `src/nabor/generator/`:

1. zmieniony wzór → odpowiednia sekcja §2–§4 (wzór + przykład liczbowy, jeśli się zmienił);
2. nowy lub zmieniony parametr → tabela §5.1 (z kolumną „przelicz α?”); nowa stała → §5.2;
3. zmiana kalibracji → nowe wartości δ_E8 / δ_oc (polecenie niżej) i wynik seed 1 w §3;
4. nagłówek „Stan” (wersja, data, decyzja) i odesłanie do wpisu w `DECYZJE.md`.

Bieżące wartości δ i progów:

```text
uv run python -c "from nabor.generator.generuj import _skala_e8, _przesuniecie_ocen, _progi, ksztalt_ocen; from nabor.generator import kalibracja as K; print([round(_skala_e8(p)[2],3) for p in ('jezyk_polski','matematyka','jezyk_obcy')], round(_przesuniecie_ocen(K.WAGA_ZDOLNOSCI_W_OCENACH, K.OSZCZEDNOSC_SZOSTEK),3), _progi(ksztalt_ocen(K.OSZCZEDNOSC_SZOSTEK))[1], _progi(K.ROZKLAD_OCEN_LATWE)[1])"
```
