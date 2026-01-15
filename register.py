"""
---------------------------------------------------------------------------------
REGISTRO STUDENTI

Questo file contiene la classe Registro che gestisce una collezione di studenti.
La classe fornisce funzionalità per:
- Aggiungere nuovi studenti al registro
- Cercare studenti per nome e/o cognome
- Salvare e caricare i dati da file CSV
- Generare report statistici sulle medie degli studenti

Dipendenze: student.py, grade.py, csv, json
---------------------------------------------------------------------------------
"""

import csv
import json
from student import Studente
from grade import Voto

class Registro:
    def __init__(self):
        """Inizializza un registro vuoto per gli studenti"""
        self.studenti = [] # Lista per memorizzare tutti gli studenti
    
    def aggiungi_studente(self, studente):
        """Aggiunge uno studente al registro
        Args:
            studente (Studente): Oggetto Studente da aggiungere al registro
        """
        self.studenti.append(studente)
        print(f"Studente {studente.nome} {studente.cognome} aggiunto.")
    
    def cerca_studente(self, nome="", cognome=""):
        """Cerca studenti per nome o cognome
        Args:
            nome (str): Nome o parte del nome da cercare (default: stringa vuota)
            cognome (str): Cognome o parte del cognome da cercare (default: stringa vuota)
        Returns:
            list: Lista di oggetti Studente che corrispondono ai criteri di ricerca
        """
        risultati = []
        for studente in self.studenti:
            # Cerca corrispondenze parziali (case-insensitive) per nome e cognome
            if (nome.lower() in studente.nome.lower() or not nome) and \
               (cognome.lower() in studente.cognome.lower() or not cognome):
                risultati.append(studente)
        return risultati
    
    def salva_su_csv(self, filename="data/studenti.csv"):
        """Salva tutti gli studenti su file CSV
        Args:
            filename (str): Percorso del file CSV dove salvare i dati (default: "data/studenti.csv")
        Il file CSV conterrà le seguenti colonne:
        ID, Nome, Cognome, Email, Classe, Media
        """
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                # Intestazione del file CSV
                writer.writerow(['ID', 'Nome', 'Cognome', 'Email', 'Classe', 'Media'])
                # Scrive i dati di ogni studente
                for studente in self.studenti:
                    writer.writerow([
                        studente.id_studente,
                        studente.nome,
                        studente.cognome,
                        studente.email,
                        studente.classe,
                        studente.calcola_media() # Calcola la media al momento del salvataggio
                    ])
            print(f"Dati salvati in {filename}")
        except Exception as e:
            print(f"Errore durante il salvataggio: {e}")
    
    def carica_da_csv(self, filename="data/studenti.csv"):
        """Carica studenti da file CSV
        Args:
            filename (str): Percorso del file CSV da caricare (default: "data/studenti.csv")
        Note:
            Se il file non esiste, viene stampato un messaggio informativo
        """
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file) # Legge il file come dizionario
                for row in reader:
                    # Crea un nuovo oggetto Studente per ogni riga del CSV
                    studente = Studente(
                        id_studente=row['ID'],
                        nome=row['Nome'],
                        cognome=row['Cognome'],
                        email=row['Email'],
                        classe=row['Classe']
                    )
                    self.aggiungi_studente(studente)
            print(f"Dati caricati da {filename}")
        except FileNotFoundError:
            print(f"File {filename} non trovato. Verrà creato al primo salvataggio.")
    
    def genera_report(self):
        """Genera un report statistico sugli studenti nel registro
        Returns:
            str: Report formattato con statistiche sulle medie degli studenti
                 Se non ci sono studenti, restituisce un messaggio appropriato
        """
        if not self.studenti:
            return "Nessuno studente nel registro."
        
        totali = len(self.studenti)
        medie = [s.calcola_media() for s in self.studenti] # Lista di tutte le medie
        
        # Costruisce il report con statistiche
        report = f"""
        === REPORT REGISTRO ===
        Totale studenti: {totali}
        Media generale: {sum(medie)/totali:.2f}
        Media massima: {max(medie):.2f}
        Media minima: {min(medie):.2f}
        """
        return report