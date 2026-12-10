"""Słowniki wynikające z przepisów o rekrutacji (nabór 2026/27).

Jedno miejsce na wartości zależne od prawa: zmiana przepisów = zmiana tego pliku.
Źródła i weryfikacja: docs/etap-1/model-kandydata.md, docs/etap-0/etap-0-wyniki.md.
"""

from enum import Enum, IntEnum


class Ocena(IntEnum):
    """Ocena końcowa w skali 1–6."""

    NIEDOSTATECZNY = 1
    DOPUSZCZAJACY = 2
    DOSTATECZNY = 3
    DOBRY = 4
    BARDZO_DOBRY = 5
    CELUJACY = 6


class Adnotacja(Enum):
    """Wpis na świadectwie zamiast oceny (np. §6a rozp. o ocenianiu, zwolnienie z drugiego języka)."""

    ZWOLNIONY = "zwolniony"


WpisNaSwiadectwie = Ocena | Adnotacja


class Zachowanie(IntEnum):
    """Ocena zachowania. Wyróżnienie wymaga co najmniej BARDZO_DOBRE (§19 ust. 1 rozp. o ocenianiu)."""

    NAGANNE = 1
    NIEODPOWIEDNIE = 2
    POPRAWNE = 3
    DOBRE = 4
    BARDZO_DOBRE = 5
    WZOROWE = 6


class Przedmiot(Enum):
    """Obowiązkowe zajęcia edukacyjne ze świadectwa ukończenia SP (ramowy plan, rozp. Dz.U. 2025 poz. 363).

    Edukacja zdrowotna (nieobowiązkowa w 2025/26) i religia/etyka (poza siatką obowiązkowych)
    nie należą do tej puli — dyrektor wskazuje do punktacji 2 z obowiązkowych zajęć (art. 134 ust. 2 pkt 2 PO).
    """

    JEZYK_POLSKI = "jezyk_polski"
    JEZYK_OBCY = "jezyk_obcy"
    DRUGI_JEZYK_OBCY = "drugi_jezyk_obcy"
    MUZYKA = "muzyka"
    PLASTYKA = "plastyka"
    HISTORIA = "historia"
    WOS = "wos"
    PRZYRODA = "przyroda"
    GEOGRAFIA = "geografia"
    BIOLOGIA = "biologia"
    CHEMIA = "chemia"
    FIZYKA = "fizyka"
    MATEMATYKA = "matematyka"
    INFORMATYKA = "informatyka"
    TECHNIKA = "technika"
    WYCHOWANIE_FIZYCZNE = "wychowanie_fizyczne"
    EDB = "edukacja_dla_bezpieczenstwa"


class PrzedmiotE8(Enum):
    """Przedmioty egzaminu ósmoklasisty punktowane w §3 rozp. 464 (mnożniki 0,35 / 0,35 / 0,3)."""

    JEZYK_POLSKI = "jezyk_polski"
    MATEMATYKA = "matematyka"
    JEZYK_OBCY = "jezyk_obcy"


class PodstawaZwolnienia(Enum):
    """Podstawa zwolnienia z egzaminu ósmoklasisty (ustawa o systemie oświaty).

    Zweryfikowane na t.j. Dz.U. 2025 poz. 881 (fact-check 2026-12-02, agent-outputs/fact-check/2026-12-02-zasady-rekrutacji-finalny.md).
    """

    CALY_EGZAMIN = "art_44zw"         # art. 44zw ust. 2 i 4 uso; punkty wg §8 ust. 1 rozp. 464
    PRZEDMIOT = "art_44zz"            # art. 44zz ust. 2 uso; punkty wg §8 ust. 2 rozp. 464
    TYTUL_LAUREATA_FINALISTY = "art_44zx"  # art. 44zx uso; zwolnienie = najwyższy wynik


class RodzajZawodow(Enum):
    """Kto i na jakiej podstawie organizuje zawody (tabela §6 ust. 1 rozp. 464, art. 132 PO)."""

    OLIMPIADA_OGOLNOPOLSKA = "olimpiada"        # art. 132 PO, art. 134 ust. 2 pkt 4 lit. a
    KONKURS_KURATORA = "konkurs_kuratora"        # §6 ust. 1 pkt 1 (ponadwoj., porozumienie) i pkt 3 (woj.)
    KONKURS_ART_22_UST_6 = "konkurs_art_22_6"    # §6 ust. 1 pkt 2 i 4 (art. 22 ust. 6 uso)
    INNE_ZAWODY = "inne_zawody"                  # §6 ust. 1 pkt 5 (wiedzy, artystyczne, sportowe)


class Zakres(Enum):
    """Zakres zawodów."""

    PRZEDMIOTOWY = "przedmiotowy"
    TEMATYCZNY = "tematyczny"
    INTERDYSCYPLINARNY = "interdyscyplinarny"
    ARTYSTYCZNY = "artystyczny"
    SPORTOWY = "sportowy"
    WIEDZY = "wiedzy"


class Szczebel(Enum):
    MIEDZYNARODOWY = "miedzynarodowy"
    KRAJOWY = "krajowy"  # ogólnopolski
    PONADWOJEWODZKI = "ponadwojewodzki"
    WOJEWODZKI = "wojewodzki"
    POWIATOWY = "powiatowy"


class Tytul(Enum):
    LAUREAT = "laureat"
    FINALISTA = "finalista"
    WYSOKIE_MIEJSCE = "wysokie_miejsce"  # §6 ust. 1 pkt 5: „wysokie miejsce” lub zwycięski tytuł


class TypSzkoly(Enum):
    """Typy szkół ponadpodstawowych objęte naborem (art. 18 ust. 1 pkt 2 lit. a–c PO, art. 134 ust. 1)."""

    LICEUM = "liceum_ogolnoksztalcace"
    TECHNIKUM = "technikum"
    BRANZOWA_I_STOPNIA = "branzowa_szkola_i_stopnia"


class RodzajKryteriumExAequo(Enum):
    """Rodzaj kryterium z listy „kryteriów ex-aequo” oddziału w systemie naboru (E1-D20).

    Pierwsze dwa to etapy ustawowe (art. 134 ust. 3–4 PO); pozostałe to praktyka szkół
    w Rzeszowie spoza ustawy (portal rzeszowprojekt.edu.com.pl, fact-check 2026-12-09).
    """

    PROBLEMY_ZDROWOTNE = "problemy_zdrowotne"       # etap 2, art. 134 ust. 3
    KRYTERIA_ART_131 = "kryteria_art_131"           # etap 3, art. 131 ust. 2 — łącznie, jednakowa wartość
    SUMA_PROCENT_E8 = "suma_procent_e8"             # sumaryczny wynik procentowy egzaminu
    PUNKTY_OSIAGNIECIA = "punkty_osiagniecia"       # punkty z rozp. 464 §6
    OCENA_Z_PRZEDMIOTU = "ocena_z_przedmiotu"       # ocena ze wskazanego przedmiotu
    OCENA_ZACHOWANIA = "ocena_zachowania"           # np. regulamin ZSEl


class Runda(Enum):
    """Runda naboru, w której złożono wniosek (art. 161 PO: postępowanie uzupełniające)."""

    GLOWNA = "glowna"
    UZUPELNIAJACA = "uzupelniajaca"


class KryteriumRemisowe(Enum):
    """Kryteria rozstrzygania remisów.

    Etap 2: art. 134 ust. 3 PO. Etap 3: art. 131 ust. 2 pkt 1–7 PO (jednakowa wartość, ust. 3).
    """

    PROBLEMY_ZDROWOTNE = "problemy_zdrowotne"  # etap 2; orzeczenie/opinia poradni
    WIELODZIETNOSC = "wielodzietnosc"                              # pkt 1
    NIEPELNOSPRAWNOSC_KANDYDATA = "niepelnosprawnosc_kandydata"    # pkt 2
    NIEPELNOSPRAWNOSC_RODZICA = "niepelnosprawnosc_rodzica"        # pkt 3
    NIEPELNOSPRAWNOSC_OBOJGA_RODZICOW = "niepelnosprawnosc_obojga_rodzicow"  # pkt 4
    NIEPELNOSPRAWNOSC_RODZENSTWA = "niepelnosprawnosc_rodzenstwa"  # pkt 5
    SAMOTNE_WYCHOWYWANIE = "samotne_wychowywanie"                  # pkt 6
    PIECZA_ZASTEPCZA = "piecza_zastepcza"                          # pkt 7
