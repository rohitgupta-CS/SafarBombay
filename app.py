import os
import sqlite3
import uuid

from datetime import date
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    abort,
    jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash

# Razorpay integration
import razorpay
from dotenv import load_dotenv


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "safar_bombay.db")

# Load environment variables
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "safar-bombay-local-demo-change-this")
app.config["DATABASE"] = DATABASE


# Razorpay Configuration
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

razorpay_client = None

if RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET:
    razorpay_client = razorpay.Client(
        auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
    )










def get_db():
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, phone TEXT,
            password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('user','guide')),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS guides (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
            city TEXT DEFAULT 'Mumbai', bio TEXT DEFAULT '',
            languages TEXT DEFAULT 'English, Hindi', specialties TEXT DEFAULT 'Heritage walks',
            rate REAL DEFAULT 500, experience TEXT DEFAULT '1 year'
        );
        CREATE TABLE IF NOT EXISTS tours (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guide_id INTEGER NOT NULL REFERENCES guides(id) ON DELETE CASCADE,
            title TEXT NOT NULL, area TEXT NOT NULL, category TEXT NOT NULL,
            duration TEXT NOT NULL, price REAL NOT NULL, description TEXT NOT NULL,
            active INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            tour_id INTEGER NOT NULL REFERENCES tours(id),
            tour_date TEXT NOT NULL, travelers INTEGER NOT NULL,
            total REAL NOT NULL, status TEXT DEFAULT 'Pending',
            payment_status TEXT DEFAULT 'Unpaid',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL UNIQUE REFERENCES bookings(id),
            payment_method TEXT NOT NULL, transaction_id TEXT NOT NULL,
            amount REAL NOT NULL, status TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        # Demo records make the guide directory useful on first launch.
        demo_guides = [
            ("Aarav Mehta", "aarav.guide@safarbombay.demo", "9000000001", "Old Bombay heritage walks, architecture and local stories", "English, Hindi, Marathi", "Heritage, Photography", 750, "4 years",
             [("Old Bombay Heritage Walk","South Mumbai","Heritage & History","3 hours",750,"Explore Fort, Kala Ghoda and the Gateway area with stories of old Bombay."),
              ("Sunset & Sea Link Photo Walk","Worli","Photo Spots","2 hours",650,"A relaxed photo walk around the sea-facing viewpoints.")]),
            ("Maya Shah", "maya.guide@safarbombay.demo", "9000000002", "Food lover sharing Mumbai's favourite street-food stops.", "English, Hindi, Gujarati", "Food, Markets", 600, "3 years",
             [("Mumbai Street Food Trail","South Mumbai","Food & Street Food","2.5 hours",600,"Discover popular local snacks and the stories behind them."),
              ("Colaba Market Discovery","Colaba","Shopping & Markets","2 hours",550,"Browse lively lanes, local shops and market favourites.")]),
            ("Kabir Patil", "kabir.guide@safarbombay.demo", "9000000003", "Nature and spiritual heritage guide with a calm, friendly style.", "English, Hindi, Marathi", "Nature, Spiritual", 500, "2 years",
             [("Temple & Sacred Mumbai Trail","Central Mumbai","Spiritual Mumbai","3 hours",500,"Visit meaningful spiritual landmarks and learn about their history."),
              ("Green Mumbai Escape","Malabar Hill","Nature & Escape","2 hours",500,"Enjoy gardens, viewpoints and quieter corners of the city.")])
        ]
        for name,email,phone,bio,languages,specialties,rate,experience,tours in demo_guides:
            exists = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
            if not exists:
                cur = db.execute("INSERT INTO users(name,email,phone,password_hash,role) VALUES(?,?,?,?,?)",
                    (name,email,phone,generate_password_hash("guide123"),"guide"))
                guide_id = db.execute("INSERT INTO guides(user_id,bio,languages,specialties,rate,experience) VALUES(?,?,?,?,?,?)",
                    (cur.lastrowid,bio,languages,specialties,rate,experience)).lastrowid
                for title,area,category,duration,price,description in tours:
                    db.execute("""INSERT INTO tours(guide_id,title,area,category,duration,price,description)
                                  VALUES(?,?,?,?,?,?,?)""",
                               (guide_id,title,area,category,duration,price,description))
        if not db.execute("SELECT id FROM users WHERE email='user@safarbombay.demo'").fetchone():
            db.execute("INSERT INTO users(name,email,phone,password_hash,role) VALUES(?,?,?,?,?)",
                       ("Demo Traveller","user@safarbombay.demo","9000000099",generate_password_hash("user123"),"user"))

def current_user():
    if not session.get("user_id"):
        return None
    with get_db() as db:
        return db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()

@app.context_processor
def inject_user():
    return {"current_user": current_user(), "today": date.today().isoformat()}

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "info")
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)
    return wrapper

def role_required(role):
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user or user["role"] != role:
                flash("This page is available to " + role + " accounts.", "error")
                return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator

@app.route("/")
def home():
    places = [
        ("Gateway of India","Heritage","gateway-of-india.jpg","An iconic waterfront landmark."),
        ("Marine Drive","Beaches & Sea","Marine drive.jpg","The Queen's Necklace along the coast."),
        ("Elephanta Caves","Heritage","elephanta-caves.jpg","Ancient rock-cut caves and sculptures."),
        ("Bandra-Worli Sea Link","Photo Spots","worli-sea-link.jpg","A striking engineering landmark.")
    ]
    return render_template("index.html", places=places)

@app.route("/explore")
def explore():
    return render_template("explore.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['name'].split()[0]}!", "success")
            return redirect(request.args.get("next") or url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")

@app.route("/signup", methods=["GET","POST"])
def signup():
    role = request.args.get("role","user").lower()
    if role not in ("user","guide"): role = "user"
    if request.method == "POST":
        role = request.form.get("role","user").lower()
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip().lower()
        phone = request.form.get("phone","").strip()
        password = request.form.get("password","")
        if role not in ("user","guide") or not name or not email or len(password) < 6:
            flash("Please complete all required fields. Password must have at least 6 characters.", "error")
            return render_template("signup.html", role=role)
        try:
            with get_db() as db:
                cur = db.execute("INSERT INTO users(name,email,phone,password_hash,role) VALUES(?,?,?,?,?)",
                    (name,email,phone,generate_password_hash(password),role))
                if role == "guide":
                    db.execute("""INSERT INTO guides(user_id,bio,languages,specialties,rate,experience)
                                  VALUES(?,?,?,?,?,?)""",
                        (cur.lastrowid, request.form.get("bio","I love showing visitors around Mumbai."),
                         request.form.get("languages","English, Hindi"),
                         request.form.get("specialties","Heritage walks"),
                         float(request.form.get("rate") or 500), request.form.get("experience","1 year")))
        except sqlite3.IntegrityError:
            flash("An account with this email already exists. Please log in.", "error")
            return render_template("signup.html", role=role)
        session.clear()
        session["user_id"] = cur.lastrowid
        flash("Your account has been created successfully.", "success")
        return redirect(url_for("dashboard"))
    return render_template("signup.html", role=role)

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    with get_db() as db:
        if user["role"] == "guide":
            guide = db.execute("SELECT * FROM guides WHERE user_id=?", (user["id"],)).fetchone()
            tours = db.execute("SELECT * FROM tours WHERE guide_id=? ORDER BY id DESC", (guide["id"],)).fetchall()
            bookings = db.execute("""SELECT b.*, t.title, t.area, u.name AS customer_name, u.email AS customer_email
                                     FROM bookings b JOIN tours t ON b.tour_id=t.id
                                     JOIN guides g ON t.guide_id=g.id JOIN users u ON b.user_id=u.id
                                     WHERE g.user_id=? ORDER BY b.id DESC""", (user["id"],)).fetchall()
            return render_template("guide_dashboard.html", user=user, guide=guide, tours=tours, bookings=bookings)
        bookings = db.execute("""SELECT b.*, t.title, t.area, t.duration, u.name AS guide_name
                                 FROM bookings b JOIN tours t ON b.tour_id=t.id
                                 JOIN guides g ON t.guide_id=g.id JOIN users u ON g.user_id=u.id
                                 WHERE b.user_id=? ORDER BY b.id DESC""", (user["id"],)).fetchall()
        return render_template("user_dashboard.html", user=user, bookings=bookings)

@app.route("/guides")
def find_guides():
    query = request.args.get("q","").strip()
    with get_db() as db:
        sql = """SELECT g.*, u.name, u.email, u.id AS user_id,
                 (SELECT COUNT(*) FROM tours t WHERE t.guide_id=g.id AND t.active=1) AS tour_count
                 FROM guides g JOIN users u ON g.user_id=u.id"""
        rows = db.execute(sql + " ORDER BY u.name").fetchall()
        guides = [g for g in rows if not query or query.lower() in " ".join([g["name"],g["city"],g["specialties"],g["languages"]]).lower()]
    return render_template("guides.html", guides=guides, query=query)

@app.route("/guide/<int:guide_id>")
def guide_profile(guide_id):
    with get_db() as db:
        guide = db.execute("""SELECT g.*,u.name,u.email,u.phone FROM guides g JOIN users u ON g.user_id=u.id
                              WHERE g.id=?""", (guide_id,)).fetchone()
        if not guide: abort(404)
        tours = db.execute("SELECT * FROM tours WHERE guide_id=? AND active=1", (guide_id,)).fetchall()
    return render_template("guide_profile.html", guide=guide, tours=tours)

@app.route("/guide/tour/new", methods=["POST"])
@role_required("guide")
def create_tour():
    title=request.form.get("title","").strip()
    area=request.form.get("area","").strip()
    category=request.form.get("category","Heritage & History")
    duration=request.form.get("duration","2 hours")
    description=request.form.get("description","").strip()
    try: price=float(request.form.get("price","0"))
    except ValueError: price=0
    if not title or not area or not description or price <= 0:
        flash("Please enter a title, area, description and valid price.", "error")
        return redirect(url_for("dashboard"))
    with get_db() as db:
        guide=db.execute("SELECT id FROM guides WHERE user_id=?", (session["user_id"],)).fetchone()
        db.execute("INSERT INTO tours(guide_id,title,area,category,duration,price,description) VALUES(?,?,?,?,?,?,?)",
                   (guide["id"],title,area,category,duration,price,description))
    flash("Your tour has been published.", "success")
    return redirect(url_for("dashboard"))

@app.route("/book/<int:tour_id>", methods=["POST"])
@login_required
@role_required("user")
def book_tour(tour_id):
    tour_date=request.form.get("tour_date","")
    try: travelers=int(request.form.get("travelers","1"))
    except ValueError: travelers=0
    if not tour_date or tour_date < date.today().isoformat() or not 1 <= travelers <= 6:
        flash("Choose a valid future date and 1 to 6 travellers.", "error")
        return redirect(request.referrer or url_for("find_guides"))
    with get_db() as db:
        tour=db.execute("SELECT * FROM tours WHERE id=? AND active=1", (tour_id,)).fetchone()
        if not tour: abort(404)
        total=float(tour["price"])*travelers
        booking_id=db.execute("""INSERT INTO bookings(user_id,tour_id,tour_date,travelers,total)
                                 VALUES(?,?,?,?,?)""",
                              (session["user_id"],tour_id,tour_date,travelers,total)).lastrowid
    return redirect(url_for("payment", booking_id=booking_id))


# @app.route("/payment/<int:booking_id>", methods=["GET","POST"])
# @role_required("user")
# def payment(booking_id):





@app.route("/payment/<int:booking_id>/verify", methods=["POST"])
@role_required("user")
def verify_payment(booking_id):

    # 1. Receive payment details from frontend
    data = request.get_json(silent=True) or {}

    razorpay_order_id = data.get("razorpay_order_id")
    razorpay_payment_id = data.get("razorpay_payment_id")
    razorpay_signature = data.get("razorpay_signature")

    if not all([
        razorpay_order_id,
        razorpay_payment_id,
        razorpay_signature
    ]):
        return jsonify({
            "success": False,
            "message": "Payment details are incomplete."
        }), 400

    try:

        with get_db() as db:

            # 2. Verify booking ownership
            booking = db.execute("""
                SELECT *
                FROM bookings
                WHERE id = ? AND user_id = ?
            """, (
                booking_id,
                session["user_id"]
            )).fetchone()

            if not booking:
                return jsonify({
                    "success": False,
                    "message": "Booking not found."
                }), 404

            # 3. Get pending payment
            payment = db.execute("""
                SELECT *
                FROM payments
                WHERE booking_id = ?
            """, (booking_id,)).fetchone()

            if not payment:
                return jsonify({
                    "success": False,
                    "message": "Payment order not found."
                }), 400

            # 4. Check whether this order belongs to the booking
            if payment["transaction_id"] != razorpay_order_id:
                return jsonify({
                    "success": False,
                    "message": "Invalid Razorpay Order ID."
                }), 400

            if payment["status"] == "Success":
                return jsonify({
                    "success": True,
                    "message": "Payment already verified."
                })

            if payment["status"] != "Created":
                return jsonify({
                    "success": False,
                    "message": "Payment is not in a verifiable state."
                }), 400

            # 5. Verify Razorpay signature
            razorpay_client.utility.verify_payment_signature({
                "razorpay_order_id": razorpay_order_id,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature
            })

            # 6. Update payment record
            db.execute("""
                UPDATE payments
                SET transaction_id = ?,
                    status = 'Success',
                    payment_method = 'Razorpay'
                WHERE booking_id = ?
                  AND transaction_id = ?
                  AND status = 'Created'
            """, (
                razorpay_payment_id,
                booking_id,
                razorpay_order_id
            ))

            # 7. Update booking status
            db.execute("""
                UPDATE bookings
                SET payment_status = 'Paid',
                    status = 'Confirmed'
                WHERE id = ?
            """, (booking_id,))

        return jsonify({
            "success": True,
            "message": "Payment verified successfully."
        })

    except Exception:
        app.logger.exception(
            "Payment verification failed for booking %s",
            booking_id
        )

        return jsonify({
            "success": False,
            "message": "Payment verification failed."
        }), 400






@app.route("/payment/<int:booking_id>", methods=["GET"])
@role_required("user")
def payment(booking_id):

    # Step 1: Check Razorpay configuration
    if not razorpay_client:
        flash("Razorpay configuration is missing.", "error")
        return redirect(url_for("dashboard"))

    # Step 2: Fetch existing booking
    with get_db() as db:

        booking = db.execute("""
            SELECT b.*, t.title, t.area, u.name AS guide_name
            FROM bookings b
            JOIN tours t ON b.tour_id = t.id
            JOIN guides g ON t.guide_id = g.id
            JOIN users u ON g.user_id = u.id
            WHERE b.id = ? AND b.user_id = ?
        """, (booking_id, session["user_id"])).fetchone()

        if not booking:
            abort(404)

        # Step 3: Check payment status
        if booking["payment_status"] == "Paid":
            return redirect(url_for("dashboard"))

        # Step 4: Convert rupees into paise
        amount_in_paise = int(
            round(float(booking["total"]) * 100)
        )

        # Step 5: Create Razorpay order
        try:

            order_data = {
                "amount": amount_in_paise,
                "currency": "INR",
                "receipt": f"safar_booking_{booking_id}",
                "notes": {
                    "booking_id": str(booking_id),
                    "project": "Safar Bombay"
                }
            }

            razorpay_order = razorpay_client.order.create(
                data=order_data
            )

            # Step 6: Get Razorpay Order ID
            razorpay_order_id = razorpay_order["id"]

            # Step 7: Save pending payment
            db.execute("""
                INSERT INTO payments (
                    booking_id,
                    payment_method,
                    transaction_id,
                    amount,
                    status
                )
                VALUES (?, ?, ?, ?, ?)

                ON CONFLICT(booking_id)
                DO UPDATE SET
                    payment_method = excluded.payment_method,
                    transaction_id = excluded.transaction_id,
                    amount = excluded.amount,
                    status = excluded.status
            """, (
                booking_id,
                "Razorpay",
                razorpay_order_id,
                booking["total"],
                "Created"
            ))

            app.logger.info(
                "Razorpay order created: %s for booking: %s",
                razorpay_order_id,
                booking_id
            )

        except Exception:

            app.logger.exception(
                "Razorpay order creation failed for booking %s",
                booking_id
            )

            flash(
                "Unable to initialize payment. Please try again.",
                "error"
            )

            return redirect(url_for("dashboard"))

    # Step 8: Send order details to frontend
    return render_template(
        "payment.html",
        booking=booking,
        razorpay_key_id=RAZORPAY_KEY_ID,
        razorpay_order_id=razorpay_order_id,
        razorpay_amount=amount_in_paise
    )








@app.route("/payment/<int:booking_id>/success")
@role_required("user")
def payment_success(booking_id):
    with get_db() as db:
        booking=db.execute("""SELECT b.*,t.title,t.area,u.name AS guide_name,p.transaction_id
                              FROM bookings b JOIN tours t ON b.tour_id=t.id
                              JOIN guides g ON t.guide_id=g.id JOIN users u ON g.user_id=u.id
                              LEFT JOIN payments p ON p.booking_id=b.id
                              WHERE b.id=? AND b.user_id=?""", (booking_id,session["user_id"])).fetchone()
        if not booking: abort(404)
    return render_template("payment_success.html", booking=booking)

@app.route("/booking/<int:booking_id>/status", methods=["POST"])
@role_required("guide")
def update_booking_status(booking_id):
    status=request.form.get("status")
    if status not in ("Confirmed","Rejected"): abort(400)
    with get_db() as db:
        owns=db.execute("""SELECT b.id FROM bookings b JOIN tours t ON b.tour_id=t.id
                           JOIN guides g ON t.guide_id=g.id WHERE b.id=? AND g.user_id=?""",
                        (booking_id,session["user_id"])).fetchone()
        if not owns: abort(404)
        db.execute("UPDATE bookings SET status=? WHERE id=?", (status,booking_id))
    flash("Booking " + status.lower() + ".", "success")
    return redirect(url_for("dashboard"))

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"),404

init_db()

if __name__ == "__main__":
    app.run(debug=True)
