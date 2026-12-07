
import sqlite3
import os

DATABASE = os.path.join("instance", "tokoOnline.db")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn



def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Memeriksa apakah kolom alamat sudah tersedia
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(users)").fetchall()
    ]

    if "shipping_address" not in columns:
        conn.execute(
            "ALTER TABLE users ADD COLUMN shipping_address TEXT"
        )

    if "shipping_address_nonce" not in columns:
        conn.execute(
            "ALTER TABLE users ADD COLUMN shipping_address_nonce TEXT"
        )

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database berhasil dibuat!")
