"""
--------------------------------------------------------------------------------------------------
Questo file contiene i test unitari per il sistema di gestione studenti.
Testa le funzionalità delle classi Studente, Voto e Registro utilizzando il framework unittest di Python.
--------------------------------------------------------------------------------------------------
"""

import unittest
import sys
import os

# Aggiunge la directory parent al path per importare i moduli
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importa le classi da testare
from student import Studente
from grade import Voto
from register import Registro

class TestStudente(unittest.TestCase):
    """Test case per la classe Studente"""
    def test_studente_creation(self):
        """Test creazione studente con attributi"""
        s = Studente(nome="Mario", cognome="Rossi", email="mario@test.it", classe="5A")
        # Verifica che tutti gli attributi siano stati impostati correttamente
        self.assertEqual(s.nome, "Mario")
        self.assertEqual(s.cognome, "Rossi")
        self.assertEqual(s.email, "mario@test.it")
        self.assertEqual(s.classe, "5A")
    
    def test_aggiungi_voto(self):
        """Test aggiunta voti allo studente"""
        s = Studente(nome="Test", cognome="Studente")
        # Aggiunge due voti
        s.aggiungi_voto(7.5)
        s.aggiungi_voto(8.0)
        # Verifica che i voti siano stati aggiunti correttamente
        self.assertEqual(len(s.voti), 2)
        self.assertEqual(s.voti[0], 7.5)
    
    def test_calcola_media(self):
        """Test calcolo media dei voti"""
        s = Studente(nome="Test", cognome="Studente")
        # Aggiunge tre voti
        s.aggiungi_voto(6.0)
        s.aggiungi_voto(8.0)
        s.aggiungi_voto(7.0)
        # Verifica che la media sia calcolata correttamente (6+8+7)/3 = 7.0
        self.assertEqual(s.calcola_media(), 7.0)
    
    def test_media_zero_voti(self):
        """Test calcolo media quando non ci sono voti"""
        s = Studente()
        # Verifica che la media sia 0.0 quando non ci sono voti
        self.assertEqual(s.calcola_media(), 0.0)

class TestVoto(unittest.TestCase):
    """Test case per la classe Voto"""
    def test_voto_creation(self):
        """Test creazione oggetto Voto"""
        v = Voto(materia="Matematica", voto=7.5)
        # Verifica gli attributi della materia e del voto
        self.assertEqual(v.materia, "Matematica")
        self.assertEqual(v.voto, 7.5)
        # Verifica che la data sia stata automaticamente generata
        self.assertTrue(v.data)  # Data automaticamente generata
    
    def test_is_sufficiente(self):
        """Test verifica se un voto è sufficiente (>=6.0)"""
        v1 = Voto(voto=5.5)
        v2 = Voto(voto=6.0)
        v3 = Voto(voto=8.0)
        
        # Verifica che i metodi restituiscano i valori attesi
        self.assertFalse(v1.is_sufficiente())
        self.assertTrue(v2.is_sufficiente())
        self.assertTrue(v3.is_sufficiente())

class TestRegistro(unittest.TestCase):
    """Test case per la classe Registro"""
    def setUp(self):
        """Setup eseguito prima di ogni test method"""
        self.registro = Registro()
        self.studente1 = Studente(nome="Mario", cognome="Rossi")
        self.studente2 = Studente(nome="Luigi", cognome="Verdi")
    
    def test_aggiungi_studente(self):
        """Test aggiunta studenti al registro"""
        # Aggiunge due studenti al registro
        self.registro.aggiungi_studente(self.studente1)
        self.registro.aggiungi_studente(self.studente2)
        # Verifica che il conteggio degli studenti sia corretto
        self.assertEqual(len(self.registro.studenti), 2)
    
    def test_cerca_studente(self):
        """Test ricerca studenti per nome"""
        # Aggiunge due studenti
        self.registro.aggiungi_studente(self.studente1)
        self.registro.aggiungi_studente(self.studente2)
        
        # Cerca uno studente specifico per nome
        risultati = self.registro.cerca_studente(nome="Mario")
        # Verifica che sia stato trovato solo uno studente con nome "Mario"
        self.assertEqual(len(risultati), 1)
        self.assertEqual(risultati[0].nome, "Mario")
    
    def test_genera_report(self):
        """Test generazione report del registro"""
        # Aggiunge voti agli studenti
        self.studente1.aggiungi_voto(7.0)
        self.studente2.aggiungi_voto(8.0)
        # Aggiunge gli studenti al registro
        self.registro.aggiungi_studente(self.studente1)
        self.registro.aggiungi_studente(self.studente2)
        
        # Genera il report
        report = self.registro.genera_report()
        # Verifica che il report contenga le informazioni attese
        self.assertIn("Totale studenti: 2", report)
        self.assertIn("Media generale:", report)

if __name__ == '__main__':
    """Punto di ingresso per eseguire tutti i test"""
    unittest.main()