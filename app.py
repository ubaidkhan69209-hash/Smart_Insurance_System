from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            role TEXT
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            policy_no TEXT,
            amount TEXT,
            reason TEXT,
            hospital TEXT,
            status TEXT DEFAULT 'Pending',
            officer_note TEXT DEFAULT ''
        )
    ''')

    # Default users
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES ('admin', '123', 'officer')")
        c.execute("INSERT INTO users (username, password, role) VALUES ('khan', 's123', 'policyholder')")

    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = username
            session["role"] = user[3]
            if user[3] == "officer":
                return redirect("/officer-dashboard")
            else:
                return redirect("/dashboard")
        else:
            error = "Invalid credentials!"

    return render_template("login.html", error=error)

# ---------------- POLICYHOLDER DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html", user=session["user"])

# ---------------- NEW CLAIM ----------------
@app.route("/new-claim")
def new_claim():
    if "user" not in session:
        return redirect("/")
    return render_template("new_claim.html")

# ---------------- SUBMIT CLAIM ----------------
@app.route("/submit-claim", methods=["POST"])
def submit_claim():
    if "user" not in session:
        return redirect("/")

    name = request.form["name"]
    policy_no = request.form["policy_no"]
    amount = request.form["amount"]
    reason = request.form["reason"]
    hospital = request.form["hospital"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("INSERT INTO claims (name, policy_no, amount, reason, hospital) VALUES (?, ?, ?, ?, ?)",
              (name, policy_no, amount, reason, hospital))
    conn.commit()
    conn.close()

    return redirect("/track-claims")

# ---------------- TRACK CLAIMS (Policyholder) ----------------
@app.route("/track-claims")
def track_claims():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM claims")
    data = c.fetchall()
    conn.close()

    return render_template("track_claims.html", claims=data, user=session["user"])

# ---------------- OFFICER DASHBOARD ----------------
@app.route("/officer-dashboard")
def officer_dashboard():
    if "user" not in session or session.get("role") != "officer":
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM claims")
    data = c.fetchall()
    conn.close()

    total = len(data)
    pending = sum(1 for d in data if d[6] == "Pending")
    approved = sum(1 for d in data if d[6] == "Approved")
    rejected = sum(1 for d in data if d[6] == "Rejected")

    return render_template("officer_dashboard.html",
                           claims=data, user=session["user"],
                           total=total, pending=pending,
                           approved=approved, rejected=rejected)

# ---------------- UPDATE STATUS ----------------
@app.route("/update-status/<int:claim_id>", methods=["POST"])
def update_status(claim_id):
    if "user" not in session or session.get("role") != "officer":
        return redirect("/")

    status = request.form["status"]
    note = request.form["note"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("UPDATE claims SET status=?, officer_note=? WHERE id=?", (status, note, claim_id))
    conn.commit()
    conn.close()

    return redirect("/officer-dashboard")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
