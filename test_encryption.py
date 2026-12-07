
from encryption import encrypt_address, decrypt_address

# Alamat pengujian
alamat = "Jl. Merdeka No. 10, Banda Aceh"

# Enkripsi
ciphertext, nonce = encrypt_address(alamat)

print("Alamat asli:", alamat)
print("Hasil enkripsi:", ciphertext)

# Dekripsi
alamat_asli = decrypt_address(ciphertext, nonce)

print("Hasil dekripsi:", alamat_asli)

# Verifikasi
if alamat == alamat_asli:
    print("Pengujian AES-GCM BERHASIL!")
else:
    print("Pengujian AES-GCM GAGAL!")
