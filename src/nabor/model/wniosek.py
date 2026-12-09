"""Model wniosku: preferencje kandydata, oddzielone od faktów o kandydacie (E1-D15).

Odesłania E1-…: docs/DECYZJE.md.
"""

from dataclasses import dataclass
from datetime import datetime

from nabor.model.katalogi import Runda


@dataclass(frozen=True, slots=True)
class Wniosek:
    """Jedna wersja wniosku kandydata w danej rundzie naboru.

    oddzialy: id oddziałów od najbardziej do najmniej preferowanego (płaska lista, E1-D16).
        Oddziały jednej szkoły stoją obok siebie (kolejność szkół, art. 150 ust. 1 pkt 5 PO) —
        sprawdza walidacja. Limity szkół i oddziałów to parametry naboru (E1-D17).
    zlozono: data i godzina złożenia tej wersji wniosku (E1-D19). Obecnie nie wpływa na
        rozstrzyganie remisów (w Rzeszowie nie stosuje się kolejności zgłoszeń, E1-D20).
    runda: runda główna albo uzupełniająca (E1-D18).
    wersja: 1 = złożony; kolejne = zmiany w oknie zmian (np. po wynikach E8). Silnik w danej
        rundzie dostaje najwyższą wersję.
    """

    kandydat_id: str
    oddzialy: tuple[str, ...]
    zlozono: datetime
    runda: Runda = Runda.GLOWNA
    wersja: int = 1

    def __post_init__(self) -> None:
        # Walidacja fizyczna (E1-D8); prawną i powiązania robi nabor.model.walidacja.
        if self.wersja < 1:
            raise ValueError(f"wniosek {self.kandydat_id}: wersja {self.wersja} musi być ≥ 1")
