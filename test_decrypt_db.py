from database import get_db_connection
from encryption import decrypt_address

conn = get_db_connection()

user = conn.execute(
    """
    SELECT shipping_address, shipping_address_nonce
    FROM users
    WHERE username = ?
    """,
    ("eee",)
).fetchone()

conn.close()

if user:
    alamat_asli = decrypt_address(
        user["shipping_address"],
        user["shipping_address_nonce"]
    )

    print("Alamat hasil dekripsi:", alamat_asli)
else:
    print("Pengguna tidak ditemukan.")
