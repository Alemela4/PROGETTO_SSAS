"""
---------------------------------------------------------------------------------
Questo script Python automatizza la creazione della struttura di cartelle e file
per un progetto di gestione studenti con funzionalità di machine learning e GUI.

Crea la seguente struttura:
- Cartelle principali: data/, tests/, docs/
- File Python per i moduli principali (student, grade, database, ML, GUI, etc.)
- File di configurazione e documentazione
- File CSV di esempio per dati studenti e dataset ML
---------------------------------------------------------------------------------
"""

import os

def create_structure():
    """
    Funzione principale che crea l'intera struttura del progetto.
    Definisce cartelle e file necessari e li crea nel filesystem.
    """
    # Definizione della struttura delle cartelle
    # 'data/backup_db' è una sottocartella per i backup del database
    folders = [
        'data',           # Cartella principale per dati e file CSV
        'data/backup_db', # Sottocartella per backup del database MySQL
        'tests',          # Per test unitari e di integrazione
        'docs'            # Documentazione utente e tecnica
    ]
    
    # Definizione della struttura dei file
    # Ogni elemento rappresenta un file da creare (vuoto)
    files = [
        # File di configurazione progetto
        'requirements.txt',
        '.env.example',
        # File Python principali
        'main.py',
        'student.py',
        'grade.py',
        'register.py',
        'database.py',
        'ml_analysis.py',
        'ml_agent.py',
        'gui.py',
        'utils.py',
        # File di test
        'tests/test_student.py',
        # File di documentazione
        'docs/user_guide.md',
        # File dati di esempio
        'data/studenti.csv',
        'data/dataset_ml.csv'
    ]
    
    print("Creazione struttura progetto...")
    
    # Creazione ricorsiva delle cartelle
    # exist_ok=True evita errori se le cartelle esistono già
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"✓ Cartella creata: {folder}")
    
    # Crea file vuoti
    for file in files:
        # Crea file vuoto con encoding UTF-8 per supportare caratteri speciali
        with open(file, 'w', encoding='utf-8') as f:
            f.write('')  # File vuoto inizialmente 
        print(f"✓ File creato: {file}")
    
    # Messaggio di completamento con istruzioni per i prossimi passi
    print("\n✅ Struttura creata con successo!")
    print("\nProssimi passi:")
    print("1. Installa dipendenze: pip install -r requirements.txt")
    print("2. Copia il codice nei file .py")
    print("3. Configura il database MySQL")

# Punto di ingresso dello script
# Questa condizione assicura che create_structure() venga eseguita
# solo quando lo script viene eseguito direttamente, non quando importato
if __name__ == "__main__":
    create_structure()