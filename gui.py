"""
------------------------------------------------------------------------------
GUI principale dell'applicazione

Questo file contiene l'interfaccia grafica completa del sistema SSAS,
creata con CustomTkinter per un look moderno. Gestisce tutte le funzionalità
del sistema attraverso un'interfaccia intuitiva e responsive.

Caratteristiche principali:
1. Gestione studenti (CRUD completo)
2. Gestione voti (inserimento, visualizzazione)
3. Analisi Machine Learning (classificazione, clustering)
4. Suggerimenti intelligenti per studenti e classi
5. Statistiche e reportistica
6. Sistema di backup e ripristino
7. Esportazione dati in vari formati (CSV, TXT, JSON)

Componenti utilizzati:
- CustomTkinter: interfaccia moderna
- SQLite: database locale
- Scikit-learn: algoritmi ML
- Pillow: gestione immagini (se necessario)
------------------------------------------------------------------------------
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import customtkinter as ctk
from PIL import Image, ImageTk
import sys
import os
from datetime import datetime

# Aggiungi il percorso corrente per importare i moduli personalizzati
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from student import Studente
from grade import Voto
from database import DatabaseManager
from ml_agent import ConsigliatoreScolastico
from ml_analysis import MLProcessor
from utils import log_operation

# Configurazione tema CustomTkinter
ctk.set_appearance_mode("dark")      # Modalità scura 
ctk.set_default_color_theme("blue")  # Tema blu per l'interfaccia

class SSASGUI:
    """
    Classe principale dell'interfaccia grafica SSAS.
    Gestisce tutta l'interfaccia utente e coordina le diverse componenti.
    """
    def __init__(self):
        """
        Inizializza l'applicazione GUI.
        Crea la finestra principale, inizializza i componenti e avvia l'interfaccia.
        """
        # Crea la finestra principale
        self.root = ctk.CTk()
        self.root.title("SSAS - Smart Student Analytics System")
        self.root.geometry("1200x700") # Dimensioni iniziali
        self.root.minsize(1000, 600)   # Dimensioni minime
        
        # Inizializza il gestore del database
        self.db = DatabaseManager()
        self.db.connect()        # Connetti al database
        self.db.setup_database() # Crea tabelle se non esistono
        
        # Inizializza ML Agent
        self.ml_agent = ConsigliatoreScolastico(self.db) # Agente per suggerimenti
        self.ml_processor = MLProcessor()                # Processore per analisi ML
        
        # Variabili di stato per l'interfaccia
        self.current_student_id = None # ID dello studente attualmente selezionato
        
        # Configura lo stile grafico
        self.setup_styles()
        
        # Crea l'interfaccia
        self.create_widgets()
        
        # Carica dati iniziali
        self.load_students()
        
    def setup_styles(self):
        """
        Configura i font e i colori per l'interfaccia.
        Definisce uno stile coerente per tutta l'applicazione.
        """
        # Configurazione font
        self.font_title = ("Segoe UI", 20, "bold")  # Titoli principali
        self.font_header = ("Segoe UI", 14, "bold") # Intestazioni sezioni
        self.font_normal = ("Segoe UI", 11)         # Testo normale
        self.font_small = ("Segoe UI", 10)          # Testo piccolo, note
        
        # Colori personalizzati
        self.color_primary = "#2E86C1"
        self.color_secondary = "#17A589"
        self.color_success = "#28B463"
        self.color_warning = "#F39C12"
        self.color_danger = "#E74C3C"
        self.color_light = "#ECF0F1"
        self.color_dark = "#2C3E50"
        
    def create_widgets(self):
        """
        Crea tutti i widget dell'interfaccia.
        Organizza la struttura principale dell'applicazione.
        """
        # Frame principale con layout grid
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crea i componenti principali
        self.create_sidebar()       # Barra laterale di navigazione
        self.create_main_content()  # Area contenuto centrale
        self.create_status_bar()    # Barra di stato inferiore
        
    def create_sidebar(self):
        """
        Crea la barra laterale di navigazione.
        Contiene i pulsanti per accedere alle diverse sezioni dell'app.
        """
        sidebar = ctk.CTkFrame(self.main_frame, width=250, corner_radius=10)
        sidebar.pack(side="left", fill="y", padx=(0, 10), pady=10)
        sidebar.pack_propagate(False) # Mantiene la larghezza fissa
        
        # Titolo della barra laterale
        title_label = ctk.CTkLabel(
            sidebar, 
            text="📊 SSAS", 
            font=self.font_title,
            text_color=self.color_primary
        )
        title_label.pack(pady=(20, 10))
        
        # Frame per i pulsanti di navigazione
        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", padx=10, pady=10)
        
        # Definizione dei pulsanti di navigazione
        buttons = [
            ("👤 Studenti", self.show_students),        # Gestione studenti
            ("📊 Voti", self.show_grades),              # Gestione voti
            ("🤖 Analisi ML", self.show_ml_analysis),   # Analisi machine learning
            ("💡 Suggerimenti", self.show_suggestions), # Suggerimenti intelligenti
            ("📈 Statistiche", self.show_statistics),   # Statistiche e report
            ("🔄 Backup", self.show_backup),            # Backup e ripristino
            ("⚙️ Impostazioni", self.show_settings)     # Impostazioni sistema
        ]
        
        # Crea i pulsanti
        for text, command in buttons:
            btn = ctk.CTkButton(
                nav_frame,
                text=text,
                command=command,
                font=self.font_normal,
                height=40,
                fg_color="transparent",
                hover_color=self.color_primary,
                anchor="w" # Allinea testo a sinistra
            )
            btn.pack(fill="x", pady=2)
        
        # Separatore visivo
        separator = ctk.CTkFrame(sidebar, height=2, fg_color=self.color_light)
        separator.pack(fill="x", pady=20, padx=10)
        
        # Info sistema
        info_label = ctk.CTkLabel(
            sidebar,
            text="Sistema Attivo\nDatabase: SQLite",
            font=self.font_small,
            text_color=self.color_light
        )
        info_label.pack(pady=10)
        
    def create_main_content(self):
        """
        Crea l'area principale del contenuto.
        Utilizza un notebook per gestire schede multiple.
        """
        self.content_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.content_frame.pack(side="right", fill="both", expand=True, pady=10)
        
        # Notebook (schede a tab) per organizzare le diverse funzionalità
        self.notebook = ttk.Notebook(self.content_frame)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Crea le schede principali
        self.tab_students = ctk.CTkFrame(self.notebook)     # Scheda studenti
        self.tab_grades = ctk.CTkFrame(self.notebook)       # Scheda voti
        self.tab_ml = ctk.CTkFrame(self.notebook)           # Scheda machine learning
        self.tab_suggestions = ctk.CTkFrame(self.notebook)  # Scheda suggerimenti
        self.tab_stats = ctk.CTkFrame(self.notebook)        # Scheda statistiche
        self.tab_backup = ctk.CTkFrame(self.notebook)       # Scheda backup
        
        # Aggiungi le schede al notebook
        self.notebook.add(self.tab_students, text="👤 Studenti")
        self.notebook.add(self.tab_grades, text="📊 Voti")
        self.notebook.add(self.tab_ml, text="🤖 ML")
        self.notebook.add(self.tab_suggestions, text="💡 Suggerimenti")
        self.notebook.add(self.tab_stats, text="📈 Statistiche")
        self.notebook.add(self.tab_backup, text="🔄 Backup")
        
        # Popola ciascuna scheda con i widget necessari
        self.create_students_tab()
        self.create_grades_tab()
        self.create_ml_tab()
        self.create_suggestions_tab()
        self.create_stats_tab()
        self.create_backup_tab()
        
    def create_students_tab(self):
        """
        Crea la scheda per la gestione degli studenti.
        Permette di aggiungere, cercare e visualizzare studenti.
        """
        # Frame superiore per l'inserimento di nuovi studenti
        input_frame = ctk.CTkFrame(self.tab_students)
        input_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(input_frame, text="Nuovo Studente", font=self.font_header).pack(anchor="w", pady=5)
        
        # Form per i dati del nuovo studente
        form_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        form_frame.pack(fill="x", pady=10)
        
        # Nome
        row1 = ctk.CTkFrame(form_frame, fg_color="transparent")
        row1.pack(fill="x", pady=5)
        ctk.CTkLabel(row1, text="Nome:", width=100).pack(side="left")
        self.entry_nome = ctk.CTkEntry(row1, width=200)
        self.entry_nome.pack(side="left", padx=5)
        
        # Cognome
        row2 = ctk.CTkFrame(form_frame, fg_color="transparent")
        row2.pack(fill="x", pady=5)
        ctk.CTkLabel(row2, text="Cognome:", width=100).pack(side="left")
        self.entry_cognome = ctk.CTkEntry(row2, width=200)
        self.entry_cognome.pack(side="left", padx=5)
        
        # Email
        row3 = ctk.CTkFrame(form_frame, fg_color="transparent")
        row3.pack(fill="x", pady=5)
        ctk.CTkLabel(row3, text="Email:", width=100).pack(side="left")
        self.entry_email = ctk.CTkEntry(row3, width=200)
        self.entry_email.pack(side="left", padx=5)
        
        # Classe
        row4 = ctk.CTkFrame(form_frame, fg_color="transparent")
        row4.pack(fill="x", pady=5)
        ctk.CTkLabel(row4, text="Classe:", width=100).pack(side="left")
        self.entry_classe = ctk.CTkEntry(row4, width=100)
        self.entry_classe.pack(side="left", padx=5)
        
        # Pulsanti 
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=10)
        
        # Pulsante Aggiungi Studente
        ctk.CTkButton(
            button_frame,
            text="➕ Aggiungi Studente",
            command=self.add_student,
            fg_color=self.color_success,
            hover_color="#229954"
        ).pack(side="left", padx=5)
        
        # Pulsante Cerca
        ctk.CTkButton(
            button_frame,
            text="🔍 Cerca",
            command=self.search_student,
            fg_color=self.color_primary
        ).pack(side="left", padx=5)
        
        # Frame per la lista studenti (parte inferiore della scheda)
        list_frame = ctk.CTkFrame(self.tab_students)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Treeview per visualizzare gli studenti in formato tabella
        columns = ("ID", "Nome", "Cognome", "Email", "Classe", "Media")
        self.tree_students = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # Configurazione colonne con larghezze personalizzate
        col_widths = [50, 150, 150, 200, 80, 80]
        for col, width in zip(columns, col_widths):
            self.tree_students.heading(col, text=col)
            self.tree_students.column(col, width=width, anchor="center")
        
        # Aggiungi scrollbar verticale
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree_students.yview)
        self.tree_students.configure(yscrollcommand=scrollbar.set)
        
        # Posiziona i widget
        self.tree_students.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Associa evento di selezione
        self.tree_students.bind("<<TreeviewSelect>>", self.on_student_select)
        
    def create_grades_tab(self):
        """
        Crea la scheda per la gestione dei voti.
        Permette di aggiungere voti agli studenti selezionati.
        """
        # Frame superiore con informazioni studente selezionato
        top_frame = ctk.CTkFrame(self.tab_grades)
        top_frame.pack(fill="x", padx=20, pady=10)
        
        # Area selezione studente
        selection_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        selection_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(selection_frame, text="Studente Selezionato:").pack(side="left", padx=(0, 10))
        self.label_selected_student = ctk.CTkLabel(selection_frame, text="Nessuno", font=self.font_normal)
        self.label_selected_student.pack(side="left")
        
        # Form per inserimento nuovo voto
        form_frame = ctk.CTkFrame(top_frame)
        form_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(form_frame, text="Nuovo Voto", font=self.font_header).pack(anchor="w", pady=5)
        
        grade_form = ctk.CTkFrame(form_frame, fg_color="transparent")
        grade_form.pack(fill="x", pady=5)
        
        # Campo materia
        row1 = ctk.CTkFrame(grade_form, fg_color="transparent")
        row1.pack(fill="x", pady=2)
        ctk.CTkLabel(row1, text="Materia:", width=100).pack(side="left")
        self.entry_materia = ctk.CTkEntry(row1, width=200)
        self.entry_materia.pack(side="left", padx=5)
        
        # Campo voto
        row2 = ctk.CTkFrame(grade_form, fg_color="transparent")
        row2.pack(fill="x", pady=2)
        ctk.CTkLabel(row2, text="Voto (0-10):", width=100).pack(side="left")
        self.entry_voto = ctk.CTkEntry(row2, width=100)
        self.entry_voto.pack(side="left", padx=5)
        
        # Campo data
        row3 = ctk.CTkFrame(grade_form, fg_color="transparent")
        row3.pack(fill="x", pady=2)
        ctk.CTkLabel(row3, text="Data:", width=100).pack(side="left")
        self.entry_data = ctk.CTkEntry(row3, width=100)
        self.entry_data.insert(0, datetime.now().strftime("%Y-%m-%d")) # Data corrente di default
        self.entry_data.pack(side="left", padx=5)
        
        # Pulsante aggiungi voto
        ctk.CTkButton(
            form_frame,
            text="➕ Aggiungi Voto",
            command=self.add_grade,
            fg_color=self.color_success
        ).pack(pady=10)
        
        # Lista voti
        list_frame = ctk.CTkFrame(self.tab_grades)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Treeview per visualizzare i voti
        columns = ("ID", "Materia", "Voto", "Data", "Sufficiente")
        self.tree_grades = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # Configurazione colonne
        col_widths = [50, 200, 80, 100, 100]
        for col, width in zip(columns, col_widths):
            self.tree_grades.heading(col, text=col)
            self.tree_grades.column(col, width=width, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree_grades.yview)
        self.tree_grades.configure(yscrollcommand=scrollbar.set)
        
        self.tree_grades.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_ml_tab(self):
        """
        Crea la scheda per le analisi Machine Learning.
        Contiene funzionalità di classificazione, clustering e visualizzazione dataset.
        """
        # Frame principale con notebook interno
        ml_notebook = ttk.Notebook(self.tab_ml)
        ml_notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crea le sottoschede ML
        tab_classification = ctk.CTkFrame(ml_notebook)  # Classificazione
        tab_clustering = ctk.CTkFrame(ml_notebook)      # Clustering
        tab_dataset = ctk.CTkFrame(ml_notebook)         # Informazioni dataset
        
        ml_notebook.add(tab_classification, text="Classificazione")
        ml_notebook.add(tab_clustering, text="Clustering")
        ml_notebook.add(tab_dataset, text="Dataset")
        
        # --- Contenuto scheda classificazione ---
        classification_frame = ctk.CTkFrame(tab_classification, fg_color="transparent")
        classification_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            classification_frame, 
            text="Classificazione Promossi/Bocciati",
            font=self.font_header
        ).pack(anchor="w", pady=(0, 10))
        
        ctk.CTkLabel(
            classification_frame,
            text="Addestra un modello per prevedere se uno studente sarà promosso\nbasandosi su voti medi, assenze, ore di studio e partecipazione.",
            font=self.font_small
        ).pack(anchor="w", pady=(0, 20))
        
        # Pulsante per addestrare il modello
        self.btn_train = ctk.CTkButton(
            classification_frame,
            text="🎯 Addestra Modello",
            command=self.train_classification_model,
            height=40,
            font=self.font_normal
        )
        self.btn_train.pack(pady=10)
        
        # Area testo per risultati classificazione
        self.text_classification = scrolledtext.ScrolledText(
            classification_frame,
            width=80,
            height=15,
            font=("Consolas", 10)
        )
        self.text_classification.pack(fill="both", expand=True, pady=10)
        
        # --- Contenuto scheda clustering ---
        clustering_frame = ctk.CTkFrame(tab_clustering, fg_color="transparent")
        clustering_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            clustering_frame,
            text="Clustering Studenti",
            font=self.font_header
        ).pack(anchor="w", pady=(0, 10))
        
        # Controlli per il clustering
        cluster_controls = ctk.CTkFrame(clustering_frame, fg_color="transparent")
        cluster_controls.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(cluster_controls, text="Numero Cluster:").pack(side="left", padx=(0, 10))
        self.entry_clusters = ctk.CTkEntry(cluster_controls, width=50)
        self.entry_clusters.insert(0, "4") # Valore predefinito
        self.entry_clusters.pack(side="left", padx=(0, 20))
        
        ctk.CTkButton(
            cluster_controls,
            text="🔍 Esegui Clustering",
            command=self.run_clustering
        ).pack(side="left")
        
        # Area testo per risultati clustering
        self.text_clustering = scrolledtext.ScrolledText(
            clustering_frame,
            width=80,
            height=20,
            font=("Consolas", 10)
        )
        self.text_clustering.pack(fill="both", expand=True)
        
        # --- Contenuto scheda dataset ---
        dataset_frame = ctk.CTkFrame(tab_dataset, fg_color="transparent")
        dataset_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkButton(
            dataset_frame,
            text="📊 Mostra Info Dataset",
            command=self.show_dataset_info
        ).pack(pady=10)
        
        # Area testo per informazioni dataset
        self.text_dataset = scrolledtext.ScrolledText(
            dataset_frame,
            width=80,
            height=25,
            font=("Consolas", 10)
        )
        self.text_dataset.pack(fill="both", expand=True)
        
    def create_suggestions_tab(self):
        """
        Crea la scheda per i suggerimenti intelligenti.
        Utilizza l'agente ML per analizzare studenti e classi.
        """
        main_frame = ctk.CTkFrame(self.tab_suggestions, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            main_frame,
            text="Agente Intelligente - Suggerimenti Personalizzati",
            font=self.font_header
        ).pack(anchor="w", pady=(0, 10))
        
        # Controlli per selezionare l'analisi
        controls_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        controls_frame.pack(fill="x", pady=(0, 20))
        
        # Analisi singolo studente
        student_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        student_frame.pack(side="left", padx=(0, 20))
        
        ctk.CTkLabel(student_frame, text="Analizza Studente:").pack(anchor="w")
        student_input_frame = ctk.CTkFrame(student_frame, fg_color="transparent")
        student_input_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(student_input_frame, text="ID Studente:").pack(side="left")
        self.entry_student_id = ctk.CTkEntry(student_input_frame, width=100)
        self.entry_student_id.pack(side="left", padx=5)
        
        ctk.CTkButton(
            student_input_frame,
            text="🔍 Analizza",
            command=self.analyze_student,
            width=100
        ).pack(side="left")
        
        # Analisi intera classe
        class_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        class_frame.pack(side="left")
        
        ctk.CTkLabel(class_frame, text="Analizza Classe:").pack(anchor="w")
        class_input_frame = ctk.CTkFrame(class_frame, fg_color="transparent")
        class_input_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(class_input_frame, text="Classe (es: 5A):").pack(side="left")
        self.entry_class_name = ctk.CTkEntry(class_input_frame, width=100)
        self.entry_class_name.pack(side="left", padx=5)
        
        ctk.CTkButton(
            class_input_frame,
            text="🏫 Analizza",
            command=self.analyze_class,
            width=100
        ).pack(side="left")
        
        # Area per visualizzare i suggerimenti
        self.text_suggestions = scrolledtext.ScrolledText(
            main_frame,
            width=80,
            height=25,
            font=("Consolas", 10),
            bg="#2B2B2B", # Sfondo scuro per contrasto
            fg="white"      # Testo bianco
        )
        self.text_suggestions.pack(fill="both", expand=True)
        
    def create_stats_tab(self):
        """
        Crea la scheda per le statistiche e report.
        Visualizza varie statistiche sul rendimento scolastico.
        """
        stats_frame = ctk.CTkFrame(self.tab_stats, fg_color="transparent")
        stats_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            stats_frame,
            text="Statistiche e Report",
            font=self.font_header
        ).pack(anchor="w", pady=(0, 20))
        
        # Pulsanti per diversi tipi di statistiche
        buttons_frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(0, 20))
        
        stat_buttons = [
            ("📊 Statistiche Generali", self.show_general_stats),
            ("📈 Medie per Classe", self.show_class_averages),
            ("🎯 Voti per Materia", self.show_subject_stats),
            ("📋 Report Completo", self.generate_full_report)
        ]
        
        # Crea i pulsanti delle statistiche
        for text, command in stat_buttons:
            btn = ctk.CTkButton(
                buttons_frame,
                text=text,
                command=command,
                height=40,
                font=self.font_normal
            )
            btn.pack(side="left", padx=5, pady=5, fill="x", expand=True)
        
        # Area per visualizzare le statistiche
        self.text_stats = scrolledtext.ScrolledText(
            stats_frame,
            width=80,
            height=25,
            font=("Consolas", 10)
        )
        self.text_stats.pack(fill="both", expand=True)
        
    def create_backup_tab(self):
        """
        Crea la scheda per il backup e il ripristino.
        Gestisce la sicurezza dei dati e l'esportazione.
        """
        backup_frame = ctk.CTkFrame(self.tab_backup, fg_color="transparent")
        backup_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            backup_frame,
            text="Gestione Backup",
            font=self.font_header
        ).pack(anchor="w", pady=(0, 20))
        
        # Opzioni per il backup
        options_frame = ctk.CTkFrame(backup_frame, fg_color="transparent")
        options_frame.pack(fill="x", pady=(0, 20))
        
        # Checkbox per includere file CSV/TXT nel backup
        self.auto_export_var = tk.BooleanVar(value=True) # Attivo di default
        auto_export_check = ctk.CTkCheckBox(
            options_frame,
            text="📊 Includi file CSV/TXT nel backup",
            variable=self.auto_export_var,
            font=self.font_small
        )
        auto_export_check.pack(anchor="w", pady=(0, 10))
        
        # Pulsanti per le azioni di backup
        buttons_frame = ctk.CTkFrame(backup_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(0, 20))
        
        # Pulsante backup completo
        ctk.CTkButton(
            buttons_frame,
            text="💾 Crea Backup Completo",
            command=self.create_backup_with_export,
            fg_color=self.color_success,
            height=40,
            font=self.font_normal
        ).pack(side="left", padx=5, fill="x", expand=True)
        
        # Pulsante backup solo database
        ctk.CTkButton(
            buttons_frame,
            text="📁 Solo Backup DB",
            command=self.create_backup_db_only,
            height=40,
            font=self.font_normal
        ).pack(side="left", padx=5, fill="x", expand=True)
        
        # Pulsante ripristino
        ctk.CTkButton(
            buttons_frame,
            text="🔄 Ripristina",
            command=self.restore_backup,
            height=40,
            font=self.font_normal
        ).pack(side="left", padx=5, fill="x", expand=True)
        
        # Pulsante pulizia database (pericoloso)
        ctk.CTkButton(
            buttons_frame,
            text="🗑️ Pulisci Database",
            command=self.clean_database,
            fg_color=self.color_danger,
            height=40,
            font=self.font_normal
        ).pack(side="left", padx=5, fill="x", expand=True)
        
        # Frame per generazione manuale di file
        export_frame = ctk.CTkFrame(backup_frame)
        export_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            export_frame,
            text="Generazione File Manuale:",
            font=self.font_normal
        ).pack(anchor="w", pady=5)
        
        export_buttons_frame = ctk.CTkFrame(export_frame, fg_color="transparent")
        export_buttons_frame.pack(fill="x", pady=5)
        
        # Pulsante per generare report CSV/TXT
        ctk.CTkButton(
            export_buttons_frame,
            text="📊 Genera Report CSV/TXT",
            command=self.generate_export_files,
            height=30,
            font=self.font_small
        ).pack(side="left", padx=5)
        
        # Pulsante per generare tutti i file
        ctk.CTkButton(
            export_buttons_frame,
            text="🔄 Genera Tutti i File",
            command=self.auto_generate_files,
            height=30,
            font=self.font_small
        ).pack(side="left", padx=5)
        
        # Frame per lista backup disponibili
        list_frame = ctk.CTkFrame(backup_frame)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        ctk.CTkLabel(list_frame, text="Backup Disponibili:", font=self.font_normal).pack(anchor="w", pady=5)
        
        # Treeview per visualizzare i backup
        columns = ("Nome File", "Dimensione", "Data Modifica", "Tipo")
        self.tree_backups = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        col_widths = [200, 100, 150, 100]
        for col, width in zip(columns, col_widths):
            self.tree_backups.heading(col, text=col)
            self.tree_backups.column(col, width=width, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree_backups.yview)
        self.tree_backups.configure(yscrollcommand=scrollbar.set)
        
        self.tree_backups.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Carica e aggiorna la lista dei backup disponibili
        self.refresh_backup_list()
        
    def create_status_bar(self):
        """
        Crea la barra di stato in fondo alla finestra.
        Mostra messaggi di stato e informazioni utili.
        """
        status_frame = ctk.CTkFrame(self.root, height=30)
        status_frame.pack(fill="x", side="bottom")
        status_frame.pack_propagate(False) # Mantiene l'altezza fissa
        
        # Etichetta per i messaggi di stato
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="✅ Sistema pronto",
            font=self.font_small
        )
        self.status_label.pack(side="left", padx=10)
        
        # Contatore studenti
        self.student_count_label = ctk.CTkLabel(
            status_frame,
            text="Studenti: 0",
            font=self.font_small
        )
        self.student_count_label.pack(side="right", padx=10)
        
    def load_students(self):
        """
        Carica la lista degli studenti dal database nella treeview.
        Calcola anche la media dei voti per ogni studente.
        """
        # Cancella elementi esistenti
        for item in self.tree_students.get_children():
            self.tree_students.delete(item)
        
        # Recupera studenti dal database
        studenti = self.db.get_studenti()
        
        # Inserisce ogni studente nella treeview
        for studente in studenti:
            # Calcola media
            voti = self.db.get_voti_studente(studente[0])
            if voti:
                media = sum(v[3] for v in voti) / len(voti)
            else:
                media = 0.0
            
            # Inserisce i dati nella treeview
            self.tree_students.insert("", "end", values=(
                studente[0],    # ID
                studente[1],    # Nome
                studente[2],    # Cognome
                studente[3],    # Email
                studente[4],    # Classe
                f"{media:.2f}"  # Media formattata
            ))
        
        # Aggiorna il contatore nella barra di stato
        self.student_count_label.configure(text=f"Studenti: {len(studenti)}")
        self.update_status(f"Caricati {len(studenti)} studenti")
        
    def on_student_select(self, event):
        """
        Gestisce l'evento di selezione di uno studente nella treeview.
        Carica i voti dello studente selezionato.
        """
        selection = self.tree_students.selection()
        if not selection:
            return # Nessuna selezione
        
        # Ottieni i dati dell'elemento selezionato
        item = self.tree_students.item(selection[0])
        values = item['values']
        
        if values:
            # Memorizza l'ID dello studente selezionato
            self.current_student_id = values[0]
            # Aggiorna l'etichetta dello studente selezionato
            self.label_selected_student.configure(
                text=f"{values[1]} {values[2]} (ID: {values[0]})"
            )
            
            # Carica i voti dello studente selezionato
            self.load_student_grades()
            
    def load_student_grades(self):
        """
        Carica i voti dello studente attualmente selezionato.
        Mostra i voti nella scheda apposita.
        """
        if not self.current_student_id:
            return # Nessuno studente selezionato
        
        # Cancella voti esistenti nella treeview
        for item in self.tree_grades.get_children():
            self.tree_grades.delete(item)
        
        # # Recupera i voti dal database
        voti = self.db.get_voti_studente(self.current_student_id)
        
        # Inserisce ogni voto nella treeview
        for voto in voti:
            # Determina se il voto è sufficiente
            sufficiente = "✅" if voto[3] >= 6.0 else "❌"
            self.tree_grades.insert("", "end", values=(
                voto[0],           # ID voto
                voto[2],           # Materia
                f"{voto[3]:.2f}",  # Voto formattato
                voto[4],           # Data
                sufficiente        # Indicatore sufficienza
            ))
        
        self.update_status(f"Caricati {len(voti)} voti per lo studente ID {self.current_student_id}")
        
    def add_student(self):
        """
        Aggiunge un nuovo studente al database.
        Legge i dati dai campi di input e li inserisce.
        """
        # Legge i dati dai campi di input
        nome = self.entry_nome.get().strip()
        cognome = self.entry_cognome.get().strip()
        email = self.entry_email.get().strip()
        classe = self.entry_classe.get().strip().upper()
        
        # Validazione dei campi obbligatori
        if not nome or not cognome or not classe:
            messagebox.showwarning("Campi mancanti", "Compila almeno Nome, Cognome e Classe")
            return
        
        # Crea un oggetto Studente con i dati inseriti
        studente = Studente(nome=nome, cognome=cognome, email=email, classe=classe)
        
        # Inserisce lo studente nel database
        studente_id = self.db.aggiungi_studente(studente)
        
        if studente_id: # Inserimento riuscito
            # Pulisce i campi di input
            self.entry_nome.delete(0, tk.END)
            self.entry_cognome.delete(0, tk.END)
            self.entry_email.delete(0, tk.END)
            self.entry_classe.delete(0, tk.END)
            
            # Ricarica lista
            self.load_students()
            
            # Aggiorna lo stato
            self.update_status(f"Studente {nome} {cognome} aggiunto con ID {studente_id}")
            log_operation("add_student", f"id={studente_id}, nome={nome}")
        else:
            messagebox.showerror("Errore", "Impossibile aggiungere lo studente")
            
    def add_grade(self):
        """
        Aggiunge un nuovo voto allo studente selezionato.
        Legge i dati dai campi di input e li inserisce nel database.
        """
        # Controlla che sia selezionato uno studente
        if not self.current_student_id:
            messagebox.showwarning("Nessuno studente", "Seleziona prima uno studente")
            return
        
        # Legge i dati dal form
        materia = self.entry_materia.get().strip()
        voto_str = self.entry_voto.get().strip()
        data = self.entry_data.get().strip()
        
        # Validazione dei campi obbligatori
        if not materia or not voto_str:
            messagebox.showwarning("Campi mancanti", "Compila Materia e Voto")
            return
        
        # Validazione del voto (deve essere un numero tra 0 e 10)
        try:
            voto = float(voto_str)
            if voto < 0 or voto > 10:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Voto non valido", "Il voto deve essere un numero tra 0 e 10")
            return
        
        # Crea oggetto Voto
        voto_obj = Voto(
            id_studente=self.current_student_id,
            materia=materia,
            voto=voto,
            data=data
        )
        
        # Inserisce il voto nel database
        success = self.db.aggiungi_voto(voto_obj)
        
        if success: # Inserimento riuscito
            # Pulisce i campi di input
            self.entry_materia.delete(0, tk.END)
            self.entry_voto.delete(0, tk.END)
            
            # Ricarica voti
            self.load_student_grades()
            
            # Aggiorna lo stato
            self.update_status(f"Voto {voto} in {materia} aggiunto")
            log_operation("add_grade", f"studente={self.current_student_id}, voto={voto}")
        else:
            messagebox.showerror("Errore", "Impossibile aggiungere il voto")
            
    def search_student(self):
        """
        Filtra la lista studenti in base ai criteri di ricerca.
        Utilizza i campi nome e cognome per filtrare.
        """
        # Legge i criteri di ricerca
        nome = self.entry_nome.get().strip()
        cognome = self.entry_cognome.get().strip()
        
        # Per semplicità, filtra nella treeview
        for item in self.tree_students.get_children():
            values = self.tree_students.item(item)['values']
            if values:
                # Verifica le corrispondenze
                nome_match = not nome or nome.lower() in values[1].lower()
                cognome_match = not cognome or cognome.lower() in values[2].lower()
                
                # Seleziona o deseleziona l'elemento in base ai criteri
                if nome_match and cognome_match:
                    self.tree_students.selection_set(item)
                    self.tree_students.see(item) # Scorre per mostrare l'elemento
                else:
                    self.tree_students.selection_remove(item)
        
        self.update_status(f"Cerca: {nome or '*'} {cognome or '*'}")
        
    def train_classification_model(self):
        """
        Addestra un modello di machine learning per classificare studenti promossi/bocciati.
        Mostra i risultati dell'addestramento nell'area testuale.
        """
        # Aggiorna lo stato e disabilita il pulsante durante l'addestramento
        self.update_status("Addestramento modello in corso...")
        self.btn_train.configure(state="disabled", text="Addestramento...")
        self.root.update() # Forza l'aggiornamento dell'interfaccia
        
        try:
            # Esegue l'addestramento del modello
            results = self.ml_processor.classificazione_promossi()
            
            # Mostra i risultati nell'area testuale
            self.text_classification.delete(1.0, tk.END) # Cancella contenuto precedente
            # Formatta e inserisce i risultati
            self.text_classification.insert(1.0, f"""
            === RISULTATI CLASSIFICAZIONE ===

            📊 Accuratezza: {results['accuracy']:.2%}

            📈 Feature Importance:
            {results['feature_importance'].to_string(index=False)}

            📋 Classification Report:
            {results['report']}

            ✅ Confusion Matrix:
            {results['confusion_matrix']}

            💡 Il modello può predire correttamente la promozione
            con un'accuratezza del {results['accuracy']:.1%}
            """)
            
            # Aggiorna lo stato
            self.update_status("Modello addestrato con successo")
            log_operation("train_model", f"accuracy={results['accuracy']:.2%}")
            
        except Exception as e:
            # Gestione errori
            messagebox.showerror("Errore", f"Errore nell'addestramento: {str(e)}")
            self.update_status("Errore nell'addestramento")
        finally:
            # Riabilita il pulsante
            self.btn_train.configure(state="normal", text="🎯 Addestra Modello")
            
    def run_clustering(self):
        """
        Esegue un'analisi di clustering sugli studenti.
        Raggruppa studenti simili in base alle loro caratteristiche.
        """
        # Legge il numero di cluster desiderato
        try:
            n_clusters = int(self.entry_clusters.get())
            if n_clusters < 2 or n_clusters > 10:
                raise ValueError
        except:
            messagebox.showwarning("Valore non valido", "Inserisci un numero tra 2 e 10")
            return
        
        self.update_status(f"Clustering in corso con {n_clusters} cluster...")
        
        try:
            # Esegue il clustering
            results = self.ml_processor.clustering_studenti(n_clusters)
            
            # Mostra risultati
            self.text_clustering.delete(1.0, tk.END)
            self.text_clustering.insert(1.0, f"""
            === RISULTATI CLUSTERING ===

            🎯 Numero Cluster: {n_clusters}

            📊 Statistiche per Cluster:
            {results['cluster_stats'].to_string()}

            🏷️  Descrizioni Cluster:
            """)
            
            # Aggiunge le descrizioni dei cluster
            for i, name in enumerate(results['cluster_names']):
                self.text_clustering.insert(tk.END, f"  • {name}\n")
            
            self.text_clustering.insert(tk.END, f"""
            📈 Informazioni:
            {self.ml_processor.df['cluster'].value_counts().sort_index().to_string()}

            💡 Gli studenti sono stati raggruppati in base a
            voti, assenze, ore di studio e partecipazione.
            """)
            
            # Visualizza grafico del clustering (se implementato)
            self.ml_processor.visualizza_clustering(results)
            
            self.update_status(f"Clustering completato: {n_clusters} cluster creati")
            log_operation("run_clustering", f"n_clusters={n_clusters}")
            
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nel clustering: {str(e)}")
            self.update_status("Errore nel clustering")
            
    def show_dataset_info(self):
        """
        Mostra informazioni sul dataset utilizzato per le analisi ML.
        Include statistiche e dettagli sulle features.
        """
        info = self.ml_processor.get_dataset_info()
        self.text_dataset.delete(1.0, tk.END)
        self.text_dataset.insert(1.0, info)
        self.update_status("Info dataset caricate")
        
    def analyze_student(self):
        """
        Analizza un singolo studente utilizzando l'agente ML.
        Fornisce suggerimenti personalizzati basati sul rendimento.
        """
        # Legge l'ID dello studente da analizzare
        student_id = self.entry_student_id.get().strip()
        
        if not student_id:
            messagebox.showwarning("ID mancante", "Inserisci l'ID dello studente")
            return
        
        # Validazione dell'ID (deve essere un numero)
        try:
            student_id = int(student_id)
        except:
            messagebox.showwarning("ID non valido", "L'ID deve essere un numero")
            return
        
        self.update_status(f"Analisi studente ID {student_id} in corso...")
        
        try:
            # Esegue l'analisi tramite l'agente ML
            report = self.ml_agent.analizza_studente(student_id)
            # Mostra il report nell'area testuale
            self.text_suggestions.delete(1.0, tk.END)
            self.text_suggestions.insert(1.0, report)
            self.update_status(f"Analisi completata per studente ID {student_id}")
            log_operation("analyze_student", f"id={student_id}")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nell'analisi: {str(e)}")
            self.update_status("Errore nell'analisi")
            
    def analyze_class(self):
        """
        Analizza un'intera classe utilizzando l'agente ML.
        Fornisce statistiche e suggerimenti per la classe.
        """
        # Legge il nome della classe da analizzare
        classe = self.entry_class_name.get().strip().upper()
        
        if not classe:
            messagebox.showwarning("Classe mancante", "Inserisci il nome della classe")
            return
        
        self.update_status(f"Analisi classe {classe} in corso...")
        
        try:
            # Esegue l'analisi della classe
            report = self.ml_agent.analizza_classe(classe)
            # Mostra il report
            self.text_suggestions.delete(1.0, tk.END)
            self.text_suggestions.insert(1.0, report)
            self.update_status(f"Analisi completata per classe {classe}")
            log_operation("analyze_class", f"classe={classe}")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nell'analisi: {str(e)}")
            self.update_status("Errore nell'analisi")
            
    def show_general_stats(self):
        """
        Mostra statistiche generali sul sistema.
        Include numero studenti, distribuzione per classe, medie generali.
        """
        # Recupera tutti gli studenti
        studenti = self.db.get_studenti()
        
        if not studenti:
            self.text_stats.delete(1.0, tk.END)
            self.text_stats.insert(1.0, "Nessuno studente nel database")
            return
        
        # Strutture per calcolare le statistiche
        classi = {}
        voti_totali = []
        
        # Processa ogni studente
        for studente in studenti:
            classe = studente[4]
            if classe not in classi:
                classi[classe] = 0
            classi[classe] += 1
            
            # Raccoglie i voti dello studente
            voti = self.db.get_voti_studente(studente[0])
            for voto in voti:
                voti_totali.append(voto[3])
        
        # Genera report
        report = f"""
        === STATISTICHE GENERALI ===

        👥 STUDENTI:
        • Totale studenti: {len(studenti)}
        • Classi attive: {len(classi)}

        📊 DISTRIBUZIONE PER CLASSE:
        """
        # Aggiunge la distribuzione per classe
        for classe, count in sorted(classi.items()):
            report += f"  • {classe}: {count} studenti\n"
        
        # Aggiunge statistiche sui voti se presenti
        if voti_totali:
            report += f"""
        📈 VOTI:
        • Voti registrati: {len(voti_totali)}
        • Media generale: {sum(voti_totali)/len(voti_totali):.2f}
        • Voto più alto: {max(voti_totali):.2f}
        • Voto più basso: {min(voti_totali):.2f}

        🎯 STUDENTI PER MEDIA:
        """
            # Calcola medie per studente
            medie_studenti = []
            for studente in studenti:
                voti = self.db.get_voti_studente(studente[0])
                if voti:
                    media = sum(v[3] for v in voti) / len(voti)
                    medie_studenti.append((studente[1], studente[2], media))
            
            # Aggiunge i migliori 5 studenti
            if medie_studenti:
                medie_studenti.sort(key=lambda x: x[2], reverse=True) # Ordina per media decrescente
                report += "  Migliori 5 studenti:\n"
                for nome, cognome, media in medie_studenti[:5]:
                    report += f"    • {nome} {cognome}: {media:.2f}\n"
        
        # Mostra il report
        self.text_stats.delete(1.0, tk.END)
        self.text_stats.insert(1.0, report)
        self.update_status("Statistiche generali caricate")
        
    def show_class_averages(self):
        """
        Mostra le medie dei voti per ogni classe.
        Utile per confrontare il rendimento tra classi.
        """
        studenti = self.db.get_studenti()
        
        if not studenti:
            self.text_stats.delete(1.0, tk.END)
            self.text_stats.insert(1.0, "Nessuno studente nel database")
            return
        
        # Calcola medie per classe
        classi = {}
        
        for studente in studenti:
            classe = studente[4]
            if classe not in classi:
                classi[classe] = []
            
            voti = self.db.get_voti_studente(studente[0])
            if voti:
                media = sum(v[3] for v in voti) / len(voti)
                classi[classe].append(media)
        
        # Genera report
        report = "=== MEDIE PER CLASSE ===\n\n"
        
        for classe, medie in sorted(classi.items()):
            if medie:
                report += f"🏫 CLASSE {classe}:\n"
                report += f"  • Studenti: {len(medie)}\n"
                report += f"  • Media classe: {sum(medie)/len(medie):.2f}\n"
                report += f"  • Media più alta: {max(medie):.2f}\n"
                report += f"  • Media più bassa: {min(medie):.2f}\n\n"
        
        self.text_stats.delete(1.0, tk.END)
        self.text_stats.insert(1.0, report)
        self.update_status("Medie per classe caricate")
        
    def show_subject_stats(self):
        """
        Mostra statistiche per ogni materia.
        Include numero di voti, medie, percentuale di sufficienze.
        """
        # Raccoglie tutti i voti per materia
        materie = {}
        
        studenti = self.db.get_studenti()
        for studente in studenti:
            voti = self.db.get_voti_studente(studente[0])
            for voto in voti:
                materia = voto[2]
                if materia not in materie:
                    materie[materia] = []
                materie[materia].append(voto[3])
        
        if not materie:
            self.text_stats.delete(1.0, tk.END)
            self.text_stats.insert(1.0, "Nessun voto nel database")
            return
        
        # Genera report
        report = "=== VOTI PER MATERIA ===\n\n"
        
        for materia, voti in sorted(materie.items()):
            report += f"📚 {materia.upper()}:\n"
            report += f"  • Voti registrati: {len(voti)}\n"
            report += f"  • Media: {sum(voti)/len(voti):.2f}\n"
            report += f"  • Voto più alto: {max(voti):.2f}\n"
            report += f"  • Voto più basso: {min(voti):.2f}\n"
            
            # Calcola la percentuale di sufficienze
            sufficienti = sum(1 for v in voti if v >= 6.0)
            perc_suff = (sufficienti / len(voti)) * 100
            report += f"  • Sufficienti: {sufficienti}/{len(voti)} ({perc_suff:.1f}%)\n\n"
        
        self.text_stats.delete(1.0, tk.END)
        self.text_stats.insert(1.0, report)
        self.update_status("Statistiche per materia caricate")
        
    def generate_full_report(self):
        """
        Genera un report completo combinando tutte le statistiche.
        """
        self.show_general_stats() # Mostra le statistiche generali
        self.update_status("Report completo generato")
        
    def create_backup_with_export(self):
        """
        Crea un backup completo del database inclusi i file di esportazione.
        """
        try:
            # Legge la preferenza dell'utente sull'esportazione file
            export_files = self.auto_export_var.get()
            
            # Crea il backup
            backup_file = self.db.backup_database(export_files=export_files)
            
            if backup_file:
                # Messaggio di successo
                message = "✅ Backup completato"
                if export_files:
                    message += " con esportazione file"
                messagebox.showinfo("Backup", message)
                
                # Aggiorna lista backup
                self.refresh_backup_list()
                
                # Aggiorna lo stato
                self.update_status(f"Backup completato{' con esportazione' if export_files else ''}")
                log_operation("create_backup", f"file={backup_file}, export={export_files}")
            else:
                messagebox.showerror("Errore", "Impossibile creare il backup")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nel backup: {str(e)}")
            
    def create_backup_db_only(self):
        """
        Crea un backup solo del database, senza file di esportazione.
        """
        try:
            backup_file = self.db.backup_database(export_files=False)
            if backup_file:
                messagebox.showinfo("Backup", "✅ Backup del database creato")
                self.refresh_backup_list()
                self.update_status("Backup database creato")
                log_operation("create_backup_db_only", f"file={backup_file}")
            else:
                messagebox.showerror("Errore", "Impossibile creare il backup")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nel backup: {str(e)}")
            
    def generate_export_files(self):
        """
        Genera manualmente i file CSV e TXT di esportazione.
        """
        try:
            # Genera file nella cartella 'data'
            success_csv = self.db.export_studenti_to_csv()
            success_txt = self.db.export_studenti_to_txt()
            
            if success_csv and success_txt:
                messagebox.showinfo("Successo", "✅ File CSV e TXT generati nella cartella 'data'")
                self.update_status("File CSV/TXT generati")
                log_operation("generate_export_files", "csv_txt_generated")
            else:
                messagebox.showwarning("Attenzione", "Alcuni file potrebbero non essere stati generati correttamente")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nella generazione file: {str(e)}")
            
    def auto_generate_files(self):
        """
        Genera automaticamente tutti i file di esportazione disponibili.
        """
        try:
            success = self.db.auto_generate_files()
            if success:
                messagebox.showinfo("Successo", "✅ Tutti i file di esportazione generati")
                self.update_status("Tutti i file esportati")
                log_operation("auto_generate_all_files", "all_files_generated")
            else:
                messagebox.showwarning("Attenzione", "Alcuni file potrebbero non essere stati generati correttamente")
        except Exception as e:
            messagebox.showerror("Errore", f"Errore nella generazione file: {str(e)}")
            
    def refresh_backup_list(self):
        """
        Aggiorna la lista dei backup disponibili nella treeview.
        """
        # Cancella gli elementi esistenti
        for item in self.tree_backups.get_children():
            self.tree_backups.delete(item)
        
        backup_dir = "data/backup_db"
        if not os.path.exists(backup_dir):
            return # Nessuna cartella di backup
        
        # Lista tutti i file di backup
        for filename in sorted(os.listdir(backup_dir), reverse=True):
            filepath = os.path.join(backup_dir, filename)
            
            if os.path.isfile(filepath) and filename.endswith('.db'):
                # Ottiene informazioni sul file (dimensione, data modifica)
                size = os.path.getsize(filepath)
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                
                # Determina il tipo di backup
                if filename.startswith("backup_"):
                    # Verifica se esistono i file di esportazione associati
                    export_dir = filename.replace('backup_', 'export_').replace('.db', '')
                    export_path = os.path.join(backup_dir, export_dir)
                    
                    if os.path.exists(export_path):
                        backup_type = "Con Esportazione"
                    else:
                        backup_type = "Solo DB"
                else:
                    backup_type = "Backup"
                
                # Aggiunge il file alla lista
                self.tree_backups.insert("", "end", values=(
                    filename,
                    f"{size/1024:.1f} KB",              # Dimensione in KB
                    mtime.strftime("%Y-%m-%d %H:%M"),   # Data modifica formattata
                    backup_type
                ))
                
    def restore_backup(self):
        """
        Ripristina il database da un backup.
        (Funzionalità da implementare)
        """
        messagebox.showinfo("Info", "Funzionalità di ripristino da implementare")
        self.update_status("Ripristino backup (funzionalità in sviluppo)")
        
    def clean_database(self):
        """
        Pulisce completamente il database e lo reimposta con dati di esempio.
        Operazione irreversibile - richiede conferma.
        """
        # Richiede conferma all'utente
        if messagebox.askyesno("Conferma", "Vuoi davvero cancellare tutti i dati?\nQuesta operazione non può essere annullata."):
            try:
                # Cancella dati (mantiene le tabelle)
                self.db.cursor.execute("DELETE FROM voti")
                self.db.cursor.execute("DELETE FROM studenti")
                self.db.connection.commit()
                
                # Reinserisce dati di esempio
                self.db._insert_sample_data()
                
                # Ricarica interfaccia
                self.load_students()
                
                messagebox.showinfo("Successo", "Database pulito e reimpostato con dati di esempio")
                self.update_status("Database pulito e reimpostato")
                log_operation("clean_database", "reset_complete")
            except Exception as e:
                messagebox.showerror("Errore", f"Errore nella pulizia: {str(e)}")
                
    def show_students(self):
        """Mostra la scheda gestione studenti."""
        self.notebook.select(0) # Seleziona la prima scheda
        
    def show_grades(self):
        """Mostra la scheda gestione voti."""
        self.notebook.select(1) # Seleziona la seconda scheda
        
    def show_ml_analysis(self):
        """Mostra la scheda analisi ML."""
        self.notebook.select(2) # Seleziona la terza scheda
        
    def show_suggestions(self):
        """Mostra la scheda suggerimenti intelligenti."""
        self.notebook.select(3) # Seleziona la quarta scheda
        
    def show_statistics(self):
        """Mostra la scheda statistiche e report."""
        self.notebook.select(4) # Seleziona la quinta scheda
        
    def show_backup(self):
        """Mostra la scheda backup e ripristino."""
        self.notebook.select(5) # Seleziona la sesta scheda
        
    def show_settings(self):
        """
        Mostra le impostazioni del sistema.
        (Funzionalità da implementare)
        """
        messagebox.showinfo("Impostazioni", "Funzionalità impostazioni in sviluppo")
        
    def update_status(self, message):
        """
        Aggiorna il messaggio nella barra di stato.
        Args:
            message (str): Messaggio da visualizzare
        """
        self.status_label.configure(text=f"📝 {message}")
        
    def run(self):
        """
        Avvia il loop principale dell'applicazione.
        Questo metodo blocca fino alla chiusura della finestra.
        """
        self.root.mainloop()
        
    def __del__(self):
        """
        Distruttore della classe.
        Chiude la connessione al database quando l'oggetto viene distrutto.
        """
        if self.db:
            self.db.disconnect()

# Punto di ingresso principale dell'applicazione
if __name__ == "__main__":
    app = SSASGUI() # Crea l'istanza della GUI
    app.run()       # Avvia l'applicazione

