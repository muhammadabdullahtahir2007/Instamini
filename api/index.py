import os
import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session, flash
from jinja2 import DictLoader
from werkzeug.security import generate_password_hash, check_password_hash

# Vercel has a read-only filesystem except /tmp
if os.environ.get("VERCEL"):
    DATABASE = "/tmp/users.db"
else:
    DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")


# ==========================================
#   PERSON A - DATABASE (M.ABDULLAH TAHIR)
# ==========================================

def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row   # so we can read columns by name
    return conn


def create_table():
    conn = get_connection()
    # if an old users table from a previous version is there, remove it
    columns = [c[1] for c in conn.execute("PRAGMA table_info(users)").fetchall()]
    if columns and "password" not in columns:
        conn.execute("DROP TABLE users")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name    TEXT NOT NULL,
            username     TEXT NOT NULL UNIQUE,
            email        TEXT NOT NULL UNIQUE,
            password     TEXT NOT NULL,
            dob          TEXT NOT NULL,
            gender       TEXT,
            phone        TEXT,
            city         TEXT,
            country      TEXT,
            bio          TEXT,
            account_type TEXT,
            interests    TEXT,
            joined       TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def add_user(full_name, username, email, password, dob, gender, phone, city, country, bio, account_type, interests):
    conn = get_connection()
    conn.execute("""
        INSERT INTO users (full_name, username, email, password, dob, gender, phone, city, country, bio, account_type, interests)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (full_name, username, email, password, dob, gender, phone, city, country, bio, account_type, interests))
    conn.commit()
    conn.close()


def find_user(username):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return user


def find_email(email):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return user


def all_users():
    conn = get_connection()
    users = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    conn.close()
    return users


# ==========================================
#  PERSON B - FRONTEND (HTML + CSS) (FUZAIL)
# ==========================================

PAGE_HTML = '''
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>InstaMini</title>
  <style>
    body { margin: 0; font-family: Arial, sans-serif; background: #EAF6FC; color: #6B4E9B; }
    .box { max-width: 560px; margin: 30px auto; padding: 0 15px; }
    .card { background: white; border: 2px solid #C8A2C8; border-radius: 14px; padding: 22px; margin-bottom: 18px; }
    .logo { text-align: center; font-size: 36px; font-weight: bold; color: #6B4E9B; margin: 0; }
    .small { text-align: center; color: #4FA3D1; margin-top: 4px; }
    .msg { padding: 10px; border-radius: 8px; margin-bottom: 12px; border: 2px solid; }
    .msg.error { background: #F3ECF8; border-color: #6B4E9B; color: #6B4E9B; }
    .msg.success { background: #EAF6FC; border-color: #4FA3D1; color: #4FA3D1; }
    h3 { color: #4FA3D1; font-size: 14px; border-bottom: 2px solid #87CEEB; padding-bottom: 5px; margin: 18px 0 8px; }
    label { display: block; font-size: 13px; margin-top: 10px; }
    input, select, textarea { width: 100%; padding: 9px; margin-top: 4px; border: 2px solid #87CEEB; border-radius: 8px; background: #EAF6FC; color: #6B4E9B; font-size: 14px; box-sizing: border-box; }
    input[type="radio"], input[type="checkbox"] { width: auto; margin: 0 4px 0 0; accent-color: #6B4E9B; }
    .choices label { display: inline-block; margin-right: 14px; }
    button, .btn { display: block; width: 100%; margin-top: 16px; padding: 12px; border: none; border-radius: 8px; background: #6B4E9B; color: white; font-size: 15px; font-weight: bold; cursor: pointer; text-align: center; text-decoration: none; box-sizing: border-box; }
    button:hover, .btn:hover { background: #4FA3D1; }
    a { color: #4FA3D1; }
    .slab { background: white; border: 2px solid #87CEEB; border-radius: 12px; padding: 14px 18px; margin-bottom: 12px; }
    .slab.me { border-color: #6B4E9B; background: #F3ECF8; }
    .slab b { font-size: 17px; }
    .slab span { color: #4FA3D1; font-size: 13px; }
  </style>
</head>
<body>
<div class="box">

  {% for category, message in get_flashed_messages(with_categories=true) %}
    <div class="msg {{ category }}">{{ message }}</div>
  {% endfor %}

  {% if page == "login" %}
  <div class="card">
    <p class="logo">InstaMini</p>
    <p class="small">Log in to your account</p>
    <form method="POST">
      <label>Username</label>
      <input type="text" name="username" required>
      <label>Password</label>
      <input type="password" name="password" required>
      <button type="submit">Log in</button>
    </form>
  </div>
  <div class="card small">New here? <a href="/signup">Create an account</a></div>

  {% elif page == "signup" %}
  <div class="card">
    <p class="logo">InstaMini</p>
    <p class="small">Create your account (* = required)</p>
    <form method="POST">
      <h3>Account Details</h3>
      <label>Username *</label>
      <input type="text" name="username" required value="{{ request.form.get('username', '') }}">
      <label>Email *</label>
      <input type="email" name="email" required value="{{ request.form.get('email', '') }}">
      <label>Password * (at least 6 characters)</label>
      <input type="password" name="password" required>
      <label>Confirm Password *</label>
      <input type="password" name="confirm" required>

      <h3>Personal Information</h3>
      <label>Full Name *</label>
      <input type="text" name="full_name" required value="{{ request.form.get('full_name', '') }}">
      <label>Date of Birth *</label>
      <input type="date" name="dob" required value="{{ request.form.get('dob', '') }}">
      <label>Phone Number</label>
      <input type="tel" name="phone" value="{{ request.form.get('phone', '') }}">
      <label>Gender *</label>
      <div class="choices">
        <label><input type="radio" name="gender" value="Male" required> Male</label>
        <label><input type="radio" name="gender" value="Female"> Female</label>
        <label><input type="radio" name="gender" value="Other"> Prefer not to say</label>
      </div>

      <h3>Location and Profile</h3>
      <label>Country</label>
      <select name="country">
        <option>Pakistan</option><option>India</option><option>Bangladesh</option><option>Saudi Arabia</option>
        <option>UAE</option><option>UK</option><option>USA</option><option>Other</option>
      </select>
      <label>City</label>
      <input type="text" name="city" value="{{ request.form.get('city', '') }}">
      <label>Bio</label>
      <textarea name="bio" maxlength="150">{{ request.form.get('bio', '') }}</textarea>
      <label>Account Type</label>
      <div class="choices">
        <label><input type="radio" name="account_type" value="Personal" checked> Personal</label>
        <label><input type="radio" name="account_type" value="Creator"> Creator</label>
        <label><input type="radio" name="account_type" value="Business"> Business</label>
      </div>

      <h3>Interests</h3>
      <div class="choices">
        <label><input type="checkbox" name="interests" value="Photography"> Photography</label>
        <label><input type="checkbox" name="interests" value="Travel"> Travel</label>
        <label><input type="checkbox" name="interests" value="Food"> Food</label>
        <label><input type="checkbox" name="interests" value="Sports"> Sports</label>
        <label><input type="checkbox" name="interests" value="Tech"> Tech</label>
        <label><input type="checkbox" name="interests" value="Art"> Art</label>
        <label><input type="checkbox" name="interests" value="Music"> Music</label>
        <label><input type="checkbox" name="interests" value="Gaming"> Gaming</label>
      </div>

      <h3>Agreement</h3>
      <label><input type="checkbox" name="terms" required> I agree to the Terms and Conditions *</label>

      <button type="submit">Create Account</button>
    </form>
  </div>
  <div class="card small">Already have an account? <a href="/login">Log in</a></div>

  {% elif page == "home" %}
  <div class="card">
    <p class="logo">InstaMini</p>
    <p class="small">Welcome, {{ me['full_name'] }}! There are {{ users|length }} registered users.</p>
  </div>
  {% for u in users %}
  <div class="slab {% if u['id'] == me['id'] %}me{% endif %}">
    <b>{{ u['full_name'] }}</b> {% if u['id'] == me['id'] %}(you){% endif %}<br>
    <span>@{{ u['username'] }} | {{ u['email'] }} | {{ u['city'] }}, {{ u['country'] }} | {{ u['account_type'] }} | joined {{ u['joined'][:10] }}</span><br>
    {% if u['bio'] %}<span>{{ u['bio'] }}</span><br>{% endif %}
    {% if u['interests'] %}<span>Interests: {{ u['interests'] }}</span>{% endif %}
  </div>
  {% endfor %}
  <a class="btn" href="/logout">Log out</a>
  {% endif %}

</div>
</body>
</html>
'''

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "instamini2026")
app.jinja_loader = DictLoader({"index.html": PAGE_HTML})

# Ensure the SQLite table exists when Vercel imports this module
create_table()


# ==========================================
# PERSON C - SIGNUP, LOGIN, LOGOUT (JANNAT)
# ==========================================

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "GET":
        return render_template("index.html", page="signup")

    # read everything the user typed
    username = request.form.get("username", "").strip().lower()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm", "")
    full_name = request.form.get("full_name", "").strip()
    dob = request.form.get("dob", "")
    phone = request.form.get("phone", "").strip()
    gender = request.form.get("gender", "")
    country = request.form.get("country", "")
    city = request.form.get("city", "").strip()
    bio = request.form.get("bio", "").strip()
    account_type = request.form.get("account_type", "Personal")
    interests = ", ".join(request.form.getlist("interests"))
    terms = request.form.get("terms")

    # check everything
    errors = []
    if not username or not email or not password or not full_name or not dob or not gender:
        errors.append("Please fill in all required fields.")
    if username and not username.replace("_", "").isalnum():
        errors.append("Username can only have letters, numbers and _.")
    if username and (len(username) < 3 or len(username) > 20):
        errors.append("Username must be 3 to 20 characters.")
    if email and ("@" not in email or "." not in email):
        errors.append("Please enter a valid email.")
    if len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    if password != confirm:
        errors.append("Passwords do not match.")
    if phone and not phone.isdigit():
        errors.append("Phone number can only contain digits.")
    if dob:
        birth = date.fromisoformat(dob)
        age = date.today().year - birth.year
        if age < 13:
            errors.append("You must be at least 13 years old.")
    if not terms:
        errors.append("You must agree to the Terms and Conditions.")
    if find_user(username):
        errors.append("That username is already taken.")
    if find_email(email):
        errors.append("That email is already registered.")

    if errors:
        for e in errors:
            flash(e, "error")
        return render_template("index.html", page="signup")

    # save the user (password is hashed, never stored as plain text)
    add_user(full_name, username, email, generate_password_hash(password), dob, gender,
             phone, city, country, bio, account_type, interests)
    flash("Account created! Please log in.", "success")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("index.html", page="login")

    username = request.form.get("username", "").strip().lower()
    password = request.form.get("password", "")
    user = find_user(username)

    if user is None or not check_password_hash(user["password"], password):
        flash("Wrong username or password.", "error")
        return render_template("index.html", page="login")

    session["user_id"] = user["id"]   # this is what "logged in" means
    flash("Welcome back, " + user["full_name"] + "!", "success")
    return redirect(url_for("home"))


@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("login"))


# ==========================================
#   PERSON D - HOME PAGE (IJTIBA)
# ==========================================

@app.route("/")
def home():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    users = all_users()
    me = None
    for u in users:
        if u["id"] == session["user_id"]:
            me = u

    # Guard against stale session cookie after serverless /tmp reset
    if me is None:
        session.clear()
        flash("Session expired. Please log in again.", "error")
        return redirect(url_for("login"))

    return render_template("index.html", page="home", me=me, users=users)


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
