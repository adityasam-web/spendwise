from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
from datetime import date

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = "spendwise.db"

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, title TEXT NOT NULL,
            amount REAL NOT NULL, kind TEXT NOT NULL,
            category TEXT NOT NULL, tx_date TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id))""")

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect(url_for("dashboard" if "user_id" in session else "login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        if not name or len(password) < 6:
            flash("Enter your name and a password of at least 6 characters.", "error")
            return redirect(url_for("register"))
        try:
            with db() as con:
                con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                            (name, email, generate_password_hash(password)))
            flash("Account created. Please sign in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("That email is already registered.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], request.form["password"]):
            session["user_id"], session["name"] = user["id"], user["name"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    with db() as con:
        rows = con.execute("""SELECT * FROM transactions WHERE user_id=?
            ORDER BY tx_date DESC, id DESC""", (session["user_id"],)).fetchall()
        income = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE user_id=? AND kind='Income'",
                             (session["user_id"],)).fetchone()[0]
        expense = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE user_id=? AND kind='Expense'",
                              (session["user_id"],)).fetchone()[0]
        categories = con.execute("""SELECT category, SUM(amount) total FROM transactions
            WHERE user_id=? AND kind='Expense' GROUP BY category ORDER BY total DESC""",
                                 (session["user_id"],)).fetchall()
    return render_template("dashboard.html", rows=rows, income=income, expense=expense,
                           balance=income-expense, categories=categories)

@app.route("/add", methods=["POST"])
@login_required
def add_transaction():
    title = request.form["title"].strip()
    try:
        amount = float(request.form["amount"])
        if amount <= 0: raise ValueError()
    except ValueError:
        flash("Enter a valid amount greater than zero.", "error")
        return redirect(url_for("dashboard"))
    kind = request.form["kind"]
    category = request.form["category"]
    tx_date = request.form["tx_date"] or date.today().isoformat()
    if kind not in ("Income", "Expense"):
        flash("Choose a valid transaction type.", "error")
        return redirect(url_for("dashboard"))
    with db() as con:
        con.execute("""INSERT INTO transactions(user_id,title,amount,kind,category,tx_date)
            VALUES(?,?,?,?,?,?)""", (session["user_id"], title, amount, kind, category, tx_date))
    flash("Transaction added successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/delete/<int:transaction_id>", methods=["POST"])
@login_required
def delete_transaction(transaction_id):
    with db() as con:
        con.execute("DELETE FROM transactions WHERE id=? AND user_id=?",
                    (transaction_id, session["user_id"]))
    flash("Transaction deleted.", "success")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
