"""
Debug script pour vérifier le format des données FileWatcher
"""

def debug_filewatcher_format():
    """Debug le format des données FileWatcher pour identifier la structure."""
    print("🔍 Debug du format des données FileWatcher...")
    
    # Simuler les données comme elles seraient renvoyées par FileWatcher
    fake_alerts = {
        'missing_files': {'Subject1': ['message1', 'message2']},
        'missing_sequences': {'Subject2': ['sequence info']},
        'load_errors': {'Error1': ['error message 1', 'error message 2']},
        'other_alerts': {'Alert1': ['alert message']}
    }
    
    print("📋 Structure des alertes:")
    for section, data in fake_alerts.items():
        print(f"\n{section}:")
        print(f"  Type: {type(data)}")
        if data:
            for key, value in data.items():
                print(f"    {key}: {type(value)} = {value}")
    
    # Test d'extraction des informations pour PDF
    print("\n📄 Test d'extraction pour PDF:")
    for key, entries in fake_alerts['load_errors'].items():
        print(f"Key: {key}")
        print(f"Entries type: {type(entries)}")
        print(f"Entries value: {entries}")
        
        if isinstance(entries, list):
            print("  -> C'est une liste, pas des tuples (hour, message)")
            print(f"  -> Premier élément: {entries[0] if entries else 'N/A'}")
        else:
            print("  -> Pas une liste")

if __name__ == "__main__":
    debug_filewatcher_format()