"""Model szkoły i oddziału: fakty ustalane przez dyrektora/organ, bez logiki prawnej.

Struktura płaska (E1-D10): oddział wskazuje szkołę przez szkola_id; całość zbiera kontener naboru.
Popularność szkoły nie jest polem modelu — należy do generatora (E1-D9).
Wszystkie oddziały są ogólnodostępne (art. 134 PO); pozostałe typy są poza zakresem (E1-O6).
Odesłania E1-…: docs/DECYZJE.md.
"""

from dataclasses import dataclass

from nabor.model.katalogi import Przedmiot, RodzajKryteriumExAequo, TypSzkoly


@dataclass(frozen=True, slots=True)
class Szkola:
    """Szkoła ponadpodstawowa."""

    id: str
    nazwa: str
    typ: TypSzkoly


@dataclass(frozen=True, slots=True)
class KryteriumExAequo:
    """Jedna pozycja listy kryteriów ex-aequo oddziału (E1-D20).

    przedmiot: tylko dla OCENA_Z_PRZEDMIOTU, inaczej None.
    """

    rodzaj: RodzajKryteriumExAequo
    przedmiot: Przedmiot | None = None


KRYTERIA_USTAWOWE: tuple[KryteriumExAequo, ...] = (
    KryteriumExAequo(RodzajKryteriumExAequo.PROBLEMY_ZDROWOTNE),
    KryteriumExAequo(RodzajKryteriumExAequo.KRYTERIA_ART_131),
)
"""Lista ex-aequo wynikająca wyłącznie z ustawy (art. 134 ust. 3–4 PO) — wariant „tylko ustawa”."""


PozycjaPunktowana = tuple[Przedmiot, ...]
"""Jedna z 2 pozycji punktowanych oddziału: liczy się najlepsza ocena z wymienionych przedmiotów
(E1-D38). Jeden przedmiot = zwykła pozycja; kilka = praktyka „max(biologia, chemia)” lub
„język obcy — najwyższa ocena” = (JEZYK_OBCY, DRUGI_JEZYK_OBCY) (E1-Z10)."""


@dataclass(frozen=True, slots=True)
class Oddzial:
    """Oddział (klasa I), do którego kandydat składa wniosek.

    id: unikalne w całym naborze.
    profil: etykieta („mat-fiz”, „technik informatyk”); nie wpływa na przydział,
        służy analizie wyników (E1-D11).
    pojemnosc: liczba miejsc ustalona przez dyrektora; stała w trakcie naboru (E1-O4).
    przedmioty_punktowane: 2 pozycje wskazane przez dyrektora „do danego oddziału”
        (art. 134 ust. 2 pkt 2 PO). Polski i matematyka liczą się zawsze i nie są tu wpisywane.
        Każda pozycja to krotka przedmiotów — liczy się najlepsza ocena (E1-D38, E1-Z10);
        pojedynczy Przedmiot jest zamieniany na krotkę jednoelementową.
    kryteria_ex_aequo: lista kryteriów przy równej liczbie punktów, jak w systemie VULCAN
        (E1-D20); stosowana kolejno (E1-Z6). Gdy się wyczerpie — losowanie (E1-O7).
    """

    id: str
    szkola_id: str
    profil: str
    pojemnosc: int
    przedmioty_punktowane: tuple[PozycjaPunktowana, PozycjaPunktowana]
    kryteria_ex_aequo: tuple[KryteriumExAequo, ...] = KRYTERIA_USTAWOWE

    def __post_init__(self) -> None:
        # Walidacja fizyczna (E1-D8); prawną robi nabor.model.walidacja.
        if self.pojemnosc <= 0:
            raise ValueError(f"{self.id}: pojemność {self.pojemnosc} musi być > 0")
        pozycje = tuple((p,) if isinstance(p, Przedmiot) else tuple(p) for p in self.przedmioty_punktowane)
        if len(pozycje) != 2 or not all(pozycje):
            raise ValueError(f"{self.id}: oddział ma dokładnie 2 niepuste pozycje punktowane")
        object.__setattr__(self, "przedmioty_punktowane", pozycje)
