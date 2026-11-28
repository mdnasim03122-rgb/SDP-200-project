import os
import re
from datetime import datetime, timezone
from urllib.parse import urlparse

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, url_for, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from sqlalchemy import text
from wtforms import StringField, TextAreaField, SelectField, HiddenField
from wtforms.validators import DataRequired, Length, Optional, ValidationError

load_dotenv()
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

HOME_PACKAGES = [
    {"name": "Songram 1", "speed": "20 Mbps", "price": 525},
    {"name": "Somvabona 2", "speed": "30 Mbps", "price": 683},
    {"name": "Anando 3", "speed": "40 Mbps", "price": 840},
    {"name": "Ullash 4", "speed": "70 Mbps", "price": 1050},
    {"name": "Hallor 5", "speed": "120 Mbps", "price": 1575},
    {"name": "Durbar (Public IP)", "speed": "150 Mbps", "price": 2100},
]

CORPORATE_FEATURES = [
    "Dedicated Bandwidth (1:1)",
    "Static Public IP",
    "Business Priority Support",
    "24/7 Technical Support",
]

CORPORATE_PACKAGES = [
    {"name": "Corporate 20", "speed": "20 Mbps", "price": 5000},
    {"name": "Corporate 50", "speed": "50 Mbps", "price": 8000},
    {"name": "Corporate 100", "speed": "100 Mbps", "price": 12000},
    {"name": "Corporate 150", "speed": "150 Mbps", "price": 16000},
    {"name": "Corporate 200", "speed": "200 Mbps", "price": 20000},
]

ALL_PACKAGES = (
    [{"type": "Home", **p} for p in HOME_PACKAGES]
    + [{"type": "Corporate", **p} for p in CORPORATE_PACKAGES]
)
PACKAGE_LOOKUP = {
    f"{p['type']} | {p['name']} ({p['speed']})": p for p in ALL_PACKAGES
}

def normalize_database_url(url):
    if url and url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url and url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url

database_url = normalize_database_url(os.environ.get("DATABASE_URL", "").strip())
if os.environ.get("APP_ENV") == "production" and not database_url:
    raise RuntimeError(
        "DATABASE_URL is required in production. Configure a managed PostgreSQL database."
    )

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or "local-development-key-change-before-deploy",
    SQLALCHEMY_DATABASE_URI=database_url or f"sqlite:///{os.path.join(BASE_DIR, 'portal_local.db')}",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True, "pool_recycle": 300},
    WTF_CSRF_TIME_LIMIT=3600,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("APP_ENV") == "production",
    MAX_CONTENT_LENGTH=1 * 1024 * 1024,
)

db = SQLAlchemy(app)
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri=os.environ.get("RATELIMIT_STORAGE_URI", "memory://"),
)

def validate_phone(form, field):
    digits = re.sub(r"\D", "", field.data or "")
    if not 10 <= len(digits) <= 15:
        raise ValidationError("সঠিক মোবাইল নম্বর দিন (১০–১৫টি digit)।")

class ConnectionRequest(db.Model):
    __tablename__ = "connection_requests"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(25), nullable=False)
    address = db.Column(db.String(600), nullable=False)
    package_type = db.Column(db.String(30), nullable=False)
    package_name = db.Column(db.String(120), nullable=False)
    note = db.Column(db.String(1000), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="New")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

class Complaint(db.Model):
    __tablename__ = "complaints"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(60), nullable=False, index=True)
    phone = db.Column(db.String(25), nullable=False)
    complaint_type = db.Column(db.String(80), nullable=False)
    details = db.Column(db.String(2500), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="New")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

class ConnectionForm(FlaskForm):
    full_name = StringField("আপনার নাম", validators=[DataRequired(message="আপনার নাম লিখুন।"), Length(max=120)])
    phone = StringField("মোবাইল নম্বর", validators=[DataRequired(message="মোবাইল নম্বর লিখুন।"), Length(max=25), validate_phone])
    address = TextAreaField("সংযোগের ঠিকানা", validators=[DataRequired(message="ঠিকানা লিখুন।"), Length(max=600)])
    package = SelectField("পছন্দের প্যাকেজ", choices=[], validators=[DataRequired(message="একটি প্যাকেজ নির্বাচন করুন।")])
    note = TextAreaField("অতিরিক্ত তথ্য (ঐচ্ছিক)", validators=[Optional(), Length(max=1000)])
    website = HiddenField()

class ComplaintForm(FlaskForm):
    customer_id = StringField("Customer ID", validators=[DataRequired(message="Customer ID লিখুন।"), Length(max=60)])
    phone = StringField("মোবাইল নম্বর", validators=[DataRequired(message="মোবাইল নম্বর লিখুন।"), Length(max=25), validate_phone])
    complaint_type = SelectField(
        "অভিযোগের ধরন",
        choices=[
            ("Internet Not Working", "ইন্টারনেট সংযোগ নেই"),
            ("Slow Internet", "ইন্টারনেট ধীরগতির"),
            ("Frequent Disconnection", "বারবার সংযোগ বিচ্ছিন্ন হচ্ছে"),
            ("ONU / Router Problem", "ONU / Router সমস্যা"),
            ("Billing / Payment", "বিল / পেমেন্ট সংক্রান্ত"),
            ("Other", "অন্যান্য"),
        ],
        validators=[DataRequired(message="অভিযোগের ধরন নির্বাচন করুন।")],
    )
    details = TextAreaField("সমস্যার বিস্তারিত", validators=[DataRequired(message="সমস্যার বিস্তারিত লিখুন।"), Length(min=8, max=2500)])
    website = HiddenField()

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; "
        "script-src 'self' 'unsafe-inline'; form-action 'self'; frame-ancestors 'self'; base-uri 'self'"
    )
    return response

@app.get("/")
def home():
    connection_form = ConnectionForm()
    connection_form.package.choices = [
        (key, f"{p['type']} — {p['name']} · {p['speed']} · ৳{p['price']:,}/মাস")
        for key, p in PACKAGE_LOOKUP.items()
    ]
    complaint_form = ComplaintForm()
    return render_template(
        "index.html",
        home_packages=HOME_PACKAGES,
        corporate_packages=CORPORATE_PACKAGES,
        corporate_features=CORPORATE_FEATURES,
        connection_form=connection_form,
        complaint_form=complaint_form,
    )

@app.post("/connection")
@limiter.limit("10 per hour")
def submit_connection():
    form = ConnectionForm()
    form.package.choices = [(key, key) for key in PACKAGE_LOOKUP.keys()]
    if form.website.data:
        return redirect(url_for("home") + "#connection")
    if form.validate_on_submit():
        selected = PACKAGE_LOOKUP.get(form.package.data)
        if not selected:
            flash("সঠিক প্যাকেজ নির্বাচন করুন।", "error")
            return redirect(url_for("home") + "#connection")
        record = ConnectionRequest(
            full_name=form.full_name.data.strip(),
            phone=form.phone.data.strip(),
            address=form.address.data.strip(),
            package_type=selected["type"],
            package_name=f"{selected['name']} ({selected['speed']})",
            note=(form.note.data or "").strip(),
        )
        db.session.add(record)
        db.session.commit()
        flash("আপনার New Connection Request সফলভাবে জমা হয়েছে। আমাদের টিম প্রয়োজন অনুযায়ী যোগাযোগ করবে।", "success")
    else:
        flash("তথ্যগুলো ঠিকভাবে পূরণ করুন। মোবাইল নম্বর ও ঠিকানা যাচাই করুন।", "error")
    return redirect(url_for("home") + "#connection")

@app.post("/complaint")
@limiter.limit("10 per hour")
def submit_complaint():
    form = ComplaintForm()
    if form.website.data:
        return redirect(url_for("home") + "#complaint")
    if form.validate_on_submit():
        record = Complaint(
            customer_id=form.customer_id.data.strip(),
            phone=form.phone.data.strip(),
            complaint_type=form.complaint_type.data,
            details=form.details.data.strip(),
        )
        db.session.add(record)
        db.session.commit()
        flash("আপনার Complaint সফলভাবে জমা হয়েছে। DOUR INTERNET টিম বিষয়টি পর্যালোচনা করবে।", "success")
    else:
        flash("অভিযোগ জমা দিতে Customer ID, সঠিক ফোন নম্বর এবং সব প্রয়োজনীয় তথ্য দিন।", "error")
    return redirect(url_for("home") + "#complaint")

@app.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify(status="ok", database="connected"), 200
    except Exception:
        db.session.rollback()
        return jsonify(status="error", database="unavailable"), 503

@app.errorhandler(429)
def too_many_requests(_error):
    flash("অল্প সময়ে অনেকবার Submit করা হয়েছে। কিছুক্ষণ পর আবার চেষ্টা করুন।", "error")
    return redirect(url_for("home")), 429

@app.errorhandler(413)
def too_large(_error):
    flash("আপনার পাঠানো তথ্যের আকার অনেক বড়। সংক্ষিপ্ত করে আবার চেষ্টা করুন।", "error")
    return redirect(url_for("home")), 413

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
