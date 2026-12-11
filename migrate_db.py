import sqlite3

conn = sqlite3.connect("estamp_app.db")
cur = conn.cursor()

# Check existing columns in users
cur.execute("PRAGMA table_info(users)")
cols = [r[1] for r in cur.fetchall()]
print("Existing users columns:", cols)

# Add new columns if missing
new_cols = [
    ("is_admin",        "INTEGER DEFAULT 0"),
    ("is_active",       "INTEGER DEFAULT 1"),
    ("last_login",      "TEXT"),
    ("login_count",     "INTEGER DEFAULT 0"),
    ("failed_attempts", "INTEGER DEFAULT 0"),
]
for col_name, col_def in new_cols:
    if col_name not in cols:
        cur.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")
        print(f"  Added column: {col_name}")
    else:
        print(f"  Already exists: {col_name}")

# Create audit_log if missing
cur.execute(
    "CREATE TABLE IF NOT EXISTS audit_log ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT,"
    "admin_id INTEGER NOT NULL,"
    "target_user_id INTEGER,"
    "action TEXT NOT NULL,"
    "created_at TEXT DEFAULT (datetime('now')),"
    "FOREIGN KEY (admin_id) REFERENCES users(id),"
    "FOREIGN KEY (target_user_id) REFERENCES users(id))"
)
print("audit_log table ready.")

# Promote first user to admin if no admin exists
cur.execute("SELECT id FROM users WHERE is_admin = 1 LIMIT 1")
if not cur.fetchone():
    cur.execute("SELECT id FROM users ORDER BY id LIMIT 1")
    first = cur.fetchone()
    if first:
        cur.execute("UPDATE users SET is_admin = 1 WHERE id = ?", (first[0],))
        print(f"Promoted user id={first[0]} to admin.")

conn.commit()
conn.close()
print("Migration complete!")
