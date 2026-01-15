"""
------------------------------------------------------------------------------------------------
Questo file contiene la classe MLProcessor per l'analisi predittiva degli studenti.
Implementa due modelli di machine learning:
1. Classificazione (Logistic Regression) - per predire se uno studente sarà promosso o bocciato
2. Clustering (K-Means) - per raggruppare studenti con caratteristiche simili
Inoltre gestisce automaticamente la creazione/caricamento del dataset.
------------------------------------------------------------------------------------------------
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore') 

class MLProcessor:
    def __init__(self, dataset_path="data/dataset_ml.csv"):
        """Inizializza il processore ML con il percorso del dataset"""
        self.dataset_path = dataset_path
        self.df = None                # DataFrame che conterrà i dati
        self.load_or_create_dataset() # Carica o crea il dataset all'inizializzazione
    
    def load_or_create_dataset(self):
        """Carica il dataset se esiste, altrimenti lo crea"""
        try:
            # Assicurati che la cartella data esista
            os.makedirs(os.path.dirname(self.dataset_path), exist_ok=True)
            
            if os.path.exists(self.dataset_path):
                # Controlla se il file non è vuoto
                if os.path.getsize(self.dataset_path) > 0:
                    self.df = pd.read_csv(self.dataset_path)
                    print(f"Dataset caricato: {len(self.df)} righe")
                else:
                    print("File dataset vuoto. Creazione dataset...")
                    self.create_sample_dataset()
            else:
                print("Dataset non trovato. Creazione dataset...")
                self.create_sample_dataset()
                
        except Exception as e:
            print(f"Errore nel caricamento dataset: {e}")
            print("Creazione dataset di esempio...")
            self.create_sample_dataset()
    
    def create_sample_dataset(self):
        """Crea un dataset di esempio per ML con dati sintetici di studenti"""
        np.random.seed(42) # Per riproducibilità
        n_samples = 200    # Numero di studenti nel dataset
        
        # Creazione di dati sintetici per le features
        data = {
            'studente_id': range(1, n_samples + 1),
            'voto_medio': np.random.normal(6.5, 1.5, n_samples).clip(3, 10), # Voti tra 3 e 10
            'assenze': np.random.poisson(8, n_samples),
            'ore_studio_sett': np.random.normal(10, 3, n_samples).clip(0, 20), # Ore di studio settimanali
            'partecipazione': np.random.uniform(0, 1, n_samples), # Percentuale di partecipazione
            'promosso': np.random.choice([0, 1], n_samples, p=[0.3, 0.7]) # Target: 0=bocciato, 1=promosso
        }
        
        # Correlezione logica tra features e target
        for i in range(n_samples):
            # Se voto medio basso O molte assenze -> probabilità più alta di bocciatura
            if data['voto_medio'][i] < 5.5 or data['assenze'][i] > 15:
                data['promosso'][i] = 0 if np.random.random() > 0.2 else 1
            # Se voto alto E buona partecipazione -> probabilità più alta di promozione
            elif data['voto_medio'][i] > 7.5 and data['partecipazione'][i] > 0.6:
                data['promosso'][i] = 1 if np.random.random() > 0.1 else 0
        
        # Creazione del DataFrame
        self.df = pd.DataFrame(data)
        
        # Salva il dataset in formato CSV
        self.df.to_csv(self.dataset_path, index=False)
        print(f"Dataset creato e salvato: {self.dataset_path} ({len(self.df)} righe)")
    
    def classificazione_promossi(self):
        """
        Esegue classificazione binaria per predire se uno studente sarà promosso
        Returns:
            dict: Dizionario con risultati, modello, metriche e feature importance
        """
        if self.df is None or len(self.df) == 0:
            print("Dataset non disponibile. Creazione in corso...")
            self.create_sample_dataset()
        
        # Preparazione features (X) e target (y)
        X = self.df[['voto_medio', 'assenze', 'ore_studio_sett', 'partecipazione']]
        y = self.df['promosso']
        
        # Divisione in training set (80%) e test set (20%)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normalizzazione delle features per migliorare le prestazioni del modello
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Addestramento del modello di regressione logistica
        model = LogisticRegression(random_state=42, max_iter=1000)
        model.fit(X_train_scaled, y_train)
        
        # Predizioni sul test set
        y_pred = model.predict(X_test_scaled)
        
        # Calcolo delle metriche di valutazione
        accuracy = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred)
        
        # Matrice di confusione
        cm = confusion_matrix(y_test, y_pred)
        
        # Importanza delle features (valore assoluto dei coefficienti)
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': np.abs(model.coef_[0])
        }).sort_values('importance', ascending=False)
        
        # Raccolta di tutti i risultati in un dizionario
        results = {
            'accuracy': accuracy,
            'report': report,
            'confusion_matrix': cm,
            'model': model,
            'scaler': scaler,
            'feature_importance': feature_importance,
            'X_test': X_test,
            'y_test': y_test,
            'y_pred': y_pred
        }
        
        return results
    
    def clustering_studenti(self, n_clusters=4):
        """
        Esegue clustering K-Means per raggruppare studenti con caratteristiche simili
        Args:
            n_clusters (int): Numero di cluster da creare
        Returns:
            dict: Risultati del clustering con statistiche e dataframe aggiornato
        """
        if self.df is None or len(self.df) == 0:
            print("Dataset non disponibile. Creazione in corso...")
            self.create_sample_dataset()
        
        # Features utilizzate per il clustering
        X = self.df[['voto_medio', 'assenze', 'ore_studio_sett', 'partecipazione']]
        
        # Normalizzazione delle features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Applicazione dell'algoritmo K-Means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X_scaled)
        
        # Aggiunta delle etichette di cluster al dataframe originale
        self.df['cluster'] = clusters
        
        # Calcolo delle statistiche descrittive per ogni cluster
        cluster_stats = self.df.groupby('cluster').agg({
            'voto_medio': ['mean', 'std', 'count'],
            'assenze': ['mean', 'std'],
            'ore_studio_sett': ['mean', 'std'],
            'partecipazione': ['mean', 'std'],
            'promosso': 'mean' # Percentuale di promossi nel cluster
        }).round(2)
        
        # Assegnazione di nomi descrittivi ai cluster basati sul voto medio
        cluster_names = []
        for i in range(n_clusters):
            cluster_data = self.df[self.df['cluster'] == i]
            avg_grade = cluster_data['voto_medio'].mean()
            if avg_grade >= 8:
                cluster_names.append(f"Eccellenti (Cluster {i})")
            elif avg_grade >= 6.5:
                cluster_names.append(f"Buoni (Cluster {i})")
            elif avg_grade >= 5:
                cluster_names.append(f"Medi (Cluster {i})")
            else:
                cluster_names.append(f"Da migliorare (Cluster {i})")
        
        # Raccolta dei risultati in un dizionario
        results = {
            'clusters': clusters,
            'cluster_names': cluster_names,
            'centroids': kmeans.cluster_centers_, # Centroidi dei cluster
            'cluster_stats': cluster_stats,
            'model': kmeans,
            'scaler': scaler,
            'df_with_clusters': self.df
        }
        
        return results
    
    def visualizza_clustering(self, results=None):
        """
        Crea visualizzazioni grafiche dei risultati del clustering
        Args:
            results (dict, optional): Risultati del clustering. Se None, esegue clustering
        """
        if results is None:
            results = self.clustering_studenti()
        
        if results is None:
            return
        
        df = results['df_with_clusters']
        cluster_names = results['cluster_names']
        
        # Configurazione della figura con 3 subplot
        plt.figure(figsize=(15, 5))
        
        # Subplot 1: Scatter plot Voto medio vs Assenze
        plt.subplot(1, 3, 1)
        scatter1 = plt.scatter(df['voto_medio'], df['assenze'], 
                              c=df['cluster'], cmap='viridis', alpha=0.7, s=50)
        plt.xlabel('Voto Medio')
        plt.ylabel('Assenze')
        plt.title('Clustering: Voto Medio vs Assenze')
        plt.colorbar(scatter1, label='Cluster')
        
        # Subplot 2: Scatter plot Ore studio vs Partecipazione
        plt.subplot(1, 3, 2)
        scatter2 = plt.scatter(df['ore_studio_sett'], df['partecipazione'], 
                              c=df['cluster'], cmap='plasma', alpha=0.7, s=50)
        plt.xlabel('Ore Studio Settimanali')
        plt.ylabel('Partecipazione (%)')
        plt.title('Clustering: Ore Studio vs Partecipazione')
        plt.colorbar(scatter2, label='Cluster')
        
        # Subplot 3: Bar plot delle statistiche dei cluster
        plt.subplot(1, 3, 3)
        stats_summary = df.groupby('cluster')['voto_medio'].agg(['mean', 'count'])
        colors = ['green', 'blue', 'orange', 'red'][:len(stats_summary)]
        bars = plt.bar(range(len(stats_summary)), stats_summary['mean'], 
                      color=colors, alpha=0.7)
        
        # Aggiunta di etichette alle barre
        for i, (bar, count) in enumerate(zip(bars, stats_summary['count'])):
            # Numero di studenti sopra la barra
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    f'{count} studenti', ha='center', va='bottom')
            # Nome del cluster sotto la barra
            plt.text(bar.get_x() + bar.get_width()/2, -0.5,
                    cluster_names[i] if i < len(cluster_names) else f'Cluster {i}',
                    ha='center', va='top', rotation=45)
        
        plt.xlabel('Cluster')
        plt.ylabel('Voto Medio')
        plt.title('Statistiche per Cluster')
        plt.ylim(0, 10)
        plt.tight_layout()
        
        # Salvataggio del grafico come immagine
        plt.savefig('data/clustering_plot.png', dpi=100, bbox_inches='tight')
        print("Grafico salvato in: data/clustering_plot.png")
        plt.show()
    
    def predici_studente(self, model, scaler, features):
        """
        Predice l'esito per un singolo studente dato il modello addestrato
        Args:
            model: Modello di classificazione addestrato
            scaler: Scaler usato per la normalizzazione
            features (list): Lista di features dello studente [voto_medio, assenze, ore_studio_sett, partecipazione]
        Returns:
            dict: Risultati della predizione con probabilità
        """
        # Normalizzazione delle features del singolo studente
        features_scaled = scaler.transform([features])
        # Predizione e probabilità
        prediction = model.predict(features_scaled)
        probability = model.predict_proba(features_scaled)
        
        return {
            'predizione': 'PROMOSSO' if prediction[0] == 1 else 'BOCCIATO',
            'probabilità_promosso': probability[0][1] * 100,
            'probabilità_bocciato': probability[0][0] * 100,
            'features': features
        }
    
    def get_dataset_info(self):
        """
        Restituisce informazioni statistiche sul dataset
        Returns:
            str: Stringa formattata con informazioni dettagliate del dataset
        """
        if self.df is None:
            return "Dataset non caricato"
        
        info = f"""
        === INFORMAZIONI DATASET ===
        Righe totali: {len(self.df)}
        Colonne: {', '.join(self.df.columns)}
        
        Statistiche principali:
        • Voto medio: {self.df['voto_medio'].mean():.2f} (±{self.df['voto_medio'].std():.2f})
        • Assenze medie: {self.df['assenze'].mean():.2f}
        • Ore studio settimanali medie: {self.df['ore_studio_sett'].mean():.2f}
        • Percentuale promossi: {(self.df['promosso'].mean() * 100):.1f}%
        
        Distribuzione voti:
        {self.df['voto_medio'].describe().to_string()}
        """
        return info