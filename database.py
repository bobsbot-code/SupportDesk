import sqlite3

DB_NAME = "supportdesk.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_user(name, email, password):
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
        (name, email, password)
    )
    conn.commit()
    conn.close()

def get_user_by_email(email):
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()
    conn.close()
    return user

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open'
        )
    """)
    conn.commit()
    conn.close()

def create_ticket(user_email, subject, description, priority):
    conn = get_connection()
    conn.execute(
        "INSERT INTO tickets (user_email, subject, description, priority, status) VALUES (?, ?, ?, ?, 'Open')",
        (user_email, subject, description, priority)
    )
    conn.commit()
    conn.close()

def get_tickets_for_user(user_email):
    conn = get_connection()
    tickets = conn.execute(
        "SELECT * FROM tickets WHERE user_email = ? ORDER BY id DESC", (user_email,)
    ).fetchall()
    conn.close()
    return tickets