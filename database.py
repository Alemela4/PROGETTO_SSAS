"""
-------------------------------------------------------------------------------
Database Manager per la gestione del registro elettronico

Questo file contiene la classe DatabaseManager che gestisce tutte le operazioni
sul database SQLite del sistema SSAS. Include:
- Creazione e gestione delle tabelle (studenti e voti)
- Operazioni CRUD sugli studenti e sui voti
- Calcolo di medie e statistiche
- Funzioni di esportazione (CSV, TXT, JSON)
- Sistema di backup automatico
- Generazione di report statistici
-------------------------------------------------------------------------------
"""

import sqlite3
import json
import os
import csv
from datetime import datetime

class DatabaseManager:
    """
    Gestore del database.
    Fornisce metodi per gestire studenti, voti, statistiche e esportazioni.
    """
    def __init__(self, db_path="data/ssas.db"):
        """
        Inizializza il gestore del database.
        Args:
            db_path (str): Percorso del file del database SQLite
        """
        self.db_path = db_path
        self.connection = None # Connessione al database
        self.cursor = None     # Esecutore delle query
    
    def connect(self):
        """
        Stabilisce la connessione al database SQLite.
        Crea la cartella data se non esiste.
        Returns:
            bool: True se la connessione ha successo, False altrimenti
        """
        try:
            # Crea la cartella data se non esiste
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            print("Connessione al database SQLite stabilita.")
            return True
        except Exception as e:
            print(f"Errore di connessione SQLite: {e}")
            return False
    
    def disconnect(self):
        """
        Chiude la connessione al database.
        """
        if self.connection:
            self.connection.close()
            print("Connessione al database chiusa.")
    
    def setup_database(self):
        """
        Crea le tabelle del database se non esistono.
        Inserisce dati di esempio per test iniziali.
        """
        try:
            # Tabella studenti - contiene le informazioni degli studenti
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS studenti (
                    id_studente INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    cognome TEXT NOT NULL,
                    email TEXT,
                    classe TEXT,
                    data_inserimento TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabella voti - contiene i voti associati agli studenti
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS voti (
                    id_voto INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_studente INTEGER,
                    materia TEXT,
                    voto REAL CHECK (voto >= 0 AND voto <= 10),
                    data_voto DATE DEFAULT (CURRENT_DATE),
                    FOREIGN KEY (id_studente) REFERENCES studenti(id_studente) ON DELETE CASCADE
                )
            """)
            
            self.connection.commit()
            print("Database SQLite e tabelle creati con successo.")
            
            # Inserisci alcuni dati di esempio per test
            self._insert_sample_data()
            
        except Exception as e:
            print(f"Errore nella creazione del database: {e}")
    
    def _insert_sample_data(self):
        """
        Inserisce dati di esempio nel database.
        Utilizzato solo quando il database è vuoto.
        """
        # Controlla se ci sono già studenti
        self.cursor.execute("SELECT COUNT(*) FROM studenti")
        count = self.cursor.fetchone()[0]
        
        if count == 0:
            print("Inserimento dati di esempio...")
            
            # Inserisci studenti di esempio
            studenti = [
                ('Mario', 'Rossi', 'mario.rossi@scuola.it', '5A'),
                ('Luigi', 'Verdi', 'luigi.verdi@scuola.it', '5A'),
                ('Giulia', 'Bianchi', 'giulia.bianchi@scuola.it', '5B'),
                ('Anna', 'Neri', 'anna.neri@scuola.it', '5B')
            ]
            
            self.cursor.executemany(
                "INSERT INTO studenti (nome, cognome, email, classe) VALUES (?, ?, ?, ?)",
                studenti
            )
            
            # Inserisci voti di esempio per gli studenti
            voti = [
                (1, 'Matematica', 7.5, '2024-01-15'),
                (1, 'Italiano', 8.0, '2024-01-16'),
                (2, 'Matematica', 6.5, '2024-01-15'),
                (2, 'Italiano', 7.0, '2024-01-16'),
                (3, 'Matematica', 9.0, '2024-01-15'),
                (3, 'Italiano', 8.5, '2024-01-16'),
                (4, 'Matematica', 5.5, '2024-01-15'),
                (4, 'Italiano', 6.0, '2024-01-16')
            ]
            
            self.cursor.executemany(
                "INSERT INTO voti (id_studente, materia, voto, data_voto) VALUES (?, ?, ?, ?)",
                voti
            )
            
            self.connection.commit()
            print(f"Inseriti {len(studenti)} studenti e {len(voti)} voti di esempio.")
    
    def aggiungi_studente(self, studente):
        """
        Inserisce uno studente nel database.
        Args:
            studente: Oggetto studente con attributi (nome, cognome, email, classe) 
        Returns:
            int/None: ID dello studente inserito o None in caso di errore
        """
        query = """
            INSERT INTO studenti (nome, cognome, email, classe)
            VALUES (?, ?, ?, ?)
        """
        values = (studente.nome, studente.cognome, studente.email, studente.classe)
        
        try:
            self.cursor.execute(query, values) 
            self.connection.commit()
            studente.id_studente = self.cursor.lastrowid
            print(f"Studente inserito con ID: {studente.id_studente}")
            return studente.id_studente
        except Exception as e:
            print(f"Errore nell'inserimento: {e}")
            return None
    
    def get_studenti(self):
        """
        Recupera tutti gli studenti dal database.
        Returns:
            list: Lista di tuple contenenti i dati degli studenti
        """
        query = "SELECT * FROM studenti ORDER BY cognome, nome"
        self.cursor.execute(query)
        return self.cursor.fetchall() 
    
    def get_studente_by_id(self, id_studente):
        """
        Recupera uno studente specifico per ID.
        Args:
            id_studente (int): ID dello studente da recuperare 
        Returns:
            tuple/None: Dati dello studente o None se non trovato
        """
        query = "SELECT * FROM studenti WHERE id_studente = ?"
        self.cursor.execute(query, (id_studente,)) 
        return self.cursor.fetchone() 
    
    def aggiungi_voto(self, voto):
        """
        Inserisce un voto nel database.
        Args:
            voto: Oggetto voto con attributi (id_studente, materia, voto, data) 
        Returns:
            bool: True se l'inserimento ha successo, False altrimenti
        """
        query = """
            INSERT INTO voti (id_studente, materia, voto, data_voto)
            VALUES (?, ?, ?, ?)
        """
        values = (voto.id_studente, voto.materia, voto.voto, voto.data)
        
        try:
            self.cursor.execute(query, values)
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Errore nell'inserimento del voto: {e}")
            return False
    
    def get_voti_studente(self, id_studente):
        """
        Recupera tutti i voti di uno studente.
        Args:
            id_studente (int): ID dello studente
        Returns:
            list: Lista di voti dello studente
        """
        query = """
            SELECT * FROM voti 
            WHERE id_studente = ? 
            ORDER BY data_voto DESC
        """
        self.cursor.execute(query, (id_studente,))
        return self.cursor.fetchall()
    
    def get_media_studente(self, id_studente):
        """
        Calcola la media dei voti di uno studente.
        Args:
            id_studente (int): ID dello studente 
        Returns:
            float: Media dei voti o 0.0 se nessun voto
        """
        query = "SELECT AVG(voto) FROM voti WHERE id_studente = ?"
        self.cursor.execute(query, (id_studente,))
        result = self.cursor.fetchone()[0]
        return result if result else 0.0
    
    def get_statistiche_classe(self, classe):
        """
        Ottiene statistiche per una classe specifica.
        Args:
            classe (str): Nome della classe (es. '5A')  
        Returns:
            dict/None: Dizionario con statistiche o None se classe vuota
        """
        # Ottieni studenti della classe
        query = "SELECT id_studente FROM studenti WHERE classe = ?"
        self.cursor.execute(query, (classe,))
        studenti_ids = [row[0] for row in self.cursor.fetchall()]
        
        if not studenti_ids:
            return None
        
        # Calcola medie degli studenti
        medie = []
        for studente_id in studenti_ids:
            media = self.get_media_studente(studente_id)
            medie.append(media)
        
        # Ritorna le statistiche 
        return {
            'numero_studenti': len(studenti_ids),
            'media_classe': sum(medie) / len(medie) if medie else 0,
            'media_massima': max(medie) if medie else 0,
            'media_minima': min(medie) if medie else 0
        }
    
    def export_studenti_to_csv(self, filename="data/studenti.csv"):
        """
        Esporta tutti gli studenti in formato CSV.
        Args:
            filename (str): Percorso del file CSV da creare 
        Returns:
            bool: True se l'esportazione ha successo, False altrimenti
        """
        try:
            studenti = self.get_studenti()
            
            if not studenti:
                print("Nessuno studente da esportare")
                return False
            
            # Assicurati che la cartella esista
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Esegui l'esportazione
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['ID', 'Nome', 'Cognome', 'Email', 'Classe', 'Media_Voti', 'Data_Inserimento'])
                
                for studente in studenti:
                    # Calcola la media voti
                    media = self.get_media_studente(studente[0])
                    
                    writer.writerow([
                        studente[0],  # ID
                        studente[1],  # Nome
                        studente[2],  # Cognome
                        studente[3],  # Email
                        studente[4],  # Classe
                        f"{media:.2f}" if media else "0.00",  # Media formattata
                        studente[5] if len(studente) > 5 else ""  # Data inserimento
                    ])
            
            print(f"✅ Esportati {len(studenti)} studenti in {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Errore nell'esportazione CSV: {e}")
            return False
    
    def export_studenti_to_txt(self, filename="data/studenti.txt"):
        """
        Esporta tutti gli studenti in formato testo leggibile.
        Include statistiche e commenti per ogni studente.
        Args:
            filename (str): Percorso del file TXT da creare   
        Returns:
            bool: True se l'esportazione ha successo, False altrimenti
        """
        try:
            studenti = self.get_studenti()
            
            if not studenti:
                content = "Nessuno studente registrato nel database.\n"
            else:
                # Intestazione del report
                content = f"{'='*60}\n"
                content += f"ELENCO STUDENTI - SSAS Sistema\n"
                content += f"{'='*60}\n"
                content += f"Data generazione: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                content += f"Totale studenti: {len(studenti)}\n"
                content += f"{'-'*60}\n\n"
                
                # Dettagli per ogni studente
                for studente in studenti:
                    # Recupera voti e calcola media
                    voti = self.get_voti_studente(studente[0])
                    media = self.get_media_studente(studente[0])
                    
                    # Prepara lista voti recenti
                    if voti:
                        voti_list = [f"{v[2]}: {v[3]:.1f} ({v[4]})" for v in voti[:5]]
                        voti_count = len(voti)
                    else:
                        voti_list = ["Nessun voto registrato"]
                        voti_count = 0
                    
                    # Sezione dati studente
                    content += f"👤 {studente[1]} {studente[2]}\n"
                    content += f"   📋 ID: {studente[0]}\n"
                    content += f"   📧 Email: {studente[3] if studente[3] else 'Non specificata'}\n"
                    content += f"   🏫 Classe: {studente[4]}\n"
                    content += f"   📊 Media: {media:.2f}\n"
                    content += f"   📝 Voti registrati: {voti_count}\n"
                    
                    # Mostra ultimi voti, se presenti
                    if voti_count > 0:
                        content += f"   🎯 Ultimi voti: {', '.join(voti_list)}\n"
                    
                    # Suggerimento basato sulla media
                    if media >= 8:
                        content += "   💡 OTTIMO: Continua così!\n"
                    elif media >= 6:
                        content += "   📚 BUONO: Puoi ancora migliorare!\n"
                    elif media > 0:
                        content += "   ⚠️  ATTENZIONE: Richiesto recupero!\n"
                    else:
                        content += "   📋 Nessun voto registrato\n"
                    
                    content += f"{'-'*40}\n"
                
                # Statistiche finali
                medie = []
                classi = {}
                for studente in studenti:
                    media = self.get_media_studente(studente[0])
                    if media:
                        medie.append(media)
                    
                    # Aggiorna per classe
                    classe = studente[4]
                    if classe not in classi:
                        classi[classe] = 0
                    classi[classe] += 1
                
                if medie:
                    content += f"\n{'='*60}\n"
                    content += f"📊 STATISTICHE RIEPILOGATIVE\n"
                    content += f"{'='*60}\n"
                    content += f"   Media generale: {sum(medie)/len(medie):.2f}\n"
                    content += f"   Media più alta: {max(medie):.2f}\n"
                    content += f"   Media più bassa: {min(medie):.2f}\n\n"
                    
                    content += f"🏫 DISTRIBUZIONE PER CLASSE:\n"
                    for classe, count in sorted(classi.items()):
                        content += f"   • {classe}: {count} studenti\n"
            
            # Scrivi il file
            with open(filename, 'w', encoding='utf-8') as file:
                file.write(content)
            
            print(f"✅ File testo generato: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Errore nella generazione file testo: {e}")
            return False
    
    def export_voti_to_csv(self, filename="data/voti.csv"):
        """
        Esporta tutti i voti in formato CSV.
        Include informazioni sugli studenti associati.
        Args:
            filename (str): Percorso del file CSV da creare
        Returns:
            bool: True se l'esportazione ha successo, False altrimenti
        """
        try:
            # Ottieni tutti i voti con informazioni studente
            query = """
                SELECT v.*, s.nome, s.cognome, s.classe
                FROM voti v
                JOIN studenti s ON v.id_studente = s.id_studente
                ORDER BY v.data_voto DESC
            """
            self.cursor.execute(query)
            voti = self.cursor.fetchall()
            
            if not voti:
                print("Nessun voto da esportare")
                return False
            
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['ID_Voto', 'ID_Studente', 'Studente', 'Classe', 'Materia', 'Voto', 'Data', 'Sufficiente'])
                
                for voto in voti:
                    sufficiente = "SI" if voto[3] >= 6.0 else "NO"
                    writer.writerow([
                        voto[0],  # ID voto
                        voto[1],  # ID studente
                        f"{voto[5]} {voto[6]}",  # Nome Cognome
                        voto[7],  # Classe
                        voto[2],  # Materia
                        f"{voto[3]:.2f}",  # Voto formattato
                        voto[4],  # Data
                        sufficiente  # Indica se sufficiente
                    ])
            
            print(f"✅ Esportati {len(voti)} voti in {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Errore nell'esportazione voti CSV: {e}")
            return False
    
    def auto_generate_files(self):
        """
        Genera automaticamente tutti i file di esportazione.
        Utile per report periodici o backup.
        Returns:
            bool: True se tutti i file principali sono generati con successo
        """
        print("\n" + "="*60)
        print("🔄 GENERAZIONE AUTOMATICA FILE")
        print("="*60)
        
        # Crea la cartella se non esiste
        os.makedirs("data", exist_ok=True)
        
        # Genera tutti i tipi di esportazione
        success_csv = self.export_studenti_to_csv()
        success_txt = self.export_studenti_to_txt()
        success_voti_csv = self.export_voti_to_csv()
        
        # Genera anche un report JSON
        success_json = self.export_studenti_to_json("data/studenti.json")
        
        # Riepilogo dei file generati
        print("\n📁 RIEPILOGO FILE GENERATI:")
        print(f"   • studenti.csv: {'✅' if success_csv else '❌'}")
        print(f"   • studenti.txt: {'✅' if success_txt else '❌'}")
        print(f"   • voti.csv: {'✅' if success_voti_csv else '❌'}")
        print(f"   • studenti.json: {'✅' if success_json else '❌'}")
        print("="*60)
        
        return all([success_csv, success_txt])
    
    def export_studenti_to_json(self, filename="data/studenti.json"):
        """
        Esporta studenti in formato JSON strutturato.
        Args:
            filename (str): Percorso del file JSON da creare
        Returns:
            bool: True se l'esportazione ha successo, False altrimenti
        """
        try:
            studenti = self.get_studenti()
            
            studenti_data = []
            for studente in studenti:
                # Recupera i voti dello studente
                voti = self.get_voti_studente(studente[0])
                voti_data = []
                if voti:
                    for voto in voti:
                        voti_data.append({
                            'materia': voto[2],
                            'voto': float(voto[3]),
                            'data': voto[4],
                            'sufficiente': voto[3] >= 6.0
                        })
                
                # Calcola media
                media = self.get_media_studente(studente[0])
                
                # Struttura dati per file JSON
                studenti_data.append({
                    'id': studente[0],
                    'nome': studente[1],
                    'cognome': studente[2],
                    'email': studente[3],
                    'classe': studente[4],
                    'data_inserimento': studente[5] if len(studente) > 5 else None,
                    'media': float(media) if media else 0.0,
                    'numero_voti': len(voti),
                    'voti': voti_data # Lista dettagliata dei voti
                })
            
            # Salva in formato JSON con indentazione
            with open(filename, 'w', encoding='utf-8') as file:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'totale_studenti': len(studenti_data),
                    'studenti': studenti_data
                }, file, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"❌ Errore nella generazione JSON: {e}")
            return False
    
    def backup_database(self, backup_dir="data/backup_db", export_files=True):
        """
        Crea un backup completo del database.
        Opzionalmente esporta anche i file di dati.
        Args:
            backup_dir (str): Directory dove salvare i backup
            export_files (bool): Se True, genera anche file di esportazione 
        Returns:
            str/None: Percorso del file di backup o None in caso di errore
        """
        try:
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # Timestamp per nome file univoco
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Crea backup del database
            backup_file = os.path.join(backup_dir, f"backup_{timestamp}.db")
            
            # Copia il file del database
            import shutil
            shutil.copy2(self.db_path, backup_file)
            
            # Se richiesto, esporta anche i file
            if export_files:
                export_dir = os.path.join(backup_dir, f"export_{timestamp}")
                os.makedirs(export_dir, exist_ok=True)
                
                # Genera file di esportazione
                print("🔄 Generazione file di esportazione automatica...")
                
                # Esporta studenti.csv
                csv_file = os.path.join(export_dir, "studenti.csv")
                success_csv = self.export_studenti_to_csv(filename=csv_file)
                
                # Esporta studenti.txt
                txt_file = os.path.join(export_dir, "studenti.txt")
                success_txt = self.export_studenti_to_txt(filename=txt_file)
                
                # Esporta voti.csv
                voti_file = os.path.join(export_dir, "voti.csv")
                success_voti = self.export_voti_to_csv(filename=voti_file)
                
                # Esporta JSON
                json_file = os.path.join(export_dir, "studenti.json")
                success_json = self.export_studenti_to_json(filename=json_file)
                
                print(f"📁 File di esportazione salvati in: {export_dir}")
            
            print(f"✅ Backup creato: {backup_file}")
            return backup_file
            
        except Exception as e:
            print(f"❌ Errore nel backup: {e}")
            return None
    
    def get_database_stats(self):
        """
        Ottiene statistiche dettagliate sul database.
        Returns:
            dict: Dizionario con varie statistiche del database
        """
        try:
            # Conta studenti totali
            self.cursor.execute("SELECT COUNT(*) FROM studenti")
            studenti_count = self.cursor.fetchone()[0]
            
            # Conta voti totali
            self.cursor.execute("SELECT COUNT(*) FROM voti")
            voti_count = self.cursor.fetchone()[0]
            
            # Media generale dei voti
            self.cursor.execute("SELECT AVG(voto) FROM voti")
            media_generale = self.cursor.fetchone()[0]
            
            # Elenco classi distinte
            self.cursor.execute("SELECT DISTINCT classe FROM studenti WHERE classe IS NOT NULL")
            classi = [row[0] for row in self.cursor.fetchall()]
            
            # Elenco materie distinte
            self.cursor.execute("SELECT DISTINCT materia FROM voti WHERE materia IS NOT NULL")
            materie = [row[0] for row in self.cursor.fetchall()]
            
            # Ritorna le statistiche
            return {
                'studenti': studenti_count,
                'voti': voti_count,
                'media_generale': round(media_generale, 2) if media_generale else 0,
                'classi': classi,
                'materie': materie,
                'ultimo_backup': self.get_last_backup_date() # Data dell'ultimo backup
            }
            
        except Exception as e:
            print(f"Errore nelle statistiche database: {e}")
            return {}
    
    def get_last_backup_date(self):
        """
        Ottiene la data dell'ultimo backup effettuato.
        Returns:
            datetime/None: Data dell'ultimo backup o None se non ci sono backup
        """
        backup_dir = "data/backup_db"
        if not os.path.exists(backup_dir):
            return None
        
        # Cerca tutti i file di backup
        backups = [f for f in os.listdir(backup_dir) if f.endswith('.db')]
        if not backups:
            return None
        
        # Ordina per data (dal più recente)
        backups.sort(reverse=True)
        latest = backups[0]
        
        # Estrai la data dal nome del file
        try:
            # Formato: backup_YYYYMMDD_HHMMSS.db
            date_str = latest.replace('backup_', '').replace('.db', '')
            return datetime.strptime(date_str, "%Y%m%d_%H%M%S")
        except:
            return None
