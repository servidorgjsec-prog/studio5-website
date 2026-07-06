from flask import Flask, render_template, request, redirect, url_for, flash
from pathlib import Path
import os
import sqlite3
import smtplib
from email.message import EmailMessage
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "studio5-v10-platinum-professional")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "studio5.db"

PHONE = os.getenv("STUDIO5_PHONE", "+1 (407) 288-4145")
EMAIL = os.getenv("STUDIO5_PUBLIC_EMAIL", "contact@studiofiveservices.com")
WHATSAPP_NUMBER = os.getenv("STUDIO5_WHATSAPP", "14072884145")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "studio5admin")

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
EMAIL_TO = os.getenv("EMAIL_TO", EMAIL)
EMAIL_FROM = os.getenv("EMAIL_FROM", SMTP_USER or EMAIL)

SERVICES = [
    "Interior Design", "Kitchen Remodeling", "Bathroom Remodeling", "Home Remodeling",
    "Painting Services", "Drywall Repair", "Flooring Installation", "Cabinet Installation",
    "Property Maintenance", "Pressure Washing", "Project Management",
]

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS estimates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                service TEXT,
                message TEXT,
                status TEXT DEFAULT 'New',
                created_at TEXT NOT NULL
            )
        """)
        try:
            conn.execute("ALTER TABLE estimates ADD COLUMN status TEXT DEFAULT 'New'")
        except sqlite3.OperationalError:
            pass
        conn.commit()

def send_email_notification(data):
    if not (SMTP_HOST and SMTP_USER and SMTP_PASSWORD and EMAIL_TO):
        print("Email not sent: missing SMTP configuration")
        return False

    msg = EmailMessage()
    msg["Subject"] = f"New Studio 5 Estimate Request - {data.get('name', '')}"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO
    msg.set_content(f"""New estimate request received:

Name: {data.get('name')}
Phone: {data.get('phone')}
Email: {data.get('email')}
Address: {data.get('address')}
Service: {data.get('service')}

Message:
{data.get('message')}

Date: {datetime.now().strftime('%m/%d/%Y %I:%M %p')}
""")

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as exc:
        print("Email send error:", exc)
        return False

@app.route("/health")
def health():
    return {"status": "ok", "app": "studio5"}

@app.route("/")
def index():
    project_dir = BASE_DIR / "static" / "uploads" / "projects"
    project_images = []
    if project_dir.exists():
        project_images = sorted([
            f"uploads/projects/{p.name}"
            for p in project_dir.iterdir()
            if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]
        ])

    return render_template(
        "index.html",
        phone=PHONE,
        email=EMAIL,
        whatsapp_number=WHATSAPP_NUMBER,
        services=SERVICES,
        project_images=project_images
    )

@app.post("/estimate")
def estimate():
    data = {
        "name": request.form.get("name", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "email": request.form.get("email", "").strip(),
        "address": request.form.get("address", "").strip(),
        "service": request.form.get("service", "").strip(),
        "message": request.form.get("message", "").strip(),
    }

    if not data["name"] or not data["phone"]:
        flash("Please enter your name and phone number.", "error")
        return redirect(url_for("index") + "#estimate")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO estimates (name, phone, email, address, service, message, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                data["name"],
                data["phone"],
                data["email"],
                data["address"],
                data["service"],
                data["message"],
                "New",
                datetime.now().isoformat(timespec="seconds")
            )
        )
        conn.commit()

    sent = send_email_notification(data)

    flash(
        "Request sent successfully. We will contact you shortly."
        if sent
        else "Request saved successfully. Email delivery will be activated after email configuration.",
        "success"
    )
    return redirect(url_for("index") + "#estimate")

@app.route("/admin")
def admin():
    password = request.args.get("password", "")
    if password != ADMIN_PASSWORD:
        return "<body style='background:#050505;color:white;font-family:Arial;padding:40px'><h1>Studio 5 Admin</h1><p>Access denied. Use /admin?password=YOUR_PASSWORD</p></body>", 403

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM estimates ORDER BY id DESC").fetchall()

    return render_template("admin.html", rows=rows)

if __name__ == "__main__":
    init_db()
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1"
    )
