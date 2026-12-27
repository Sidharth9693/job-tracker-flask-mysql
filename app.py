# ============================================
# app.py : Main (core) file of the entire project
# ============================================

# ---- Importing libraries ----
from flask import Flask, render_template, request, redirect, url_for, session, flash
# Flask            -> to build the web app
# render_template  -> to render HTML templates
# request          -> to read data submitted from forms
# redirect/url_for -> to redirect the user to another page
# session          -> to persist login state
# flash            -> to show short messages (e.g., "Logged in")

import mysql.connector                      # Connect Python to MySQL
from werkzeug.security import generate_password_hash, check_password_hash
# generate_password_hash -> converts a password into a secret hash
# check_password_hash    -> verifies the password during login
from functools import wraps                 # used to build decorators
from datetime import date                   # for today's date

# ---- Create Flask app ----
app = Flask(__name__)

# secret_key keeps sessions secure. Never expose it in a real project.
app.secret_key = "Sidharth123"

# ---- MySQL configuration (update as needed) ----
DB_CONFIG = {
    "host": "127.0.0.1",        # MySQL running on your local machine
    "user": "root",             # MySQL username
    "password": "Sidharth123",  # <-- enter your MySQL password here
    "database": "job_tracker_db"
}

# Allowed statuses (used in dropdowns and filters)
STATUS_LIST = ["Applied", "Interview", "Offer", "Rejected"]


def get_db():
    """Creates and returns a new database connection each time."""
    return mysql.connector.connect(**DB_CONFIG)


# ---- login_required decorator ----
# Apply this above routes that should only be accessible after logging in.
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        # if user_id is not in session, the user is not logged in
        if "user_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)   # allow access if logged in
    return wrapper


# ============================================
# HOME ROUTE
# ============================================
@app.route("/")
def home():
    # go to dashboard if logged in, otherwise login page
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# ============================================
# SIGNUP (create a new account)
# ============================================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":                       # form submitted
        name = request.form["name"].strip()            # read name
        email = request.form["email"].strip().lower()  # read email
        password = request.form["password"]            # read password

        # basic validation: no empty fields, password at least 6 characters
        if not name or not email or len(password) < 6:
            flash("Please fill all fields and use a password of at least 6 characters.", "error")
            return render_template("signup.html")

        pw_hash = generate_password_hash(password)     # hash the password

        db = get_db()
        cur = db.cursor()
        try:
            # %s placeholders prevent SQL injection (never build queries with f-strings)
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, pw_hash),
            )
            db.commit()                                # save changes
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            # email is UNIQUE, so duplicates trigger this error
            flash("This email is already registered.", "error")
        finally:
            cur.close()
            db.close()                                 # always close the connection

    return render_template("signup.html")              # show form on GET request


# ============================================
# LOGIN
# ============================================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        db = get_db()
        cur = db.cursor(dictionary=True)               # dictionary=True -> return rows as dicts
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()                          # fetch a single user
        cur.close()
        db.close()

        # log the user in if found and password matches
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]            # store user id in session
            session["user_name"] = user["name"]
            flash(f"Welcome, {user['name']}!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# ============================================
# LOGOUT
# ============================================
@app.route("/logout")
def logout():
    session.clear()                                    # clear all session data
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ============================================
# DASHBOARD (job list + search + filter)
# ============================================
@app.route("/dashboard")
@login_required
def dashboard():
    search = request.args.get("search", "").strip()    # read ?search=... from URL
    status = request.args.get("status", "").strip()    # read ?status=... from URL

    # base query: only jobs belonging to this user
    query = "SELECT * FROM jobs WHERE user_id = %s"
    params = [session["user_id"]]

    # search in company or role if provided
    if search:
        query += " AND (company LIKE %s OR role LIKE %s)"
        params += [f"%{search}%", f"%{search}%"]

    # filter by status if valid
    if status in STATUS_LIST:
        query += " AND status = %s"
        params.append(status)

    query += " ORDER BY applied_date DESC, id DESC"    # newest jobs first

    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(query, params)
    jobs = cur.fetchall()                              # all matching jobs

    # status-wise counts (for top summary cards)
    cur.execute(
        "SELECT status, COUNT(*) AS total FROM jobs WHERE user_id = %s GROUP BY status",
        (session["user_id"],),
    )
    counts = {row["status"]: row["total"] for row in cur.fetchall()}
    cur.close()
    db.close()

    return render_template(
        "dashboard.html",
        jobs=jobs, counts=counts, statuses=STATUS_LIST,
        search=search, selected_status=status,
    )


# ============================================
# ADD JOB (Create)
# ============================================
@app.route("/jobs/add", methods=["GET", "POST"])
@login_required
def add_job():
    if request.method == "POST":
        company = request.form["company"].strip()
        role = request.form["role"].strip()
        status = request.form["status"]
        applied_date = request.form["applied_date"]
        notes = request.form["notes"].strip()

        if not company or not role or status not in STATUS_LIST:
            flash("Company, role, and a valid status are required.", "error")
            return render_template("job_form.html", job=None, statuses=STATUS_LIST,
                                   today=date.today().isoformat())

        db = get_db()
        cur = db.cursor()
        cur.execute(
            """INSERT INTO jobs (user_id, company, role, status, applied_date, notes)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (session["user_id"], company, role, status, applied_date, notes),
        )
        db.commit()
        cur.close()
        db.close()
        flash("Job added.", "success")
        return redirect(url_for("dashboard"))

    return render_template("job_form.html", job=None, statuses=STATUS_LIST,
                           today=date.today().isoformat())


# ============================================
# EDIT JOB (Update)
# ============================================
@app.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
@login_required
def edit_job(job_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    # include user_id in WHERE so users cannot edit someone else's job
    cur.execute("SELECT * FROM jobs WHERE id = %s AND user_id = %s",
                (job_id, session["user_id"]))
    job = cur.fetchone()

    if not job:                                        # not found or not owned by user
        cur.close()
        db.close()
        flash("Job not found.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        company = request.form["company"].strip()
        role = request.form["role"].strip()
        status = request.form["status"]
        applied_date = request.form["applied_date"]
        notes = request.form["notes"].strip()

        if not company or not role or status not in STATUS_LIST:
            flash("Company, role, and a valid status are required.", "error")
        else:
            cur.execute(
                """UPDATE jobs SET company=%s, role=%s, status=%s,
                   applied_date=%s, notes=%s WHERE id=%s AND user_id=%s""",
                (company, role, status, applied_date, notes, job_id, session["user_id"]),
            )
            db.commit()
            cur.close()
            db.close()
            flash("Job updated.", "success")
            return redirect(url_for("dashboard"))

    cur.close()
    db.close()
    return render_template("job_form.html", job=job, statuses=STATUS_LIST,
                           today=date.today().isoformat())


# ============================================
# DELETE JOB (Delete) - use POST, not GET (safer)
# ============================================
@app.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
def delete_job(job_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM jobs WHERE id = %s AND user_id = %s",
                (job_id, session["user_id"]))
    db.commit()
    cur.close()
    db.close()
    flash("Job deleted.", "success")
    return redirect(url_for("dashboard"))


# ---- Run the app ----
if __name__ == "__main__":
    app.run(debug=True)    # debug=True is for development only; set to False in production