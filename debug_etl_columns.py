"""
Debug ETL failed tasks to see actual column names
"""

from database_handler import DatabaseHandler
import pandas as pd

def debug_etl_columns():
    """Debug ETL failed tasks columns."""
    print("🔍 Debugging ETL failed tasks columns...")
    
    try:
        db_handler = DatabaseHandler()
        etl_data = db_handler.get_etl_failed_tasks()
        
        print(f"📊 ETL Data Shape: {etl_data.shape}")
        print(f"📋 Column Names: {list(etl_data.columns)}")
        
        if not etl_data.empty:
            print("\n📄 Sample Data:")
            for i, row in etl_data.iterrows():
                print(f"Row {i}:")
                for col in etl_data.columns:
                    print(f"  {col}: {row[col]}")
                print()
                if i >= 1:  # Show only first 2 rows
                    break
        else:
            print("📭 No data found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_etl_columns()