
import sqlite3
import bcrypt

DB_PATH = "database/interviewgenie.db"


def register_user(name, email, password):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check whether email already exists
    cursor.execute(
        "SELECT user_id FROM users WHERE email = ?",
        (email,)
    )

    if cursor.fetchone():
        conn.close()
        return False, "Email already registered."

    # Hash the password
    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    # Insert new user
    cursor.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    """, (name, email, hashed_password))

    conn.commit()
    conn.close()

    return True, "Registration successful!"


def login_user(email, password):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, name, password_hash
        FROM users
        WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return None

    stored_hash = user[2].encode("utf-8")

    if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
        return {
            "user_id": user[0],
            "name": user[1],
            "email": email
        }

    return None
