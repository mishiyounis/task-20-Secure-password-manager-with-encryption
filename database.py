import sqlite3
from encryption import encrypt_password, decrypt_password

DB_NAME = "passwords.db"

def init_database():
    """Initialize the database and create table if not exists"""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(website, username)
            )
        ''')
        
        # Create master password table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master (
                id INTEGER PRIMARY KEY,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

def add_password(website, username, password):
    """Add a new password entry"""
    with sqlite3.connect(DB_NAME) as conn:
        encrypted = encrypt_password(password)
        conn.execute('''
            INSERT INTO passwords (website, username, encrypted_password)
            VALUES (?, ?, ?)
        ''', (website, username, encrypted))
        return True

def get_all_passwords():
    """Get all password entries"""
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(
            "SELECT id, website, username, created_at, updated_at FROM passwords ORDER BY website"
        )]

def get_password_by_id(password_id):
    """Get a single password entry by ID"""
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        return dict(conn.execute(
            "SELECT * FROM passwords WHERE id = ?", (password_id,)
        ).fetchone() or {})

def search_passwords(keyword):
    """Search passwords by website or username"""
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        keyword = f"%{keyword}%"
        return [dict(row) for row in conn.execute(
            "SELECT id, website, username, created_at FROM passwords WHERE website LIKE ? OR username LIKE ? ORDER BY website",
            (keyword, keyword)
        )]

def update_password(password_id, new_password):
    """Update an existing password"""
    with sqlite3.connect(DB_NAME) as conn:
        encrypted = encrypt_password(new_password)
        conn.execute('''
            UPDATE passwords 
            SET encrypted_password = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = ?
        ''', (encrypted, password_id))
        return True

def delete_password(password_id):
    """Delete a password entry"""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM passwords WHERE id = ?", (password_id,))
        return True

def get_decrypted_password(password_id):
    """Get decrypted password for display"""
    entry = get_password_by_id(password_id)
    if entry:
        return decrypt_password(entry['encrypted_password'])
    return None

def set_master_password(password):
    """Set master password (hash it)"""
    import hashlib
    with sqlite3.connect(DB_NAME) as conn:
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        # Clear existing master password
        conn.execute("DELETE FROM master")
        conn.execute("INSERT INTO master (id, password_hash) VALUES (1, ?)", (password_hash,))
        return True

def verify_master_password(password):
    """Verify master password"""
    import hashlib
    with sqlite3.connect(DB_NAME) as conn:
        result = conn.execute("SELECT password_hash FROM master WHERE id = 1").fetchone()
        if result:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            return result[0] == password_hash
        return False

def is_master_password_set():
    """Check if master password is set"""
    with sqlite3.connect(DB_NAME) as conn:
        result = conn.execute("SELECT COUNT(*) FROM master").fetchone()
        return result[0] > 0

def get_stats():
    """Get statistics about stored passwords"""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM passwords")
        total = cursor.fetchone()[0]
        return {'total': total}