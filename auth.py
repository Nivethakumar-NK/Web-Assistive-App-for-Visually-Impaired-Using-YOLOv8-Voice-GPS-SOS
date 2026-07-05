import sqlite3
import hashlib
import os
import base64
from datetime import datetime

DB_PATH = 'visionai_users.db'


def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create users table if not exists"""
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name   TEXT    NOT NULL,
            email       TEXT    NOT NULL UNIQUE,
            phone       TEXT    NOT NULL,
            password    TEXT    NOT NULL,
            photo       TEXT,
            created_at  TEXT    NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database initialized!")


def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(full_name, email, phone, password, photo=None):
    """
    Register a new user.
    Returns: (success, message)
    """
    try:
        conn = get_db()

        # Check if email already exists
        existing = conn.execute(
            'SELECT id FROM users WHERE email = ?', (email.lower(),)
        ).fetchone()

        if existing:
            conn.close()
            return False, 'Email already registered. Please login.'

        # Hash password
        hashed = hash_password(password)
        now    = datetime.now().strftime('%d-%m-%Y %H:%M:%S')

        # Save user
        conn.execute(
            '''INSERT INTO users (full_name, email, phone, password, photo, created_at)
               VALUES (?, ?, ?, ?, ?, ?)''',
            (full_name, email.lower(), phone, hashed, photo, now)
        )
        conn.commit()

        # Get new user
        user = conn.execute(
            'SELECT id, full_name, email, phone, photo FROM users WHERE email = ?',
            (email.lower(),)
        ).fetchone()
        conn.close()

        return True, {
            'id':        user['id'],
            'full_name': user['full_name'],
            'email':     user['email'],
            'phone':     user['phone'],
            'photo':     user['photo'],
        }

    except Exception as e:
        return False, str(e)


def login_user(email, password):
    """
    Login user with email and password.
    Returns: (success, message/user_data)
    """
    try:
        conn   = get_db()
        hashed = hash_password(password)

        user = conn.execute(
            'SELECT id, full_name, email, phone, photo FROM users WHERE email = ? AND password = ?',
            (email.lower(), hashed)
        ).fetchone()
        conn.close()

        if not user:
            return False, 'Invalid email or password.'

        return True, {
            'id':        user['id'],
            'full_name': user['full_name'],
            'email':     user['email'],
            'phone':     user['phone'],
            'photo':     user['photo'],
        }

    except Exception as e:
        return False, str(e)


def get_user(user_id):
    """Get user by ID"""
    try:
        conn = get_db()
        user = conn.execute(
            'SELECT id, full_name, email, phone, photo FROM users WHERE id = ?',
            (user_id,)
        ).fetchone()
        conn.close()
        if not user:
            return None
        return dict(user)
    except Exception as e:
        return None


# Initialize DB when module loads
init_db()