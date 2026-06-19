from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date, timedelta
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

# MySQL config from environment variables
app.config["MYSQL_HOST"]     = os.environ.get("MYSQL_HOST", "localhost")
app.config["MYSQL_USER"]     = os.environ.get("MYSQL_USER", "root")
app.config["MYSQL_PASSWORD"] = os.environ.get("MYSQL_PASSWORD", "")
app.config["MYSQL_DB"]       = os.environ.get("MYSQL_DB", "nightshift")
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)

HABITS = [
    "water","sleep","exercise","eggs","fruit",
    "brush","facewash","posture","stretch","feet",
    "hairoil","hairwash"
]

# ── Auth decorator ──
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login_page"))
        return f(*args, **kwargs)
    return decorated

# ── Init DB ──
def init_db():
    cur = mysql.connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            entry_date DATE NOT NULL,
            water TINYINT(1) DEFAULT 0,
            sleep TINYINT(1) DEFAULT 0,
            exercise TINYINT(1) DEFAULT 0,
            eggs TINYINT(1) DEFAULT 0,
            fruit TINYINT(1) DEFAULT 0,
            brush TINYINT(1) DEFAULT 0,
            facewash TINYINT(1) DEFAULT 0,
            posture TINYINT(1) DEFAULT 0,
            stretch TINYINT(1) DEFAULT 0,
            feet TINYINT(1) DEFAULT 0,
            hairoil TINYINT(1) DEFAULT 0,
            hairwash TINYINT(1) DEFAULT 0,
            notes TEXT DEFAULT NULL,
            UNIQUE KEY unique_user_date (user_id, entry_date),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    mysql.connection.commit()
    cur.close()

# ── Pages ──
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login_page"))

@app.route("/login")
def login_page():
    return render_template("auth.html", mode="login")

@app.route("/register")
def register_page():
    return render_template("auth.html", mode="register")

@app.route("/app")
@login_required
def dashboard():
    return render_template("app.html", user_name=session["user_name"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))

# ── Auth API ──
@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    name  = data.get("name","").strip()
    email = data.get("email","").strip().lower()
    pwd   = data.get("password","")
    if not name or not email or not pwd:
        return jsonify({"error": "All fields required"}), 400
    if len(pwd) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            return jsonify({"error": "Email already registered"}), 400
        hashed = generate_password_hash(pwd)
        cur.execute("INSERT INTO users (name, email, password) VALUES (%s,%s,%s)", (name, email, hashed))
        mysql.connection.commit()
        user_id = cur.lastrowid
        cur.close()
        session["user_id"]   = user_id
        session["user_name"] = name
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/login", methods=["POST"])
def login():
    data  = request.json
    email = data.get("email","").strip().lower()
    pwd   = data.get("password","")
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT id, name, password FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()
        if not user or not check_password_hash(user["password"], pwd):
            return jsonify({"error": "Invalid email or password"}), 401
        session["user_id"]   = user["id"]
        session["user_name"] = user["name"]
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ── Entry API ──
@app.route("/api/entry/<string:entry_date>", methods=["GET"])
@login_required
def get_entry(entry_date):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM entries WHERE user_id=%s AND entry_date=%s",
                (session["user_id"], entry_date))
    row = cur.fetchone()
    cur.close()
    return jsonify(row or {})

@app.route("/api/entry/<string:entry_date>", methods=["POST"])
@login_required
def save_entry(entry_date):
    data = request.json
    uid  = session["user_id"]
    vals = [int(bool(data.get(h, 0))) for h in HABITS]
    notes = data.get("notes", "")
    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            INSERT INTO entries (user_id, entry_date, water, sleep, exercise, eggs, fruit,
                brush, facewash, posture, stretch, feet, hairoil, hairwash, notes)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                water=%s, sleep=%s, exercise=%s, eggs=%s, fruit=%s,
                brush=%s, facewash=%s, posture=%s, stretch=%s, feet=%s,
                hairoil=%s, hairwash=%s, notes=%s
        """, [uid, entry_date] + vals + [notes] + vals + [notes])
        mysql.connection.commit()
        cur.close()
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/history")
@login_required
def get_history():
    days = int(request.args.get("days", 30))
    start = date.today() - timedelta(days=days)
    cur = mysql.connection.cursor()
    cur.execute("""SELECT * FROM entries WHERE user_id=%s AND entry_date >= %s
                   ORDER BY entry_date DESC""", (session["user_id"], start))
    rows = cur.fetchall()
    cur.close()
    # Convert date objects to string
    for r in rows:
        r["entry_date"] = str(r["entry_date"])
    return jsonify(rows)

@app.route("/api/stats")
@login_required
def get_stats():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM entries WHERE user_id=%s ORDER BY entry_date DESC",
                (session["user_id"],))
    rows = cur.fetchall()
    cur.close()
    for r in rows:
        r["entry_date"] = str(r["entry_date"])
    return jsonify(rows)

if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=False)
