"""
------------------------------------------------------------------------------------
AGENTE DI MACHINE LEARNING PER ANALISI SCOLASTICA

Questo file contiene la classe ConsigliatoreScolastico, un agente intelligente che:
1. Analizza le performance di studenti individuali
2. Fornisce suggerimenti personalizzati basati su voti e partecipazione
3. Genera report di analisi per intere classi
4. Offre raccomandazioni per il miglioramento accademico

La classe utilizza dati dal database per fornire consigli mirati attraverso
un sistema di regole predefinite e selezione casuale per varietà.
------------------------------------------------------------------------------------
"""

import random
from datetime import datetime

class ConsigliatoreScolastico:
    """Agente intelligente per l'analisi e il consiglio scolastico"""
    def __init__(self, database_manager):
        """
        Inizializza il consigliatore con il gestore del database
        Args:
            database_manager: Oggetto per accedere al database degli studenti
        """
        self.db = database_manager # Gestore del database
        # Database di suggerimenti categorizzati per diverse situazioni
        self.suggerimenti_db = {
            'bassa_media': [
                "Organizza sessioni di studio regolari",
                "Chiedi aiuto ai professori nelle materie difficili",
                "Partecipa ai gruppi di studio",
                "Rivedi gli appunti dopo ogni lezione"
            ],
            'molte_assenze': [
                "Cerca di ridurre le assenze non necessarie",
                "Recupera le lezioni perse con compagni",
                "Parla con il coordinatore se ci sono problemi personali",
                "Organizza meglio il tempo per la scuola"
            ],
            'alta_partecipazione': [
                "Continua così! La partecipazione è ottima",
                "Proponiti come rappresentante di classe",
                "Aiuta i compagni in difficoltà"
            ],
            'voti_alti': [
                "Ottimo lavoro! Considera corsi di approfondimento",
                "Potresti aiutare come tutor",
                "Partecipa a competizioni scolastiche"
            ]
        }
    
    def analizza_studente(self, id_studente):
        """
        Analizza uno studente specifico e fornisce suggerimenti personalizzati
        Args:
            id_studente (int): ID univoco dello studente da analizzare  
        Returns:
            str: Report completo con analisi e suggerimenti
        """
        # Recupera tutti i voti dello studente dal database
        voti = self.db.get_voti_studente(id_studente)
        
        # Controllo se ci sono dati disponibili
        if not voti:
            return "Nessun dato disponibile per questo studente."
        
        # Estrae solo i valori numerici dei voti (voto in posizione 3)
        voti_list = [v[3] for v in voti]  
        # Calcola la media dei voti
        media = sum(voti_list) / len(voti_list)
        
        # Lista per raccogliere i suggerimenti pertinenti
        suggerimenti = []
        
        # Suggerimenti per media bassa
        if media < 6.0:
            suggerimenti.extend(self.suggerimenti_db['bassa_media'])
        
        # Suggerimenti per voti alti
        if media >= 8.5:
            suggerimenti.extend(self.suggerimenti_db['voti_alti'])
        
        # Aggiunge un suggerimento random per varietà (dalla prima categoria)
        if suggerimenti:
            extra = random.choice(list(self.suggerimenti_db.values())[0])
            if extra not in suggerimenti:
                suggerimenti.append(extra)
        
        # Costruzione del report formattato
        report = f"""
        === ANALISI STUDENTE ID: {id_studente} ===
        Data analisi: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        Media voti: {media:.2f}
        Totale voti: {len(voti_list)}
        Voto più alto: {max(voti_list)}
        Voto più basso: {min(voti_list)}
        
        SUGGERIMENTI:
        """
        
        # Aggiunge massimo 5 suggerimenti unici al report
        for i, sugg in enumerate(set(suggerimenti[:5]), 1):  
            report += f"{i}. {sugg}\n"
        
        # Alert per situazioni critiche
        if media < 5.5:
            report += "\n⚠️  ALERT: Media molto bassa. Consigliato colloquio con i genitori."
        
        return report
    
    def analizza_classe(self, classe):
        """
        Analizza le performance di un'intera classe
        Args:
            classe (str): Nome/identificativo della classe
        Returns:
            str: Report con statistiche e raccomandazioni per la classe
        """
        # Recupera tutti gli studenti e filtra per classe
        studenti = self.db.get_studenti()
        classe_studenti = [s for s in studenti if s[4] == classe]  # classe in posizione 4
        
        # Controllo se la classe esiste
        if not classe_studenti:
            return f"Nessuno studente trovato nella classe {classe}"
        
        # Calcola le medie di tutti gli studenti della classe
        medie_classe = []
        for studente in classe_studenti:
            voti = self.db.get_voti_studente(studente[0]) # ID studente in posizione 0
            if voti:
                media = sum(v[3] for v in voti) / len(voti)
                medie_classe.append(media)
        
        # Controllo se ci sono voti disponibili
        if not medie_classe:
            return f"Nessun voto disponibile per la classe {classe}"
        
        # Calcola statistiche aggregate della classe
        report = f"""
        === ANALISI CLASSE: {classe} ===
        Totale studenti: {len(classe_studenti)}
        Media della classe: {sum(medie_classe)/len(medie_classe):.2f}
        Media massima: {max(medie_classe):.2f}
        Media minima: {min(medie_classe):.2f}
        
        RACCOMANDAZIONI PER LA CLASSE:
        """
        
        # Aggiunge raccomandazioni basate sulla media della classe
        media_classe = sum(medie_classe) / len(medie_classe)
        
        if media_classe < 6.0:
            report += "• Organizzare corsi di recupero\n"
            report += "• Valutare metodologie didattiche alternative\n"
        elif media_classe > 7.5:
            report += "• Proporre progetti avanzati\n"
            report += "• Organizzare competizioni tra classi\n"
        
        return report