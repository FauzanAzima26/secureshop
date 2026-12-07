
from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_db_connection

username = input("Username admin: ").strip()
email = input("Email admin: ").strip()
password = getpass("Password admin: ")

if not username or not email or len(password) < 8:
    print("Data tidak valid. Password minimal 8 karakter.")
    raise SystemExit

conn = get_db_connection()

try:
    conn.execute(
        """
        INSERT INTO users (username, email, password, role)
        VALUES (?, ?, ?, ?)
        """,
        (
            username,
            email,
            generate_password_hash(password),
            "admin"
        )
    )

    conn.commit()
    print("Akun admin berhasil dibuat!")

except Exception as error:
    conn.rollback()
    print("Gagal membuat akun:", error)

finally:
    conn.close()
