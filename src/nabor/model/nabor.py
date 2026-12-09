"""Kontener naboru: komplet danych jednego naboru przed przydziałem (E1-D21).

Wyjście generatora i wejście każdego silnika przydziału — wszystkie silniki dostają ten sam
obiekt, więc ich wyniki są porównywalne. Odesłania E1-…: docs/DECYZJE.md.
"""

from dataclasses import dataclass, field

from nabor.model.kandydat import Kandydat
from nabor.model.katalogi import Runda
from nabor.model.szkola import Oddzial, Szkola
from nabor.model.wniosek import Wniosek


@dataclass(frozen=True, slots=True)
class ParametryNaboru:
    """Parametry naboru, które nie należą do żadnego modelu.

    max_szkol: limit szkół we wniosku (art. 156 ust. 1 PO; E1-D17).
    max_oddzialow_w_szkole: limit oddziałów w jednej szkole; None = bez limitu (E1-D17).
    seed_losowania: ziarno losowania przy remisie po wyczerpaniu kryteriów ex-aequo (E1-O7, E1-D9);
        wspólne dla wszystkich silników, żeby porównanie było uczciwe.
    """

    max_szkol: int = 3
    max_oddzialow_w_szkole: int | None = None
    seed_losowania: int = 0

    def __post_init__(self) -> None:
        if self.max_szkol < 1:
            raise ValueError(f"max_szkol={self.max_szkol} musi być ≥ 1")
        if self.max_oddzialow_w_szkole is not None and self.max_oddzialow_w_szkole < 1:
            raise ValueError(f"max_oddzialow_w_szkole={self.max_oddzialow_w_szkole} musi być ≥ 1")


@dataclass(frozen=True, slots=True)
class Nabor:
    """Stan naboru przed przydziałem: szkoły, oddziały, kandydaci, wnioski i parametry.

    wnioski: wszystkie wersje we wszystkich rundach (E1-D18); obowiązującą wersję wybiera
        obowiazujace_wnioski().
    Spójność powiązań (istniejące szkoły/oddziały/kandydaci, limity) sprawdza walidacja (E1-D8).
    """

    szkoly: tuple[Szkola, ...]
    oddzialy: tuple[Oddzial, ...]
    kandydaci: tuple[Kandydat, ...]
    wnioski: tuple[Wniosek, ...]
    parametry: ParametryNaboru = field(default_factory=ParametryNaboru)

    def obowiazujace_wnioski(self, runda: Runda = Runda.GLOWNA) -> dict[str, Wniosek]:
        """Dla każdego kandydata wniosek z danej rundy o najwyższej wersji."""
        wynik: dict[str, Wniosek] = {}
        for w in self.wnioski:
            if w.runda is runda and (
                w.kandydat_id not in wynik or w.wersja > wynik[w.kandydat_id].wersja
            ):
                wynik[w.kandydat_id] = w
        return wynik
