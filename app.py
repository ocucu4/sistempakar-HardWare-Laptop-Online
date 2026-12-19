"""Flask entry point for Vercel and local development."""
import os
import re
import secrets
from datetime import datetime, timedelta

import mysql.connector
from flask import Flask, abort, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database_config import connect

app = Flask(__name__, static_folder="public/static", static_url_path="/static")
cloud = os.getenv("VERCEL") == "1"
key = os.getenv("FLASK_SECRET_KEY")
if cloud and (not key or len(key) < 32):
    raise RuntimeError("Atur FLASK_SECRET_KEY minimal 32 karakter di Vercel.")
app.config.update(
    SECRET_KEY=key or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=cloud,
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    MAX_CONTENT_LENGTH=65536,
)


def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.errorhandler(mysql.connector.Error)
def db_error(error):
    app.logger.error("MySQL error %s", error.errno)
    return "Database tidak tersedia. Silakan coba lagi nanti.", 503


@app.template_global()
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


@app.before_request
def validate_form():
    if request.method == "POST":
        expected = session.get("_csrf")
        if not expected or not secrets.compare_digest(
            expected.encode(), request.form.get("_csrf", "").encode()
        ):
            abort(400, "Sesi formulir berakhir. Muat ulang halaman.")


@app.after_request
def private_page(response):
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


def cf_combine(cf1, cf2):
    return cf1 + cf2 * (1 - cf1)


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    def reject(message, status=400):
        return render_template("login.html", error=message), status

    mode = request.form.get("tipe_user")
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    if (mode not in ("baru", "lama") or len(email) > 100
            or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
            or not 1 <= len(password) <= 128):
        return reject("Periksa email dan kata sandi Anda.")

    db = get_db()
    with db.cursor(dictionary=True) as cursor:
        if mode == "baru":
            nama = request.form.get("nama", "").strip()
            telepon = request.form.get("telepon", "").strip()
            if not 1 <= len(nama) <= 100 or not re.fullmatch(r"[+0-9 -]{7,20}", telepon) or len(password) < 10:
                return reject("Periksa nama, telepon, dan kata sandi minimal 10 karakter.")
            try:
                cursor.execute(
                    "INSERT INTO users (email,nama,telepon,password_hash) VALUES (%s,%s,%s,%s)",
                    (email, nama, telepon, generate_password_hash(password)),
                )
                db.commit()
            except mysql.connector.IntegrityError as error:
                db.rollback()
                if error.errno != 1062:
                    raise
                return reject("Pendaftaran gagal. Jika sudah terdaftar, silakan login.", 409)
        else:
            cursor.execute("SELECT email,nama,password_hash FROM users WHERE email=%s", (email,))
            user = cursor.fetchone()
            if not user or not check_password_hash(user["password_hash"], password):
                return reject("Email atau kata sandi salah.", 401)
            email, nama = user["email"], user["nama"]

    session.clear()
    session.permanent = True
    session.update(email=email, nama=nama)
    return redirect(url_for("dashboard"))


# Route 2: Halaman Dashboard
@app.route("/dashboard")
def dashboard():
    if 'email' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # Menarik riwayat tes pengguna dari tabel riwayat_konsultasi & tabel kerusakan
    query = """
        SELECT r.waktu, k.nama_kerusakan AS kerusakan, r.persentase 
        FROM riwayat_konsultasi r
        JOIN kerusakan k ON r.kode_kerusakan = k.kode_kerusakan
        WHERE r.email = %s 
        ORDER BY r.waktu DESC
    """
    cursor.execute(query, (session['email'],))
    riwayat_db = cursor.fetchall()
    
    cursor.close()

    
    user_data = {'riwayat': riwayat_db}
    return render_template("dashboard.html", user=user_data)

# Route 3: Halaman Tes Gejala
@app.route("/tes")
def tes():
    if 'email' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    cursor = db.cursor(dictionary=True)
    # Menarik daftar gejala dari database MySQL
    cursor.execute("SELECT * FROM gejala")
    gejala_db = cursor.fetchall()
    cursor.close()

    
    # Format hasil DB (List) menjadi Dictionary agar cocok dengan kode HTML lama
    gejala_dict = {g['kode_gejala']: g['nama_gejala'] for g in gejala_db}
    
    return render_template("tes.html", gejala=gejala_dict)

# Route 4: Proses Kalkulasi CF
@app.route("/diagnosa", methods=["POST"])
def diagnosa():
    if 'email' not in session:
        return redirect(url_for('login'))

    cf_user = {}
    gejala_terpilih = []
    
    # Menangkap input gejala yang dipilih oleh user dari form HTML
    for key in request.form.keys():
        if key.startswith("cf_"):
            kode = key[3:]
            if request.form[key] not in {"0.2","0.4","0.6","0.8","1.0"} or not kode.isalnum() or len(kode)>5:
                abort(400)
            nilai_cf = float(request.form[key])
            if nilai_cf > 0:
                gejala_terpilih.append(kode)
                cf_user[kode] = nilai_cf

    # Jika user tidak mencentang apa-apa, kembalikan hasil kosong
    if not gejala_terpilih:
        return render_template("hasil.html", hasil=[])

    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # 1. Tarik Aturan CF dari database berdasarkan gejala yang dipilih user
    format_strings = ','.join(['%s'] * len(gejala_terpilih))
    query_aturan = f"SELECT * FROM aturan_cf WHERE kode_gejala IN ({format_strings})"
    cursor.execute(query_aturan, tuple(gejala_terpilih))
    aturan_cf_db = cursor.fetchall()
    
    # 2. Perhitungan Certainty Factor
    hasil_cf = {}
    for a in aturan_cf_db:
        cf_evidence = float(a["cf_pakar"]) * cf_user[a["kode_gejala"]]
        kode_k = a["kode_kerusakan"]
        
        if kode_k not in hasil_cf:
            hasil_cf[kode_k] = cf_evidence
        else:
            hasil_cf[kode_k] = cf_combine(hasil_cf[kode_k], cf_evidence)
            
    terurut = sorted(hasil_cf.items(), key=lambda x: x[1], reverse=True)
    
    # 3. Tarik nama kerusakan dari database MySQL
    cursor.execute("SELECT * FROM kerusakan")
    kerusakan_db = {k['kode_kerusakan']: k['nama_kerusakan'] for k in cursor.fetchall()}
    
    # Susun data hasil untuk dikirim ke HTML
    hasil_akhir = []
    for kode_k, nilai in terurut:
        hasil_akhir.append({
            "kerusakan": kerusakan_db[kode_k],
            "nilai_cf": round(nilai, 4),
            "persentase": round(nilai * 100, 2)
        })

    # 4. Simpan riwayat kerusakan tertinggi ke database
    if hasil_akhir:
        waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        kode_kerusakan_tertinggi = terurut[0][0]
        nilai_cf_tertinggi = terurut[0][1]
        persentase_tertinggi = round(nilai_cf_tertinggi * 100, 2)
        
        cursor.execute("""
            INSERT INTO riwayat_konsultasi (email, waktu, kode_kerusakan, nilai_cf, persentase) 
            VALUES (%s, %s, %s, %s, %s)
        """, (session['email'], waktu_sekarang, kode_kerusakan_tertinggi, nilai_cf_tertinggi, persentase_tertinggi))
        db.commit()

    cursor.close()


    return render_template("hasil.html", hasil=hasil_akhir)

# Route 5: Logout
@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5001")), debug=False)

