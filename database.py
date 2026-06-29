import sqlite3
import hashlib
import os
from datetime import datetime

DB_FILE = "platform.db"

def get_connection():
    """Returns a SQLite connection with dict-like row factory."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the SQLite tables for users and activity logging."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            full_name TEXT,
            bio TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create Activity Logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            module_name TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)
    
    conn.commit()
    conn.close()

def hash_password(password: str) -> tuple[str, str]:
    """Hashes a password using PBKDF2 HMAC SHA-256 with a unique random salt."""
    salt = os.urandom(16).hex()
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        bytes.fromhex(salt),
        100000
    ).hex()
    return pwd_hash, salt

def verify_password(password: str, pwd_hash: str, salt: str) -> bool:
    """Verifies a password against its hash and salt."""
    check_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        bytes.fromhex(salt),
        100000
    ).hex()
    return check_hash == pwd_hash

def register_user(username: str, email: str, password: str, full_name: str) -> bool:
    """Registers a new user in the database. Returns True if successful, False if username exists."""
    conn = get_connection()
    cursor = conn.cursor()
    pwd_hash, salt = hash_password(password)
    
    try:
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, salt, full_name, bio) VALUES (?, ?, ?, ?, ?, ?)",
            (username.lower().strip(), email.strip(), pwd_hash, salt, full_name.strip(), "")
        )
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()
        
    return success

def authenticate_user(username: str, password: str) -> dict | None:
    """Authenticates user and returns profile dict if successful, None otherwise."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE username = ?", (username.lower().strip(),))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        user_dict = dict(row)
        if verify_password(password, user_dict['password_hash'], user_dict['salt']):
            return {
                'username': user_dict['username'],
                'email': user_dict['email'],
                'full_name': user_dict['full_name'],
                'bio': user_dict['bio'],
                'created_at': user_dict['created_at']
            }
    return None

def get_user_profile(username: str) -> dict | None:
    """Fetches profile details of a user."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT username, email, full_name, bio, created_at FROM users WHERE username = ?", (username.lower().strip(),))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_user_profile(username: str, email: str, full_name: str, bio: str) -> bool:
    """Updates user profile data."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE users SET email = ?, full_name = ?, bio = ? WHERE username = ?",
            (email.strip(), full_name.strip(), bio.strip(), username.lower().strip())
        )
        conn.commit()
        success = True
    except Exception:
        success = False
    finally:
        conn.close()
    return success

def log_activity(username: str, module_name: str, action: str, details: str = None):
    """Logs user action for usage analytics."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO activity_logs (username, module_name, action, details) VALUES (?, ?, ?, ?)",
            (username.lower().strip(), module_name, action, details)
        )
        conn.commit()
    except Exception as e:
        print(f"Failed to log activity: {e}")
    finally:
        conn.close()

def get_user_usage_stats(username: str) -> dict:
    """Returns analytics data for a specific user."""
    conn = get_connection()
    cursor = conn.cursor()
    
    stats = {}
    username_cleaned = username.lower().strip()
    
    # Total actions logged
    cursor.execute("SELECT COUNT(*) FROM activity_logs WHERE username = ?", (username_cleaned,))
    stats['total_operations'] = cursor.fetchone()[0]
    
    # Operations per module
    cursor.execute(
        "SELECT module_name, COUNT(*) as count FROM activity_logs WHERE username = ? GROUP BY module_name",
        (username_cleaned,)
    )
    module_usage = {row['module_name']: row['count'] for row in cursor.fetchall()}
    stats['module_usage'] = module_usage
    
    # Favorite module (most used)
    if module_usage:
        stats['favorite_module'] = max(module_usage, key=module_usage.get)
    else:
        stats['favorite_module'] = "None Yet"
        
    # Activity history
    cursor.execute(
        "SELECT module_name, action, timestamp FROM activity_logs WHERE username = ? ORDER BY timestamp DESC LIMIT 5",
        (username_cleaned,)
    )
    stats['recent_activity'] = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return stats

def get_system_analytics() -> dict:
    """Returns global/system usage analytics for dashboard visualization."""
    conn = get_connection()
    cursor = conn.cursor()
    
    analytics = {}
    
    # Total users registered
    cursor.execute("SELECT COUNT(*) FROM users")
    analytics['total_users'] = cursor.fetchone()[0]
    
    # Total usage overall
    cursor.execute("SELECT COUNT(*) FROM activity_logs")
    analytics['total_usage'] = cursor.fetchone()[0]
    
    # Usage by module overall (for charts)
    cursor.execute("SELECT module_name, COUNT(*) as count FROM activity_logs GROUP BY module_name")
    analytics['global_module_usage'] = [dict(row) for row in cursor.fetchall()]
    
    # Usage over time (by date)
    cursor.execute(
        "SELECT DATE(timestamp) as log_date, COUNT(*) as count FROM activity_logs GROUP BY log_date ORDER BY log_date ASC LIMIT 30"
    )
    analytics['usage_trends'] = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return analytics

# Initialize database tables on load
init_db()
