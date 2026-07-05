import sqlite3
from datetime import datetime

DB_PATH = 'visionai_users.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_all_users():
    try:
        conn = get_db()
        users = conn.execute(
            'SELECT id, full_name, email, phone, photo, created_at FROM users ORDER BY id DESC'
        ).fetchall()
        conn.close()
        return [dict(u) for u in users]
    except Exception as e:
        return []

def get_user_count():
    try:
        conn = get_db()
        count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        conn.close()
        return count
    except:
        return 0

def delete_user(user_id):
    try:
        conn = get_db()
        conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        return True
    except:
        return False