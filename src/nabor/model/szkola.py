"""Model szkoły i oddziału: fakty ustalane przez dyrektora/organ, bez logiki prawnej.

Struktura płaska (E1-D10): oddział wskazuje szkołę przez szkola_id; całość zbiera kontener naboru.
Popularność szkoły nie jest polem modelu — należy do generatora (E1-D9).
Wszystkie oddziały są ogólnodostępne (art. 134 PO); pozostałe typy są poza zakresem (E1-O6).
Odesłania E1-…: docs/DECYZJE.md.
"""

from dataclasses import dataclass

from nabor.model.katalogi import Przedmiot, TypSzkoly


@dataclass(frozen=True, slots=True)
class Szkola:
    """Szkoła ponadpodstawowa."""

    id: str
    nazwa: str
    typ: TypSzkoly


@dataclass(frozen=True, slots=True)
class Oddzial:
    """Oddział (klasa I), do którego kandydat składa wniosek.

    id: unikalne w całym naborze.
    profil: etykieta („mat-fiz”, „technik informatyk”); nie wpływa na przydział,
        służy analizie wyników (E1-D11).
    pojemnosc: liczba miejsc ustalona przez dyrektora; stała w trakcie naboru (E1-O4).
    przedmioty_punktowane: 2 obowiązkowe zajęcia wskazane przez dyrektora „do danego oddziału”
        (art. 134 ust. 2 pkt 2 PO). Polski i matematyka liczą się zawsze i nie są tu wpisywane.
    """

    id: str
    szkola_id: str
    profil: str
    pojemnosc: int
    przedmioty_punktowane: tuple[Przedmiot, Przedmiot]
