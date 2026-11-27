import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes schema and inserts default admin and demo user if not exists."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    cursor = conn.cursor()
    
    # Run schema if table doesn't exist
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    if not cursor.fetchone():
        if os.path.exists(SCHEMA_PATH):
            with open(SCHEMA_PATH, 'r') as f:
                cursor.executescript(f.read())
                
    # Seed default Admin and User if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_pass = generate_password_hash("Admin@123")
        user_pass = generate_password_hash("Demo@123")
        
        cursor.execute("INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                       ("admin", "admin@fakenews.ai", admin_pass, "admin"))
        cursor.execute("INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                       ("demouser", "demo@fakenews.ai", user_pass, "user"))
        
        cursor.execute("INSERT INTO activity_logs (username, action, details) VALUES (?, ?, ?)",
                       ("system", "System Initialization", "Database created with default admin and demo user."))
        
        conn.commit()
    conn.close()

def log_activity(username, action, details=""):
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO activity_logs (username, action, details) VALUES (?, ?, ?)",
                       (username, action, details))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Log activity error: {e}")
