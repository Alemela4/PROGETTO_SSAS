"""
------------------------------------------------------------------------------
Modello Voto per la gestione dei voti scolastici

Questo file contiene la classe Voto che rappresenta un singolo voto scolastico.
Gestisce le informazioni di un voto: materia, valore, data e studente associato.
Include metodi per la conversione in formati diversi e validazioni.
------------------------------------------------------------------------------
"""

from datetime import datetime

class Voto:
    """
    Classe che rappresenta un voto scolastico.
    Attributi:
        id_voto (int/None): Identificativo unico del voto nel database
        id_studente (int/None): ID dello studente a cui appartiene il voto
        materia (str): Nome della materia (es. "Matematica", "Italiano")
        voto (float): Valore del voto (da 0 a 10)
        data (str): Data del voto in formato "YYYY-MM-DD"
    """
    def __init__(self, id_voto=None, id_studente=None, materia="", voto=0.0, data=None):
        """
        Inizializza un nuovo oggetto Voto.
        Args:
            id_voto (int/None): ID del voto (None per nuovo voto)
            id_studente (int/None): ID dello studente
            materia (str): Nome della materia
            voto (float): Valore del voto (default 0.0)
            data (str/None): Data del voto (None per data corrente)
        """
        self.id_voto = id_voto          # Identificativo del voto nel database
        self.id_studente = id_studente  # Collegamento allo studente
        self.materia = materia          # Nome della materia scolastica
        self.voto = voto                # Valore del voto, convertito a float
        # Se non viene specificata una data, usa la data corrente
        self.data = data if data else datetime.now().strftime("%Y-%m-%d")
    
    def __str__(self):
        """
        Rappresentazione in stringa leggibile del voto.
        Returns:
            str: Stringa formattata "Materia: Voto (Data)"
        Esempio:
            "Matematica: 7.5 (2024-01-15)"
        """
        return f"{self.materia}: {self.voto} ({self.data})"
    
    def to_dict(self):
        """
        Converte l'oggetto Voto in un dizionario.
        Returns:
            dict: Dizionario con tutti gli attributi del voto
        Esempio:
            {
                'id_voto': 1,
                'id_studente': 1,
                'materia': 'Matematica',
                'voto': 7.5,
                'data': '2024-01-15'
            }
        """
        return {
            'id_voto': self.id_voto,
            'id_studente': self.id_studente,
            'materia': self.materia,
            'voto': self.voto,
            'data': self.data
        }
    
    def is_sufficiente(self):
        """
        Verifica se il voto è sufficiente (≥ 6.0).
        Returns:
            bool: True se il voto è sufficiente, False altrimenti 
        Note:
            - La sufficienza è definita a 6.0 nella scuola italiana
            - Voti decimali sono supportati (es. 5.5, 6.25)
        """
        return self.voto >= 6.0