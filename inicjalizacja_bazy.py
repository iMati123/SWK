from baza_danych import silnik, Baza
import modele

def stworz_tabele():
    print("Próba połączenia z bazą danych...")
    try:
        Baza.metadata.create_all(bind=silnik)
        print("SUKCES: Tabela 'wydarzenia' została utworzona!")
    except Exception as e:
        print(f"BŁĄD: Coś poszło nie tak. Treść błędu: {e}")

if __name__ == "__main__":
    stworz_tabele()