"""
--------------------------------------------------------------------
File principale (main.py) - Punto di ingresso dell'applicazione

Questo file contiene:
1. Verifica delle dipendenze necessarie (moduli standard e esterni)
2. Configurazione del file system (creazione directory)
3. Avvio dell'interfaccia grafica basata su CustomTkinter
4. Gestione degli errori durante l'inizializzazione
--------------------------------------------------------------------
"""

import sys
import os

def main():
    """Funzione principale"""
    # Stampa intestazione dell'applicazione
    print("=" * 60)
    print("SSAS - Smart Student Analytics System")
    print("Versione 1.0.0")
    print("=" * 60)
    
    # FASE 1: Verifica dipendenze base (moduli Python standard)
    print("\n🔍 Verifica dipendenze base...")
    
    # Lista dei moduli Python standard necessari
    required_modules = ['sqlite3', 'json', 'csv', 'datetime']
    missing = [] # Lista per tracciare i moduli mancanti
    
    # Prova a importare ogni modulo per verificare la disponibilità
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module) # Aggiungi modulo alla lista se non disponibile
    
    # Se ci sono moduli mancanti, mostra errore e termina
    if missing:
        print(f"❌ Moduli mancanti: {', '.join(missing)}")
        print("\nQuesti sono moduli Python standard che dovrebbero già essere installati.")
        input("\nPremi INVIO per uscire...")
        sys.exit(1)
    
    print("✅ Dipendenze base verificate")
    
    # FASE 2: Verifica dipendenze GUI (moduli esterni)
    # Importa CustomTkinter DOPO la verifica base per una gestione degli errori più pulita
    try:
        import customtkinter as ctk
        from PIL import Image # Pillow per la gestione delle immagini
        print("✅ CustomTkinter e PIL disponibili")
    except ImportError as e:
        # Se le dipendenze GUI non sono disponibili, mostra istruzioni di installazione
        print(f"❌ Moduli GUI mancanti: {e}")
        print("\nInstalla le dipendenze con: pip install -r requirements.txt")
        input("\nPremi INVIO per uscire...")
        sys.exit(1)
    
    # FASE 3: Configurazione del file system
    print("\n📁 Configurazione file system...")
    # Crea le directory necessarie se non esistono già
    os.makedirs("data", exist_ok=True)           # Directory principale per i dati
    os.makedirs("data/backup_db", exist_ok=True) # Directory per i backup del database
    os.makedirs("logs", exist_ok=True)           # Directory per i file di log
    print("✅ Directory pronte")
    
    # FASE 4: Avvio dell'interfaccia grafica
    print("\n🚀 Avvio interfaccia grafica...")
    
    try:
        # Configura CustomTkinter
        ctk.set_appearance_mode("dark") # Colore scuro di default
        ctk.set_default_color_theme("blue") # Colore blu di default per i componenti
        
        # Importa e avvia GUI
        from gui import SSASGUI  # Importa la classe principale della GUI

        app = SSASGUI() # Crea un'istanza dell'applicazione
        app.run()       # Avvia il loop principale della GUI
        
    except Exception as e:
        # Gestione degli errori durante l'avvio della GUI
        print(f"\n❌ Errore nell'avvio dell'interfaccia: {str(e)}")
        import traceback
        traceback.print_exc() # Stampa il traceback completo per il debugging
        input("\nPremi INVIO per uscire...")
        sys.exit(1)

# Punto di ingresso standard per gli script Python
if __name__ == "__main__":
    main()