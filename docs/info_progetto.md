PROGETTO: Smart Student Analytics System
Creare un'applicazione Python che permette di gestire studenti, salvare dati, analizzarli con Machine Learning e visualizzare i risultati tramite GUI,
simulando un sistema intelligente di supporto alle decisioni.

Suddividere il progetto in moduli:
student.py
database.py
ml.py
gui.py
utils.py

- Realizzare un sistema che:
gestisce studenti e voti
salva i dati su file e database MySQL
offre una GUI con Tkinter
applica algoritmi di Machine Learning
visualizza i risultati
simula un agente intelligente che fornisce suggerimenti


- FASE 1 – PYTHON BASE
1. Ambiente di sviluppo
Installare Python
Configurare:
IDE (VS Code / PyCharm)
Ambiente virtuale (venv)

- Programmazione di base
Scrivere un programma Python che:
usa variabili di diversi tipi (int, float, str, bool)
utilizza collezioni (list, dict)
- implementa:
condizioni (if/else)
cicli (for, while)

- FASE 2 – PARADIGMI DI PROGRAMMAZIONE
3. Programmazione procedurale
Creare funzioni per:
aggiungere uno studente
calcolare la media voti
verificare se lo studente è promosso

4. Programmazione orientata agli oggetti
Definire le classi:
Studente
Voto
Registro

Ogni classe deve avere:
attributi
metodi
costruttore

FASE 3 – GESTIONE DEL CODICE E FILE
5. Gestione delle eccezioni
Gestire errori come:
input non valido
file non trovato
errore di connessione DB

6. File di testo e CSV
Salvare studenti e voti in:
file .txt
file .csv
Usare il modulo csv

FASE 4 – STANDARD LIBRARY
Utilizzare i seguenti moduli:
os → gestione file
time → misurazione tempi
datetime → data iscrizione
math → calcoli statistici

FASE 5 – DATABASE (MySQL + Python)
8. Database
Progettare DB MySQL con tabelle:
studenti
voti

Scrivere query SQL:
INSERT
SELECT
UPDATE
DELETE

9. Python + DB
Collegare Python a MySQL
Inserire e leggere dati
Creare processi automatici:
calcolo media voti giornaliera
backup automatico

FASE 6 – GUI CON TKINTER
10. Interfaccia grafica
Creare una GUI che permetta:
inserimento studenti
visualizzazione voti
avvio analisi ML

Utilizzare:
Frame
Canvas
Entry
Button
Label

FASE 7 – INTELLIGENZA ARTIFICIALE
11. AI teorica
Nel progetto descrivere:
cos’è un agente intelligente
interazione uomo-macchina
esempio di agente: “Consigliatore scolastico”


FASE 8 – MACHINE LEARNING CON PYTHON
12. Dataset
Creare un dataset con:
ore di studio
assenze
media voti
esito (promosso/non promosso)

13. Supervised Learning
Classificazione (es. LogisticRegression)
Predire l’esito di uno studente

14. Unsupervised Learning
Clustering studenti (KMeans)
Individuare gruppi di rendimento

15. Librerie avanzate
Utilizzare:
NumPy → array numerici
Pandas → DataFrame
Scikit-learn → ML
Matplotlib → grafici
Pytest → test automatici

---- OUTPUT FINALE
Applicazione Python funzionante
GUI interattiva
Database popolato
Grafici ML

Report finale con spiegazione IA



