"""
Gestionnaire des données commerciales via Teradata pour l'application de génération de rapports FileWatcher
"""

import pandas as pd
from datetime import datetime, timedelta
from database_handler import DatabaseHandler
from config import TODAY

class CommercialHandler:
    """Classe pour gérer la récupération et le traitement des données commerciales depuis Teradata."""
    
    def __init__(self):
        self.db_handler = DatabaseHandler()
    
    def get_commercial_data(self):
        """Récupère les données commerciales depuis Teradata."""
        try:
            print("📈 Récupération des données commerciales depuis Teradata...")
            df = self.db_handler.execute_query("commercial_data")  # Changed from "commercial_data"
            
            if df.empty:
                print("⚠️ Aucune donnée commerciale trouvée")
                return pd.DataFrame()
            
            # Assurer que les colonnes ont les bons types
            df['KPI_date'] = pd.to_datetime(df['KPI_date'])
            df['PW'] = pd.to_numeric(df['PW'], errors='coerce')
            df['ACT'] = pd.to_numeric(df['ACT'], errors='coerce')
            df['WOW'] = pd.to_numeric(df['WOW'], errors='coerce')
            
            print(f"✅ {len(df)} lignes de données commerciales récupérées")
            if not df.empty:
                print(f"📊 KPIs trouvés: {sorted(df['KPI_ID'].unique().tolist())}")
                print(f"📊 Noms des KPIs: {df['KPI_NAME'].tolist()}")
            return df
            
        except Exception as e:
            print(f"❌ Erreur lors de la récupération des données commerciales : {e}")
        return pd.DataFrame()
    
    def format_commercial_summary(self, df=None):
        """
        Formate les données commerciales en résumé textuel compatible avec le format existant.
        
        Args:
            df (DataFrame, optional): DataFrame des données. Si None, récupère les données.
            
        Returns:
            str: Résumé formaté pour l'inclusion dans le PDF
        """
        if df is None:
            df = self.get_commercial_data()
        
        if df.empty:
            return "❌ Aucune donnée commerciale disponible\n\n"
        
        try:
            # Assurer les bons types
            df['KPI_date'] = pd.to_datetime(df['KPI_date'])
            df['PW'] = pd.to_numeric(df['PW'], errors='coerce')
            df['ACT'] = pd.to_numeric(df['ACT'], errors='coerce')
            df['WOW'] = pd.to_numeric(df['WOW'], errors='coerce')

            # Obtenir la date du rapport (première ligne car toutes les données sont du même jour)
            report_date = df['KPI_date'].iloc[0] if not df.empty else None

            output = f"📈 Rapport Daily Commercial – {report_date.strftime('%d/%m/%Y') if report_date else 'N/A'}\n"
            output += "-" * 80 + "\n"

            # Trier par KPI_ID pour un affichage cohérent
            df_sorted = df.sort_values('KPI_ID')

            # Créer un tableau formaté
            output += f"{'KPI_NAME':<30} {'PW':<15} {'ACT':<15} {'WOW':<15}\n"
            output += "-" * 80 + "\n"

            for _, row in df_sorted.iterrows():
                kpi_name = row['KPI_NAME']
                pw_value = row['PW']
                act_value = row['ACT']
                wow_value = row['WOW']*100

                # Formatage des valeurs
                pw_str = f"{pw_value:,.0f}" if pd.notna(pw_value) and pw_value != 0 else "-"
                act_str = f"{act_value:,.0f}" if pd.notna(act_value) else "N/A"
                
                # Formatage du pourcentage de variation
                wow_str = "N/A"
                if pd.notna(wow_value):
                    arrow = "▲" if wow_value > 0 else "▼" if wow_value < 0 else "→"
                    wow_str = f"{arrow}{wow_value:+.1f}%"

                # Affichage en tableau
                output += f"{kpi_name:<30} {pw_str:<15} {act_str:<15} {wow_str:<15}\n"

            output += "\n📌 Key Observations :\n"
            anomalies = self._detect_anomalies(df)
            if anomalies:
                for anomaly in anomalies:
                    output += f"- {anomaly}\n"
            else:
                output += "- No anomalies detected in recent data\n"

            print("✅ Résumé commercial formaté avec succès")
            return output + "\n"
            
        except Exception as e:
            print(f"❌ Erreur lors du formatage du résumé commercial : {e}")
            return f"❌ Erreur lors du traitement des données commerciales : {str(e)}\n\n"
    
    def _detect_anomalies(self, df):
        """
        Détecte les anomalies dans les données commerciales.
        
        Args:
            df (DataFrame): DataFrame des données commerciales
            
        Returns:
            list: Liste des anomalies détectées
        """
        anomalies = []
        
        try:
            # Analyser chaque KPI individuellement
            for _, row in df.iterrows():
                kpi_name = row['KPI_NAME']
                pw_value = row['PW']
                act_value = row['ACT']
                wow_value = row['WOW']
                
                # Détecter les variations importantes (plus de 20% en valeur absolue)
                if pd.notna(wow_value) and abs(wow_value) > 20:
                    direction = "hausse" if wow_value > 0 else "baisse"
                    anomalies.append(f"Variation importante de {kpi_name}: {direction} de {abs(wow_value):.1f}%")
                
                # Détecter les valeurs nulles ou négatives inattendues
                if pd.notna(act_value) and act_value <= 0:
                    anomalies.append(f"Valeur suspecte pour {kpi_name}: {act_value}")
                
                # Détecter les valeurs manquantes
                if pd.isna(act_value):
                    anomalies.append(f"Valeur manquante pour {kpi_name}")
        
        except Exception as e:
            print(f"⚠️ Erreur lors de la détection d'anomalies : {e}")
        
        return anomalies[:5]  # Limiter à 5 anomalies maximum
    
    def get_kpi_trends(self, days=7):
        """
        Récupère les tendances des KPIs basées sur les données actuelles.
        Note: Avec la nouvelle structure, nous n'avons que les données du jour précédent.
        
        Args:
            days (int): Nombre de jours à analyser (non utilisé avec la nouvelle structure)
            
        Returns:
            dict: Dictionnaire avec les tendances par KPI
        """
        try:
            df = self.get_commercial_data()
            if df.empty:
                return {}
            
            trends = {}
            for _, row in df.iterrows():
                kpi_name = row['KPI_NAME']
                pw_value = row['PW']
                act_value = row['ACT']
                wow_value = row['WOW']
                
                if pd.notna(wow_value):
                    trends[kpi_name] = {
                        'trend_percentage': wow_value,
                        'previous_week': pw_value,
                        'actual': act_value,
                        'direction': 'up' if wow_value > 0 else 'down' if wow_value < 0 else 'stable'
                    }
            
            return trends
            
        except Exception as e:
            print(f"❌ Erreur lors du calcul des tendances : {e}")
            return {}
    
    def test_connection(self):
        """Test la connexion et récupération des données commerciales."""
        try:
            df = self.get_commercial_data()
            if df.empty:
                print("⚠️ Test commercial : Connexion OK mais aucune donnée")
                return False
            else:
                unique_dates = df['KPI_date'].nunique()
                unique_kpis = df['KPI_ID'].nunique()
                print(f"✅ Test commercial réussi : {len(df)} lignes, {unique_dates} dates, {unique_kpis} KPIs")
                return True
        except Exception as e:
            print(f"❌ Test commercial échoué : {e}")
            return False