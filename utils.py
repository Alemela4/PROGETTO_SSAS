"""
------------------------------------------------------------------------------------------------
Questo file contiene funzioni di utilità generiche per il sistema SSAS (Smart Student Analytics System).
Gestisce operazioni comuni come controllo dipendenze, setup directory, dialoghi utente,logging, backup e altre funzionalità di supporto.
------------------------------------------------------------------------------------------------
"""

import tkinter as tk
from tkinter import messagebox
import os
import sys
from datetime import datetime

def check_dependencies():
    """
    Verifica che tutte le dipendenze richieste siano installate.
    Returns:
        list: Lista dei moduli mancanti. Lista vuota se tutte le dipendenze sono installate.
    """
    required_modules = [
        'customtkinter', # Per interfaccia grafica moderna
        'PIL',           # Per elaborazione immagini
        'numpy',         # Per calcoli numerici
        'pandas',        # Per gestione dati tabellari
        'sklearn',       # Per machine learning
        'matplotlib',    # Per visualizzazioni grafiche
        'sqlite3'        # Per gestione database SQLite
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module) # Prova a importare il modulo
        except ImportError:
            missing_modules.append(module) # Aggiungi alla lista se mancante
    
    return missing_modules

def setup_directories():
    """
    Crea le directory necessarie per il corretto funzionamento dell'applicazione.
    Viene eseguito all'avvio per assicurarsi che la struttura delle cartelle esista.
    """
    directories = [
        "data",           # Directory principale per i dati
        "data/backup_db", # Per i backup del database
        "data/exports",   # Per i file esportati
        "data/reports",   # Per i report generati
        "logs"            # Per i file di log
    ]
    
    for directory in directories:
        # Crea la directory se non esiste (exist_ok=True evita errori se già esiste)
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Directory creata/verificata: {directory}")

def show_error_dialog(title, message):
    """
    Mostra una finestra di dialogo per errori.
    Args:
        title (str): Titolo della finestra
        message (str): Messaggio di errore da visualizzare
    """
    root = tk.Tk()
    root.withdraw() # Nasconde la finestra principale di Tkinter
    messagebox.showerror(title, message)
    root.destroy()  # Pulisce la risorsa Tkinter

def show_info_dialog(title, message):
    """
    Mostra una finestra di dialogo informativa.
    Args:
        title (str): Titolo della finestra
        message (str): Messaggio informativo da visualizzare
    """
    root = tk.Tk()
    root.withdraw()
    messagebox.showinfo(title, message)
    root.destroy()

def show_splash_screen():
    """
    Mostra una schermata iniziale (splash screen) durante il caricamento dell'applicazione.
    Returns:
        tuple: (splash_window, update_progress_function)
               - splash_window: Finestra dello splash screen
               - update_progress_function: Funzione per aggiornare la barra di progresso
    """
    import customtkinter as ctk
    
    # Crea la finestra splash, che serve come schermata di caricamento
    splash = ctk.CTk()
    splash.title("SSAS - Caricamento")
    splash.geometry("400x300")
    splash.overrideredirect(True)  # Rimuove la barra del titolo (finestra senza bordi)
    
    # Centra la finestra sullo schermo
    screen_width = splash.winfo_screenwidth()
    screen_height = splash.winfo_screenheight()
    x = (screen_width - 400) // 2
    y = (screen_height - 300) // 2
    splash.geometry(f"400x300+{x}+{y}")
    
    # Contenuto dello splash screen
    frame = ctk.CTkFrame(splash, fg_color="transparent")
    frame.pack(expand=True, fill="both", padx=40, pady=40)
    
    # Titolo applicazione
    ctk.CTkLabel(
        frame,
        text="🎓 SSAS",
        font=("Segoe UI", 32, "bold"),
        text_color="#2E86C1"
    ).pack(pady=(0, 20))
    
    # Sottotitolo
    ctk.CTkLabel(
        frame,
        text="Smart Student Analytics System",
        font=("Segoe UI", 14)
    ).pack(pady=(0, 40))
    
    # Barra di caricamento
    progress = ctk.CTkProgressBar(frame, width=300)
    progress.pack(pady=(0, 20))
    progress.set(0) # Inizializza a 0%
    
    # Etichetta di stato
    label = ctk.CTkLabel(frame, text="Inizializzazione...", font=("Segoe UI", 10))
    label.pack()

    def update_progress(value, text):
        """
        Aggiorna la barra di progresso e il testo dello stato.
        Args:
            value (float): Valore di progresso tra 0.0 e 1.0
            text (str): Testo descrittivo dello stato corrente
        """
        progress.set(value)
        label.configure(text=text)
        splash.update() # Aggiorna la finestra
    
    splash.update() # Forza l'aggiornamento iniziale della finestra
    return splash, update_progress

def log_operation(operation, details):
    """
    Registra un'operazione nel file di log.
    Args:
        operation (str): Tipo di operazione eseguita
        details (str): Dettagli dell'operazione
    """
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, "operations.log")
    
    # Scrivi l'operazione nel file di log
    with open(log_file, 'a', encoding='utf-8') as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {operation}: {details}\n")
    
    # Gestione rotazione log: mantieni solo le ultime 1000 righe
    # Mantieni il log di dimensioni ragionevoli
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if len(lines) > 1000:  # Se supera 1000 righe, tronca
            with open(log_file, 'w', encoding='utf-8') as f:
                f.writelines(lines[-1000:]) # Mantieni solo le ultime 1000 righe
    except Exception:
        # Se c'è un errore nella rotazione, continua senza interrompere
        pass

def get_app_version():
    """
    Restituisce la versione corrente dell'applicazione.
    Returns:
        str: Numero di versione
    """
    return "1.0.0"

def get_system_info():
    """
    Raccoglie informazioni sul sistema in cui è in esecuzione l'applicazione.
    Returns:
        dict: Dizionario con informazioni sul sistema
    """
    import platform
    
    return {
        'platform': platform.system(),               # Sistema operativo
        'platform_version': platform.version(),      # Versione del sistema operativo
        'python_version': platform.python_version(), # Versione di Python
        'processor': platform.processor()            # Tipo di processore
    }

def format_file_size(bytes_size):
    """
    Converte una dimensione in byte in formato leggibile (KB, MB, GB).
    Args:
        bytes_size (int): Dimensione in byte
    Returns:
        str: Dimensione formattata con unità appropriata
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} TB" # Per dimensioni molto grandi

def backup_database(db_manager, include_exports=True):
    """
    Esegue il backup del database.
    Args:
        db_manager: Oggetto gestore database
        include_exports (bool): Se True, include anche i file esportati nel backup
    Returns:
        str or None: Percorso del backup se successo, None se fallito
    """
    try:
        return db_manager.backup_database(export_files=include_exports)
    except Exception as e:
        print(f"❌ Errore nel backup: {e}")
        return None

def export_all_files(db_manager):
    """
    Esporta tutti i file dal database.
    Args:
        db_manager: Oggetto gestore database
    Returns:
        bool: True se esportazione riuscita, False altrimenti
    """
    try:
        return db_manager.auto_generate_files()
    except Exception as e:
        print(f"❌ Errore nell'esportazione: {e}")
        return False

def get_file_list(directory, extensions=None):
    """
    Restituisce la lista dei file in una directory.
    Args:
        directory (str): Percorso della directory da scandire
        extensions (list, optional): Lista di estensioni da filtrare
    Returns:
        list: Lista di nomi file nella directory
    """
    if not os.path.exists(directory):
        return [] # Directory non esistente
    
    if extensions:
        # Filtra i file per estensioni specificate
        return [f for f in os.listdir(directory) 
                if os.path.isfile(os.path.join(directory, f)) and 
                any(f.endswith(ext) for ext in extensions)]
    
    # Restituisce tutti i file senza filtro
    return [f for f in os.listdir(directory) 
            if os.path.isfile(os.path.join(directory, f))]
