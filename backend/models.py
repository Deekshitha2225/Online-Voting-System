import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_NAME = "database.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS admins(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS candidates(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            party TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS votes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            candidate_id INTEGER
        )
    """)

    conn.commit()
    conn.close()

# ---------- USERS ----------
def register_user(username, password):
    conn = get_connection()
    cur = conn.cursor()
    hashed = generate_password_hash(password)
    try:
        cur.execute("INSERT INTO users(username,password) VALUES (?,?)", (username, hashed))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def login_user(username, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cur.fetchone()
    conn.close()
    if user and check_password_hash(user[2], password):
        return user
    return None

# ---------- ADMIN ----------
def register_admin(username, password):
    conn = get_connection()
    cur = conn.cursor()
    hashed = generate_password_hash(password)
    try:
        cur.execute("INSERT INTO admins(username,password) VALUES (?,?)", (username, hashed))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def login_admin(username, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM admins WHERE username=?", (username,))
    admin = cur.fetchone()
    conn.close()
    if admin and check_password_hash(admin[2], password):
        return admin
    return None

# ---------- CANDIDATES ----------
def add_candidate(name, party):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO candidates(name,party) VALUES (?,?)", (name, party))
    conn.commit()
    conn.close()

def get_candidates():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM candidates")
    data = cur.fetchall()
    conn.close()
    return data

def get_candidate_by_id(cid):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM candidates WHERE id=?", (cid,))
    data = cur.fetchone()
    conn.close()
    return data

def update_candidate(cid, name, party):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE candidates SET name=?, party=? WHERE id=?", (name, party, cid))
    conn.commit()
    conn.close()

def delete_candidate(cid):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM candidates WHERE id=?", (cid,))
    conn.commit()
    conn.close()

# ---------- VOTING ----------
def has_voted(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM votes WHERE user_id=?", (user_id,))
    data = cur.fetchone()
    conn.close()
    return data is not None

def cast_vote(user_id, candidate_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO votes(user_id,candidate_id) VALUES (?,?)", (user_id, candidate_id))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

# ---------- PRIVACY SAFE ----------
def get_voters():  # Only usernames, not who they voted
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT users.username
        FROM votes
        JOIN users ON votes.user_id = users.id
    """)
    data = cur.fetchall()
    conn.close()
    return data

def get_vote_counts():  # Only totals
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT candidates.name, candidates.party, COUNT(votes.candidate_id)
        FROM candidates
        LEFT JOIN votes ON candidates.id = votes.candidate_id
        GROUP BY candidates.id
    """)
    data = cur.fetchall()
    conn.close()
    return data
