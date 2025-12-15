"""
Debug script pour identifier le problème avec les données commerciales
"""

from outlook_handler import OutlookHandler

def debug_commercial_data():
    """Debug les données commerciales pour identifier le problème."""
    print("🔍 Debug des données commerciales...")
    
    try:
        outlook_handler = OutlookHandler()
        commercial_summary = outlook_handler.get_daily_commercial_summary()
        
        print("📋 TYPE des données commerciales:")
        print(f"Type: {type(commercial_summary)}")
        
        print("\n📄 CONTENU des données commerciales:")
        if isinstance(commercial_summary, str):
            print(f"String (longueur {len(commercial_summary)}):")
            print(commercial_summary[:500])
            if len(commercial_summary) > 500:
                print("... (tronqué)")
        elif isinstance(commercial_summary, list):
            print(f"Liste de {len(commercial_summary)} éléments:")
            for i, item in enumerate(commercial_summary[:5]):
                print(f"  [{i}]: {type(item)} - {str(item)[:100]}")
                if len(str(item)) > 100:
                    print("      ... (tronqué)")
        else:
            print(f"Autre type: {commercial_summary}")
        
        return commercial_summary
        
    except Exception as e:
        print(f"💥 Erreur lors de la récupération des données commerciales: {e}")
        return None

if __name__ == "__main__":
    debug_commercial_data()