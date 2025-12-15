"""
Debug script to check the actual FileWatcher log output and fix parsing
"""

from filewatcher_log_handler import FileWatcherLogHandler

def debug_raw_output():
    """Debug the raw output from FileWatcher log analysis."""
    print("🔍 Debugging FileWatcher raw output...")
    
    handler = FileWatcherLogHandler()
    
    try:
        # Get raw analysis
        analysis = handler.analyze_logs('2025-09-29')
        
        print("📄 RAW OUTPUT:")
        print("=" * 80)
        print(analysis.get('raw_output', 'No raw output')[:2000])
        print("=" * 80)
        
        print("\n📊 PARSED SECTIONS:")
        for section, data in analysis.items():
            if section != 'raw_output' and section != 'analysis_date':
                print(f"\n{section}:")
                print(f"  Type: {type(data)}")
                if isinstance(data, dict) and data:
                    for key, value in list(data.items())[:3]:
                        print(f"    {key}: {value}")
                elif not data:
                    print("  (empty)")
        
        print(f"\n📅 Analysis Date: {analysis.get('analysis_date')}")
        
        return analysis
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    debug_raw_output()