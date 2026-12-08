from encryption import encrypt_address, decrypt_address
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3

from database import init_db, get_db_connection

app = Flask(__name__)

# Kunci sementara untuk pengembangan lokal
app.secret_key = "toko-online-development-key-change-later"

init_db()


# Memeriksa apakah pengguna sudah login
def login_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return route(*args, **kwargs)
    return wrapper

@app.route("/profile")
@login_required
def profile():
    conn = get_db_connection()

    user = conn.execute(
        """
        SELECT username, email, shipping_address,
               shipping_address_nonce
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    conn.close()

    if not user:
        flash("Data pengguna tidak ditemukan.", "danger")
        return redirect(url_for("login"))

    shipping_address = decrypt_address(
        user["shipping_address"],
        user["shipping_address_nonce"]
    )

    return render_template(
        "profile.html",
        user=user,
        shipping_address=shipping_address
    )

def admin_required(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))

        if session.get("role") != "admin":
            flash("Akses ditolak. Khusus admin.", "danger")
            return redirect(url_for("dashboard"))

        return route(*args, **kwargs)

    return wrapper


# Halaman utama
@app.route("/")
def index():
    conn = get_db_connection()
    products = conn.execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", products=products)



# Registrasi
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        shipping_address = request.form.get(
            "shipping_address", ""
        ).strip()

        # Validasi input
        if not username or not email or not password or not shipping_address:
            flash("Semua kolom wajib diisi.", "danger")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password minimal 8 karakter.", "danger")
            return redirect(url_for("register"))

        # Hash password
        hashed_password = generate_password_hash(
            password,
            method="pbkdf2:sha256"
        )

        # Enkripsi alamat
        encrypted_address, address_nonce = encrypt_address(
            shipping_address
        )

        conn = get_db_connection()

        try:
            conn.execute(
                """
                INSERT INTO users (
                    username, email, password, role,
                    shipping_address, shipping_address_nonce
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    username,
                    email,
                    hashed_password,
                    "user",
                    encrypted_address,
                    address_nonce
                )
            )
            conn.commit()
            flash("Registrasi berhasil. Silakan login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Username atau email sudah digunakan.", "danger")

        finally:
            conn.close()

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            flash("Login berhasil.", "success")

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("dashboard"))

        flash("Username atau password salah.", "danger")

    return render_template("login.html")

@app.route("/products/search")
def search_products():
    keyword = request.args.get("q", "").strip()

    conn = get_db_connection()

    products = conn.execute("""
        SELECT * FROM products
        WHERE name LIKE ? OR description LIKE ?
        ORDER BY id DESC
    """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

    conn.close()

    return render_template(
        "search_products.html",
        products=products,
        keyword=keyword
    )

# Dashboard pengguna
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    total_products = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    total_users = conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        total_products=total_products,
        total_users=total_users
    )

@app.route("/admin/products")
@admin_required
def admin_products():
    conn = get_db_connection()

    products = conn.execute("""
        SELECT * FROM products
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template("admin_products.html", products=products)

@app.route("/admin/products/add", methods=["GET", "POST"])
@admin_required
def add_product():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "").strip()

        if not name or not price or not stock:
            flash("Nama, harga, dan stok wajib diisi.", "danger")
            return redirect(url_for("add_product"))

        try:
            price = float(price)
            stock = int(stock)

            if price < 0 or stock < 0:
                raise ValueError

            conn = get_db_connection()
            conn.execute(
                """
                INSERT INTO users (
                    username, email, password, role,
                    shipping_address, shipping_address_nonce
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    username,
                    email,
                    hashed_password,
                    "user",
                    encrypted_address,
                    address_nonce
                )
            )
            conn.commit()
            conn.close()

            flash("Produk berhasil ditambahkan.", "success")
            return redirect(url_for("admin_products"))

        except ValueError:
            flash("Harga atau stok tidak valid.", "danger")
            return redirect(url_for("add_product"))

    return render_template("add_product.html")

@app.route("/admin/products/edit/<int:product_id>", methods=["GET", "POST"])
@admin_required
def edit_product(product_id):
    conn = get_db_connection()

    product = conn.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        conn.close()
        flash("Produk tidak ditemukan.", "danger")
        return redirect(url_for("admin_products"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "").strip()

        try:
            price = float(price)
            stock = int(stock)

            if not name or price < 0 or stock < 0:
                raise ValueError

            conn.execute("""
                UPDATE products
                SET name = ?, description = ?, price = ?, stock = ?
                WHERE id = ?
            """, (name, description, price, stock, product_id))

            conn.commit()
            conn.close()

            flash("Produk berhasil diperbarui.", "success")
            return redirect(url_for("admin_products"))

        except ValueError:
            flash("Data produk tidak valid.", "danger")

    conn.close()
    return render_template("edit_product.html", product=product)

@app.route("/admin/products/delete/<int:product_id>", methods=["POST"])
@admin_required
def delete_product(product_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM products WHERE id = ?",
        (product_id,)
    )

    conn.commit()
    conn.close()

    flash("Produk berhasil dihapus.", "success")
    return redirect(url_for("admin_products"))

# Logout
@app.route("/logout")
def logout():
    session.clear()
    flash("Kamu sudah logout.", "success")
    return redirect(url_for("index"))


# Pengujian database
@app.route("/test-db")
def test_db():
    conn = get_db_connection()
    result = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    conn.close()

    tables = [row["name"] for row in result]

    return {"status": "success", "tables": tables}


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        ssl_context=("cert.pem", "key.pem")
    )
