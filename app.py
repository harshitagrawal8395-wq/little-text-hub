import os, hmac, hashlib
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from openpyxl import Workbook, load_workbook
import razorpay

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-deploying")
EXCEL_FILE = os.environ.get("EXCEL_FILE", "users.xlsx")

def get_sheet():
    if not os.path.exists(EXCEL_FILE):
        wb = Workbook()
        ws = wb.active
        ws.title = "Signups"
        ws.append(["Name", "Email", "Password Hash", "Registered At"])
        wb.save(EXCEL_FILE)
    wb = load_workbook(EXCEL_FILE)
    return wb, wb["Signups"]

def save_user(name, email, password):
    wb, ws = get_sheet()
    ws.append([name, email.lower(), generate_password_hash(password), datetime.utcnow().isoformat()])
    wb.save(EXCEL_FILE)

def find_user(email):
    _, ws = get_sheet()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[1] and row[1].lower() == email.lower():
            return {"name": row[0], "email": row[1], "password_hash": row[2]}
    return None

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "email" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Please complete all fields. Password must be at least 6 characters.")
        elif find_user(email):
            flash("That email is already registered. Please log in.")
        else:
            save_user(name, email, password)
            session["email"] = email
            session["name"] = name
            flash("Your account has been created!")
            return redirect(url_for("dashboard"))
    return render_template("auth.html", mode="signup")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        user = find_user(email) if email else None
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session["email"] = user["email"]
            session["name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect. If you are new, please sign up.")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.route("/about")
def about():
    return render_template("page.html", heading="About Little Text Hub",
                           message="A small, friendly place to explore words, stories and simple text tools. This is a student project made for learning.")

@app.route("/gallery")
def gallery():
    return render_template("page.html", heading="Gallery",
                           message="This is a sample page. Imagine it filled with favourite quotes, short stories and creative writing.")

@app.route("/resources")
def resources():
    return render_template("page.html", heading="Resources",
                           message="A little collection of writing tips, reading ideas and useful links. More content can be added later.")

@app.route("/contact")
def contact():
    return render_template("page.html", heading="Contact",
                           message="Have a question or suggestion? Use the email link below to get in touch.")

def razorpay_client():
    key_id = os.environ.get("RAZORPAY_KEY_ID")
    key_secret = os.environ.get("RAZORPAY_KEY_SECRET")
    if not key_id or not key_secret:
        return None
    return razorpay.Client(auth=(key_id, key_secret))

@app.route("/create-order", methods=["POST"])
@login_required
def create_order():
    client = razorpay_client()
    if client is None:
        return jsonify({"error": "Payment is not configured yet. Add your Razorpay test keys in the hosting environment."}), 503
    try:
        order = client.order.create({
            "amount": 100, "currency": "INR",
            "receipt": "lth_" + str(int(datetime.utcnow().timestamp())),
            "notes": {"customer_email": session["email"]}
        })
        return jsonify({"order_id": order["id"], "key_id": os.environ["RAZORPAY_KEY_ID"]})
    except Exception:
        return jsonify({"error": "Could not create the payment order. Please try again."}), 500

@app.route("/payment-success", methods=["POST"])
@login_required
def payment_success():
    client = razorpay_client()
    if client is None:
        return jsonify({"error": "Payment is not configured."}), 503
    data = request.get_json(silent=True) or {}
    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": data.get("razorpay_order_id"),
            "razorpay_payment_id": data.get("razorpay_payment_id"),
            "razorpay_signature": data.get("razorpay_signature")
        })
        return jsonify({"ok": True, "message": "Thanks! Your ₹1 payment was verified."})
    except Exception:
        return jsonify({"error": "Payment verification failed."}), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
