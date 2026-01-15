"""
---------------------------------------------------------------------------------------------------
Definizione della classe Studente per la gestione dei dati anagrafici e accademici di uno studente, inclusi voti e calcolo medie.
---------------------------------------------------------------------------------------------------
"""

class Studente:
    """
    Classe che rappresenta uno studente con informazioni anagrafiche,
    voti e metodi per la gestione del profilo accademico.
    """
    def __init__(self, id_studente=None, nome="", cognome="", email="", classe=""):
        """
        Inizializza un oggetto Studente.
        Parametri:
        - id_studente (int/str, opzionale): Identificativo univoco dello studente
        - nome (str): Nome dello studente (default: stringa vuota)
        - cognome (str): Cognome dello studente (default: stringa vuota)
        - email (str): Email dello studente (default: stringa vuota)
        - classe (str): Classe di appartenenza (default: stringa vuota)
        """
        self.id_studente = id_studente # ID univoco dello studente
        self.nome = nome
        self.cognome = cognome
        self.email = email
        self.classe = classe
        self.voti = []                 # Lista per memorizzare i voti
    
    def aggiungi_voto(self, voto):
        """Aggiunge un voto alla lista voti dello studente"""
        self.voti.append(voto)
    
    def calcola_media(self):
        """Calcola la media dei voti"""
        # Se non ci sono voti, restituisce 0 per evitare divisione per zero
        if not self.voti:
            return 0.0
        # Calcola la media aritmetica di tutti i voti
        return sum(self.voti) / len(self.voti)
    
    def __str__(self):
        """
        Restituisce una rappresentazione leggibile dello studente.
        Formato: "Nome Cognome (Classe) - Media: X.XX"
        """
        return f"{self.nome} {self.cognome} ({self.classe}) - Media: {self.calcola_media():.2f}"
    
    def to_dict(self):
        """
        Converte l'oggetto Studente in un dizionario per serializzazione
        o utilizzo in contesti che richiedono dati in formato dizionario.
        Restituisce:
        - dict: Dizionario con tutte le informazioni principali dello studente
        """
        return {
            'id': self.id_studente,
            'nome': self.nome,
            'cognome': self.cognome,
            'email': self.email,
            'classe': self.classe,
            'media': self.calcola_media()
        }