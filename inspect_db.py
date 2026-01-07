import sqlite3
import os

db_path = 'data.db'

def inspect_db():
    if not os.path.exists(db_path):
        print(f"Database file not found at {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        
        # Get list of tables
        c.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = c.fetchall()
        
        print(f"Database Structure for: {db_path}\n")
        
        for table_name in tables:
            t = table_name[0]
            if t == 'sqlite_sequence':
                continue
                
            print(f"Table: {t}")
            print("-" * (len(t) + 7))
            
            c.execute(f"PRAGMA table_info({t})")
            columns = c.fetchall()
            # cid, name, type, notnull, dflt_value, pk
            print(f"{'Column':<20} {'Type':<15} {'PK':<5}")
            print("-" * 40)
            for col in columns:
                pk_marker = "YES" if col[5] else ""
                print(f"{col[1]:<20} {col[2]:<15} {pk_marker:<5}")
            print("\n")
            
        conn.close()
        
    except Exception as e:
        print(f"Error inspecting database: {e}")

if __name__ == '__main__':
    inspect_db()
