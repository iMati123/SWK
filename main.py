from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import modele, schematy, baza_danych

app = FastAPI(title="System Wydarzeń Kulturalnych")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def pobierz_db():
    db = baza_danych.SesjaLokalna()
    try:
        yield db
    finally:
        db.close()


# --- UŻYTKOWNICY ---
@app.post("/rejestracja", response_model=schematy.Uzytkownik)
def rejestracja(uzytkownik: schematy.UzytkownikTworzenie, db: Session = Depends(pobierz_db)):
    istnieje = db.query(modele.Uzytkownik).filter(modele.Uzytkownik.email == uzytkownik.email).first()
    if istnieje:
        raise HTTPException(status_code=400, detail="Email zajęty")

    nowy_uzytkownik = modele.Uzytkownik(
        email=uzytkownik.email,
        haslo=uzytkownik.haslo,
        rola_id=1  # To ID musi istnieć w Twojej tabeli 'role' (i istnieje!)
    )
    db.add(nowy_uzytkownik)
    db.commit()
    db.refresh(nowy_uzytkownik)
    return nowy_uzytkownik


@app.post("/logowanie")
def logowanie(uzytkownik: schematy.UzytkownikTworzenie, db: Session = Depends(pobierz_db)):
    db_user = db.query(modele.Uzytkownik).filter(modele.Uzytkownik.email == uzytkownik.email).first()
    if not db_user or db_user.haslo != uzytkownik.haslo:
        raise HTTPException(status_code=400, detail="Błędny email lub hasło")

    return {"status": "zalogowano", "rola_id": db_user.rola_id, "email": db_user.email}

# --- WYDARZENIA ---
@app.get("/wydarzenia", response_model=List[schematy.Wydarzenie])
def pobierz_wydarzenia(db: Session = Depends(pobierz_db)):
    return db.query(modele.WydarzenieKulturalne).all()


@app.post("/wydarzenia", response_model=schematy.Wydarzenie)
def dodaj_wydarzenie(wydarzenie: schematy.WydarzenieTworzenie, db: Session = Depends(pobierz_db)):
    # 1. Szukamy/Tworzymy kategorię
    db_kat = db.query(modele.Kategoria).filter(modele.Kategoria.nazwa == wydarzenie.kategoria).first()
    if not db_kat:
        db_kat = modele.Kategoria(nazwa=wydarzenie.kategoria)
        db.add(db_kat);
        db.commit();
        db.refresh(db_kat)

    # 2. Szukamy/Tworzymy lokalizację
    db_lok = db.query(modele.Lokalizacja).filter(modele.Lokalizacja.nazwa == wydarzenie.miejsce).first()
    if not db_lok:
        db_lok = modele.Lokalizacja(nazwa=wydarzenie.miejsce, miasto="Nieokreślone")
        db.add(db_lok);
        db.commit();
        db.refresh(db_lok)

    # 3. Tworzymy wydarzenie (Tylko te pola, które są w modelu bazy!)
    nowy = modele.WydarzenieKulturalne(
        nazwa=wydarzenie.nazwa,
        opis=wydarzenie.opis,
        cena_biletu=wydarzenie.cena_biletu,
        liczba_miejsc=wydarzenie.liczba_miejsc,
        data_wydarzenia=wydarzenie.data_wydarzenia,
        status="Aktywne",
        kategoria_id=db_kat.id,
        lokalizacja_id=db_lok.id
    )

    db.add(nowy)
    db.commit()
    db.refresh(nowy)
    return nowy

@app.put("/wydarzenia/{wydarzenie_id}")
def edytuj_wydarzenie(wydarzenie_id: int, dane: schematy.WydarzenieTworzenie, db: Session = Depends(pobierz_db)):
    db_wydarzenie = db.query(modele.WydarzenieKulturalne).filter(
        modele.WydarzenieKulturalne.id == wydarzenie_id).first()
    if not db_wydarzenie: raise HTTPException(status_code=404, detail="Nie znaleziono")
    for klucz, wartosc in dane.model_dump().items():
        setattr(db_wydarzenie, klucz, wartosc)
    db.commit()
    return {"wiadomosc": "Zaktualizowano"}


@app.delete("/wydarzenia/{wydarzenie_id}")
def odwolaj_wydarzenie(wydarzenie_id: int, db: Session = Depends(pobierz_db)):
    db_wydarzenie = db.query(modele.WydarzenieKulturalne).filter(
        modele.WydarzenieKulturalne.id == wydarzenie_id).first()
    db_wydarzenie.status = "Odwołane"
    db.commit()
    return {"wiadomosc": "Wydarzenie zostało odwołane"}


# --- REZERWACJE ---

@app.post("/rezerwuj/{wydarzenie_id}/{miejsce}")
def zarezerwuj_miejsce(wydarzenie_id: int, miejsce: int, email: str, db: Session = Depends(pobierz_db)):
    uzytkownik = db.query(modele.Uzytkownik).filter(modele.Uzytkownik.email == email).first()

    zajete = db.query(modele.Rezerwacja).filter(
        modele.Rezerwacja.wydarzenie_id == wydarzenie_id,
        modele.Rezerwacja.numer_miejsca == miejsce
    ).first()

    if zajete:
        raise HTTPException(status_code=400, detail="Miejsce jest już zajęte!")

    nowa_rezerwacja = modele.Rezerwacja(
        uzytkownik_id=uzytkownik.id,
        wydarzenie_id=wydarzenie_id,
        numer_miejsca=miejsce,
        status_platnosci="Oczekuje"
    )
    db.add(nowa_rezerwacja)
    db.commit()
    db.refresh(nowa_rezerwacja)
    return {"status": "Zarezerwowano", "rezerwacja_id": nowa_rezerwacja.id}


# --- NOWY ENDPOINT: POBIERANIE REZERWACJI UŻYTKOWNIKA ---
@app.get("/rezerwacje/{email}", response_model=List[schematy.Rezerwacja])
def pobierz_moje_rezerwacje(email: str, db: Session = Depends(pobierz_db)):
    uzytkownik = db.query(modele.Uzytkownik).filter(modele.Uzytkownik.email == email).first()
    if not uzytkownik:
        raise HTTPException(status_code=404, detail="Użytkownik nie istnieje")
    return db.query(modele.Rezerwacja).filter(modele.Rezerwacja.uzytkownik_id == uzytkownik.id).all()


# SYMULACJA PAYU
@app.post("/rezerwacje/{rezerwacja_id}/zaplac")
def oplac_rezerwacje(rezerwacja_id: int, db: Session = Depends(pobierz_db)):
    rezerwacja = db.query(modele.Rezerwacja).filter(modele.Rezerwacja.id == rezerwacja_id).first()
    if not rezerwacja:
        raise HTTPException(status_code=404, detail="Nie ma takiej rezerwacji")
    rezerwacja.status_platnosci = "Oplacona"
    db.commit()
    return {"status": "Sukces"}


# ZMIANA HASŁA
@app.put("/uzytkownik/zmien-haslo")
def zmien_haslo(email: str, nowe_haslo: str, db: Session = Depends(pobierz_db)):
    user = db.query(modele.Uzytkownik).filter(modele.Uzytkownik.email == email).first()
    user.haslo = nowe_haslo
    db.commit()
    return {"wiadomosc": "Hasło zostało zmienione"}


# USUWANIE KONTA
@app.delete("/uzytkownik/{email}")
def usun_konto(email: str, db: Session = Depends(pobierz_db)):
    user = db.query(modele.Uzytkownik).filter(modele.Uzytkownik.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Użytkownik nie istnieje")

    # Najpierw usuwamy rezerwacje tego użytkownika (spójność bazy)
    db.query(modele.Rezerwacja).filter(modele.Rezerwacja.uzytkownik_id == user.id).delete()

    # Potem usuwamy samego użytkownika
    db.delete(user)
    db.commit()
    return {"wiadomosc": "Konto zostało usunięte"}


# ANALIZA DANYCH
@app.get("/statystyki")
def pobierz_statystyki(db: Session = Depends(pobierz_db)):
    total_wydarzen = db.query(modele.WydarzenieKulturalne).count()
    total_rezerwacji = db.query(modele.Rezerwacja).count()
    oplacone = db.query(modele.Rezerwacja).filter(modele.Rezerwacja.status_platnosci == "Oplacona").count()

    return {
        "liczba_wydarzen": total_wydarzen,
        "suma_rezerwacji": total_rezerwacji,
        "skutecznosc_platnosci": f"{(oplacone / total_rezerwacji) * 100 if total_rezerwacji > 0 else 0}%"
    }