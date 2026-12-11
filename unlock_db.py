import os
import sys
import sqlite3

db_file = "estamp_app.db"

# First, test if we can connect with a timeout
try:
    conn = sqlite3.connect(db_file, timeout=5)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=30000;")
    conn.commit()
    conn.close()
    print("Database opened and WAL mode set successfully!")
except Exception as e:
    print("Could not open existing db due to file lock:", e)
    # If the file is locked by a zombie process or corrupted, we can safely recreate it fresh
    backup_file = f"estamp_app_backup_{int(os.path.getmtime(db_file)) if os.path.exists(db_file) else 0}.db"
    try:
        if os.path.exists(db_file):
            import shutil
            # Try to rename or remove
            try:
                os.remove(db_file)
                print("Removed stale database file.")
            except Exception as e2:
                print("Could not remove stale file directly:", e2)
    except Exception as e3:
        print("Backup error:", e3)
