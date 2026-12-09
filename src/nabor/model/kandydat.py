"""Model kandydata: same fakty z dokumentów, bez logiki prawnej.

Punkty, wyróżnienie, pierwszeństwo i kwalifikację wylicza moduł reguł (E1-D2–D4
w docs/DECYZJE.md; opis pól: docs/etap-1/model-kandydata.md). Obiekty są niezmienne;
wariant sytuacji tworzy się przez dataclasses.replace(kandydat, pole=...).
"""

from dataclasses import dataclass, field

from nabor.model.katalogi import (
    KryteriumRemisowe,
    Ocena,
    PodstawaZwolnienia,
    Przedmiot,
    PrzedmiotE8,
    RodzajZawodow,
    Szczebel,
    Tytul,
    WpisNaSwiadectwie,
    Zachowanie,
    Zakres,
)


@dataclass(frozen=True, slots=True)
class Osiagniecie:
    """Jeden tytuł/miejsce wpisany na świadectwo.

    zawody_id identyfikuje konkretne zawody — potrzebne do §6 ust. 2 rozp. 464
    (kilka osiągnięć z tych samych zawodów liczy się raz) i do liczenia „dwóch lub więcej tytułów”.
    dziedzina: przedmiot olimpiady/konkursu przedmiotowego (zwolnienie z E8 z art. 44zx uso), inaczej None.
    """

    zawody_id: str
    rodzaj: RodzajZawodow
    zakres: Zakres
    szczebel: Szczebel
    tytul: Tytul
    dziedzina: Przedmiot | None = None


@dataclass(frozen=True, slots=True)
class Zwolnienie:
    """Zwolnienie z egzaminu ósmoklasisty. przedmiot=None oznacza cały egzamin."""

    podstawa: PodstawaZwolnienia
    przedmiot: PrzedmiotE8 | None = None


@dataclass(frozen=True, slots=True)
class Kandydat:
    """Kandydat do szkoły ponadpodstawowej.

    wyniki_e8: wynik procentowy (liczba całkowita 0–100, CKE); brak przedmiotu = zwolnienie.
    oceny: pełne świadectwo (wszystkie obowiązkowe zajęcia), także wpis „zwolniony”.
    religia_etyka: opcjonalna ocena; poza średnią wg obecnego prawa (rozp. Dz.U. 2024 poz. 438),
        trzymana na potrzeby scenariusza z wyrokiem TK (przełącznik w regułach).
    Wyróżnienie nie jest polem — wylicza się je z ocen i zachowania (§19 rozp. o ocenianiu).
    Laureat olimpiady to osiągnięcie + zwolnienie; 100% z E8 dolicza moduł reguł.
    """

    id: str
    imie: str
    nazwisko: str
    wyniki_e8: dict[PrzedmiotE8, int]
    oceny: dict[Przedmiot, WpisNaSwiadectwie]
    zachowanie: Zachowanie
    zwolnienia: tuple[Zwolnienie, ...] = ()
    osiagniecia: tuple[Osiagniecie, ...] = ()
    wolontariat: bool = False
    kryteria_remisowe: frozenset[KryteriumRemisowe] = field(default_factory=frozenset)
    religia_etyka: Ocena | None = None

    def __post_init__(self) -> None:
        # Walidacja fizyczna (E1-D8); prawną robi nabor.model.walidacja.
        for przedmiot, wynik in self.wyniki_e8.items():
            if isinstance(wynik, bool) or not isinstance(wynik, int) or not 0 <= wynik <= 100:
                raise ValueError(f"{self.id}: wynik E8 {przedmiot.value}={wynik!r} poza 0–100")
