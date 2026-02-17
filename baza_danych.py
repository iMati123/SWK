from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker


URL_BAZY_DANYCH = "postgresql://postgres:Tablica1324!@localhost:5432/system_wydarzen_db"

silnik = create_engine(URL_BAZY_DANYCH)
SesjaLokalna = sessionmaker(autocommit=False, autoflush=False, bind=silnik)
Baza = declarative_base()

def pobierz_sesje_bazy():
    db = SesjaLokalna()
    try:
        yield db
    finally:
        db.close()