from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class UzytkownikBase(BaseModel):
    email: str

class UzytkownikTworzenie(UzytkownikBase):
    haslo: str

class Uzytkownik(UzytkownikBase):
    id: int
    rola_id: int
    class Config:
        from_attributes = True

class WydarzenieBase(BaseModel):
    nazwa: str
    kategoria: str # tekst z formularza
    miejsce: str   # tekst z formularza
    opis: Optional[str] = None
    data_wydarzenia: datetime
    cena_biletu: float = 0.0
    liczba_miejsc: int
    status: Optional[str] = "Aktywne"

class WydarzenieTworzenie(WydarzenieBase):
    pass

class Wydarzenie(BaseModel): # Schemat do wyświetlania listy
    id: int
    nazwa: str
    opis: Optional[str]
    cena_biletu: float
    liczba_miejsc: int
    data_wydarzenia: datetime
    status: str
    kategoria_id: int
    lokalizacja_id: int
    class Config:
        from_attributes = True

class Rezerwacja(BaseModel):
    id: int
    uzytkownik_id: int
    wydarzenie_id: int
    numer_miejsca: int
    status_platnosci: str
    class Config:
        from_attributes = True