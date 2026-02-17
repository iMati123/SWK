from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from baza_danych import Baza
import datetime

# 1. TABELA RÓL
class Rola(Baza):
    __tablename__ = "role"
    id = Column(Integer, primary_key=True)
    nazwa = Column(String, unique=True) # np. 'Administrator', 'Organizator', 'Klient'

# 2. TABELA UŻYTKOWNIKÓW
class Uzytkownik(Baza):
    __tablename__ = "uzytkownicy"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    haslo = Column(String)
    rola_id = Column(Integer, ForeignKey("role.id"), default=1)

# 3. TABELA KATEGORII
class Kategoria(Baza):
    __tablename__ = "kategorie"
    id = Column(Integer, primary_key=True)
    nazwa = Column(String, unique=True) # np. 'Koncert', 'Teatr', 'Kino'

# 4. TABELA LOKALIZACJI
class Lokalizacja(Baza):
    __tablename__ = "lokalizacje"
    id = Column(Integer, primary_key=True)
    nazwa = Column(String) # np. 'Filharmonia Krakowska'
    adres = Column(String)
    miasto = Column(String)

# 5. TABELA WYDARZEŃ
class WydarzenieKulturalne(Baza):
    __tablename__ = "wydarzenia"
    id = Column(Integer, primary_key=True, index=True)
    nazwa = Column(String, index=True)
    opis = Column(String)
    cena_biletu = Column(Float)
    liczba_miejsc = Column(Integer)
    data_wydarzenia = Column(DateTime)
    status = Column(String, default="Aktywne")
    kategoria_id = Column(Integer, ForeignKey("kategorie.id"))
    lokalizacja_id = Column(Integer, ForeignKey("lokalizacje.id"))

    kategoria_rel = relationship("Kategoria")
    lokalizacja_rel = relationship("Lokalizacja")

# 6. TABELA REZERWACJI
class Rezerwacja(Baza):
    __tablename__ = "rezerwacje"
    id = Column(Integer, primary_key=True)
    uzytkownik_id = Column(Integer, ForeignKey("uzytkownicy.id"))
    wydarzenie_id = Column(Integer, ForeignKey("wydarzenia.id"))
    numer_miejsca = Column(Integer)
    status_platnosci = Column(String, default="Oczekuje")

# 7. TABELA LOGÓW (Wymóg bezpieczeństwa/danetyki)
class LogSystemowy(Baza):
    __tablename__ = "logi_systemowe"
    id = Column(Integer, primary_key=True)
    tresc_operacji = Column(String)
    data_logu = Column(DateTime, default=datetime.datetime.utcnow)