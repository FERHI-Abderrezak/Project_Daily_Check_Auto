"""
Gestionnaire de base de données pour l'application de génération de rapports FileWatcher
"""

import pandas as pd
import teradatasql
import warnings
from config import TERADATA_CONFIG, SQL_QUERIES

# Supprimer le warning pandas pour les connexions DBAPI2
warnings.filterwarnings('ignore', message='pandas only supports SQLAlchemy connectable.*')


class DatabaseHandler:
    """Classe pour gérer les connexions et requêtes Teradata."""
    
    def __init__(self):
        self.config = TERADATA_CONFIG
        self.queries = SQL_QUERIES
    
    def connect(self):
        """Établit une connexion à Teradata."""
        try:
            connection = teradatasql.connect(
                host=self.config["host"],
                user=self.config["user"],
                password=self.config["password"]
            )
            return connection
        except Exception as e:
            print(f"❌ Erreur de connexion à Teradata : {e}")
            raise
    
    def execute_query(self, query_name):
        """Exécute une requête prédéfinie et retourne un DataFrame."""
        if query_name not in self.queries:
            raise ValueError(f"Requête '{query_name}' non trouvée dans la configuration")
        
        query = self.queries[query_name]
        
        try:
            with self.connect() as con:
                print(f"🗄️ Exécution de la requête : {query_name}")
                df = pd.read_sql(query, con)
                print(f"✅ Requête {query_name} exécutée avec succès - {len(df)} lignes récupérées")
                return df
        except Exception as e:
            print(f"❌ Erreur lors de l'exécution de la requête {query_name} : {e}")
            return pd.DataFrame()  # Retourner un DataFrame vide en cas d'erreur
    
    def get_gap_money_data(self):
        """Récupère les données de GAP SOMME_MONEY."""
        return self.execute_query("gap_money")
    
    def get_gap_grossadd_data(self):
        """Récupère les données de GAP GROSSADD vs VENTES."""
        return self.execute_query("gap_grossadd")
    
    def get_database_storage_data(self):
        """Récupère les données de stockage des bases de données."""
        return self.execute_query("database_storage")
    
    def get_etl_failed_tasks(self):
        """Récupère les tâches ETL échouées pour la date courante."""
        return self.execute_query("etl_failed_tasks")
    
    def get_commercial_data(self):
        """Récupère les données commerciales."""
        return self.execute_query("commercial_data")
    
    def get_all_data(self):
        """Récupère toutes les données nécessaires pour le rapport."""
        print("🗄️ Récupération de toutes les données Teradata...")
        
        data = {
            "gap_money": self.get_gap_money_data(),
            "gap_grossadd": self.get_gap_grossadd_data(),
            "database_storage": self.get_database_storage_data(),
            "etl_failed_tasks": self.get_etl_failed_tasks(),
            "commercial_data": self.get_commercial_data()
        }
        
        # Statistiques de récupération
        total_rows = sum(len(df) for df in data.values())
        success_count = sum(1 for df in data.values() if not df.empty)
        
        print(f"📈 Données récupérées : {success_count}/5 requêtes réussies, {total_rows} lignes au total")
        
        return data
    
    def test_connection(self):
        """Test la connexion à Teradata."""
        try:
            with self.connect() as con:
                # Test simple avec une requête rapide
                test_query = "SELECT CURRENT_DATE as test_date"
                result = pd.read_sql(test_query, con)
                print(f"✅ Test de connexion Teradata réussi - Date serveur : {result.iloc[0]['test_date']}")
                return True
        except Exception as e:
            print(f"❌ Test de connexion Teradata échoué : {e}")
            return False