
import os
import secrets
import time
import hmac

from datetime import timedelta
from functools import wraps

from flask import (
    Flask,
    render_template_string,
    request,
    redirect,
    url_for,
    session,
    abort,
)
from werkzeug.security import check_password_hash


# ============================================================
# OGB WEBSITE 3.0
# NEON PURPLE + BLACK
# ============================================================

app = Flask(__name__)

app.secret_key = os.getenv("OGB_SECRET_KEY") or secrets.token_hex(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "true").lower() == "true",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
)


# ============================================================
# WEBSITE SETTINGS
# ============================================================

SERVER_NAME = "OG BRO SERVER"
WEBSITE_NAME = "OGB WEBSITE"

SERVER_INVITE = os.getenv("SERVER_INVITE", "#")
BOT_INVITE = os.getenv("BOT_INVITE", "#")
CONTACT_EMAIL = os.getenv("CONTACT_EMAIL", "contact@example.com")


# ============================================================
# DASHBOARD ACCOUNTS
# ============================================================

ACCOUNTS = {
    "enfiler yt": {
        "display": "ENFILER YT",
        "role": "Owner",
        "password_hash": os.getenv("OGB_OWNER_HASH", ""),
    },
    "ogb x light": {
        "display": "OGB X LIGHT",
        "role": "Co-founder",
        "password_hash": os.getenv("OGB_COFOUNDER_HASH", ""),
    },
}


# ============================================================
# LOGIN SECURITY
# ============================================================

LOGIN_ATTEMPTS = {}

MAX_ATTEMPTS = 5
LOCK_TIME = 300


def get_client_ip():
    return request.remote_addr or "unknown"


def is_rate_limited(ip):
    now = time.time()

    attempts = LOGIN_ATTEMPTS.get(ip, [])

    attempts = [
        timestamp
        for timestamp in attempts
        if now - timestamp < LOCK_TIME
    ]

    LOGIN_ATTEMPTS[ip] = attempts

    return len(attempts) >= MAX_ATTEMPTS


def record_failed_login(ip):
    LOGIN_ATTEMPTS.setdefault(ip, []).append(time.time())


def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)

    return session["csrf_token"]


def check_csrf():
    submitted = request.form.get("csrf_token", "")
    saved = session.get("csrf_token", "")

    if not saved or not submitted:
        abort(403)

    if not hmac.compare_digest(saved, submitted):
        abort(403)


def dashboard_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("dashboard_user"):
            return redirect(url_for("dashboard_login"))

        return function(*args, **kwargs)

    return wrapper


# ============================================================
# GLOBAL SECURITY HEADERS
# ============================================================

@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"

    response.headers["Content-Security-Policy"] = (
        "default-src 'self' https: data:; "
        "style-src 'self' 'unsafe-inline' https:; "
        "script-src 'self' 'unsafe-inline' https:; "
        "img-src 'self' https: data:; "
        "frame-ancestors 'none';"
    )

    return response


# ============================================================
# WEBSITE DESIGN
# ============================================================

BASE_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --purple: #a855f7;
    --purple2: #7c3aed;
    --dark: #08060d;
    --card: #15101f;
    --text: #f5f0ff;
    --muted: #a69ab8;
    --border: rgba(168,85,247,.25);
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    background: var(--dark);
    color: var(--text);
    font-family: Inter, sans-serif;
    min-height: 100vh;
}

a {
    color: inherit;
    text-decoration: none;
}

nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 22px 8%;
    border-bottom: 1px solid var(--border);
    background: rgba(8,6,13,.95);
}

.logo {
    font-family: Orbitron, sans-serif;
    font-weight: 800;
    font-size: 22px;
    color: var(--purple);
    letter-spacing: 2px;
}

.nav-links {
    display: flex;
    gap: 25px;
    align-items: center;
    flex-wrap: wrap;
}

.nav-links a {
    color: var(--muted);
    font-size: 14px;
}

.nav-links a:hover {
    color: white;
}

.btn {
    display: inline-block;
    background: linear-gradient(135deg, #9333ea, #6d28d9);
    padding: 13px 22px;
    border-radius: 9px;
    color: white;
    font-weight: 700;
    border: 0;
    cursor: pointer;
}

.btn:hover {
    filter: brightness(1.15);
}

.container {
    width: 84%;
    max-width: 1150px;
    margin: auto;
}

.hero {
    text-align: center;
    padding: 115px 15px 100px;
    background:
        radial-gradient(ellipse at 50% 20%, rgba(126,34,206,.25), transparent 60%);
}

.hero h1 {
    font-family: Orbitron, sans-serif;
    font-size: clamp(35px, 7vw, 65px);
    line-height: 1.2;
    margin-bottom: 22px;
}

.hero h1 span {
    color: var(--purple);
}

.hero p {
    color: var(--muted);
    max-width: 650px;
    margin: 0 auto 30px;
    line-height: 1.8;
}

.section {
    padding: 70px 0;
}

.section-title {
    text-align: center;
    font-family: Orbitron, sans-serif;
    font-size: 27px;
    margin-bottom: 35px;
}

.grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 20px;
}

.card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 25px;
    transition: .2s;
}

.card:hover {
    transform: translateY(-4px);
    border-color: var(--purple);
}

.card h3 {
    color: var(--purple);
    margin-bottom: 12px;
}

.card p {
    color: var(--muted);
    line-height: 1.7;
    font-size: 14px;
}

.center {
    text-align: center;
}

footer {
    padding: 30px 8%;
    text-align: center;
    border-top: 1px solid var(--border);
    color: var(--muted);
    font-size: 13px;
}

.form-card {
    width: 92%;
    max-width: 440px;
    margin: 90px auto;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 32px;
    box-shadow: 0 0 35px rgba(126,34,206,.12);
}

.form-card h1 {
    font-family: Orbitron, sans-serif;
    color: var(--purple);
    margin-bottom: 12px;
    font-size: 24px;
}

.form-card p {
    color: var(--muted);
    margin-bottom: 25px;
    line-height: 1.6;
}

input {
    width: 100%;
    padding: 14px;
    margin: 9px 0 18px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: #09070e;
    color: white;
    outline: none;
}

input:focus {
    border-color: var(--purple);
}

label {
    color: var(--muted);
    font-size: 13px;
}

.form-card button {
    width: 100%;
}

.error {
    background: rgba(239,68,68,.12);
    border: 1px solid rgba(239,68,68,.3);
    color: #fca5a5;
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 18px;
    font-size: 13px;
}

.stat {
    font-size: 27px;
    font-weight: 800;
    color: var(--purple);
    margin-top: 12px;
}

.top-space {
    padding-top: 50px;
}

@media(max-width:700px) {
    nav {
        flex-direction: column;
        gap: 18px;
    }

    .nav-links {
        justify-content: center;
        gap: 15px;
    }

    .container {
        width: 90%;
    }

    .hero {
        padding-top: 75px;
    }
}
</style>
"""


# ============================================================
# PUBLIC HOMEPAGE
# ============================================================

HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>OGB WEBSITE | OG BRO SERVER</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="Welcome to OG BRO SERVER. Gaming, community and more.">
    {{ style|safe }}
</head>
<body>

<nav>
    <a class="logo" href="/">OGB</a>

    <div class="nav-links">
        <a href="#features">Features</a>
        <a href="#commands">Commands</a>
        <a href="#about">About</a>
        <a href="/dashboard">Dashboard</a>
        <a class="btn" href="{{ invite }}">Join Server</a>
    </div>
</nav>

<section class="hero">
    <div class="container">
        <h1>WELCOME TO<br><span>OG BRO SERVER</span></h1>

        <p>
            Your gaming community.
            Meet players, enjoy music, participate in events
            and become part of the OGB family.
        </p>

        <a class="btn" href="{{ invite }}">JOIN THE SERVER</a>
        &nbsp;
        <a class="btn" href="{{ bot_invite }}">INVITE OGB CORE</a>
    </div>
</section>

<section class="section" id="features">
    <div class="container">
        <h2 class="section-title">SERVER FEATURES</h2>

        <div class="grid">
            <div class="card">
                <h3>🛡️ Protection</h3>
                <p>Moderation tools and server safety features.</p>
            </div>

            <div class="card">
                <h3>🎵 Music</h3>
                <p>Enjoy music with your friends in voice channels.</p>
            </div>

            <div class="card">
                <h3>🎮 Gaming</h3>
                <p>Connect with players and enjoy gaming together.</p>
            </div>

            <div class="card">
                <h3>🏆 Levels</h3>
                <p>Chat, earn XP and progress through server ranks.</p>
            </div>
        </div>
    </div>
</section>

<section class="section" id="commands">
    <div class="container">
        <h2 class="section-title">OGB CORE</h2>

        <div class="grid">
            <div class="card">
                <h3>/help</h3>
                <p>See available bot commands.</p>
            </div>

            <div class="card">
                <h3>/play</h3>
                <p>Play music in a voice channel.</p>
            </div>

            <div class="card">
                <h3>/level</h3>
                <p>Check your current XP level.</p>
            </div>

            <div class="card">
                <h3>/serverinfo</h3>
                <p>View server information.</p>
            </div>
        </div>
    </div>
</section>

<section class="section" id="about">
    <div class="container center">
        <h2 class="section-title">ABOUT OGB</h2>

        <p style="color:#a69ab8;line-height:1.8">
            OG BRO SERVER is a community for gaming,
            music and meeting new friends.
            Enjoy your stay in OG BRO SERVER!
        </p>
    </div>
</section>

<footer>
    © 2026 OG BRO SERVER — OGB WEBSITE
    <br><br>
    <a href="/dashboard">Private Dashboard</a>
</footer>

</body>
</html>
"""


# ============================================================
# LOGIN PAGE
# ============================================================

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>OGB Dashboard Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    {{ style|safe }}
</head>
<body>

<nav>
    <a class="logo" href="/">OGB</a>
    <div class="nav-links">
        <a href="/">Home</a>
    </div>
</nav>

<div class="form-card">
    <h1>OGB DASHBOARD</h1>
    <p>Private access for the Owner and Co-founder.</p>

    {% if error %}
        <div class="error">{{ error }}</div>
    {% endif %}

    <form method="POST">
        <input type="hidden" name="csrf_token" value="{{ csrf_token }}">

        <label>USERNAME</label>
        <input
            type="text"
            name="username"
            placeholder="Enter your username"
            required
            autocomplete="username"
        >

        <label>PASSWORD</label>
        <input
            type="password"
            name="password"
            placeholder="Enter your password"
            required
            autocomplete="current-password"
        >

        <button class="btn" type="submit">LOGIN</button>
    </form>
</div>

</body>
</html>
"""


# ============================================================
# PRIVATE DASHBOARD
# ============================================================

DASHBOARD_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>OGB Private Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    {{ style|safe }}
</head>
<body>

<nav>
    <a class="logo" href="/">OGB</a>

    <div class="nav-links">
        <a href="/">Website</a>

        <form method="POST" action="/dashboard/logout">
            <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
            <button class="btn" type="submit">LOGOUT</button>
        </form>
    </div>
</nav>

<div class="container top-space">
    <h1 style="font-family:Orbitron;color:#a855f7">
        OGB PRIVATE DASHBOARD
    </h1>

    <p style="color:#a69ab8;margin-top:15px">
        Welcome, {{ user }} — {{ role }}
    </p>

    <section class="section">
        <div class="grid">

            <div class="card">
                <h3>👥 Members</h3>
                <p>Live Discord member information is not connected yet.</p>
                <div class="stat">Not connected</div>
            </div>

            <div class="card">
                <h3>🤖 OGB CORE</h3>
                <p>Bot status integration is not connected yet.</p>
                <div class="stat">Not connected</div>
            </div>

            <div class="card">
                <h3>🛡️ Security</h3>
                <p>Live security event integration is not connected yet.</p>
                <div class="stat">Not connected</div>
            </div>

            <div class="card">
                <h3>🔐 Account</h3>
                <p>Authenticated dashboard account.</p>
                <div class="stat">{{ role }}</div>
            </div>

        </div>
    </section>

    <div class="card">
        <h3>Dashboard status</h3>
        <p>
            Your private dashboard login is active.
            Discord live statistics and bot controls
            will be added in a future integration.
        </p>
    </div>
</div>

<footer>
    OGB PRIVATE DASHBOARD — Authorized accounts only
</footer>

</body>
</html>
"""


# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def home():
    return render_template_string(
        HOME_PAGE,
        style=BASE_STYLE,
        invite=SERVER_INVITE,
        bot_invite=BOT_INVITE,
    )


@app.route("/dashboard/login", methods=["GET", "POST"])
def dashboard_login():
    error = None
    ip = get_client_ip()

    if session.get("dashboard_user"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        if is_rate_limited(ip):
            error = "Too many failed attempts. Try again in 5 minutes."
        else:
            check_csrf()

            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")

            account = ACCOUNTS.get(username)

            if (
                account
                and account["password_hash"]
                and check_password_hash(account["password_hash"], password)
            ):
                session.clear()
                session.permanent = True
                session["dashboard_user"] = account["display"]
                session["dashboard_role"] = account["role"]
                session["csrf_token"] = secrets.token_urlsafe(32)

                LOGIN_ATTEMPTS.pop(ip, None)

                return redirect(url_for("dashboard"))

            record_failed_login(ip)
            error = "Incorrect username or password."

    return render_template_string(
        LOGIN_PAGE,
        style=BASE_STYLE,
        error=error,
        csrf_token=get_csrf_token(),
    )


@app.route("/dashboard")
@dashboard_required
def dashboard():
    return render_template_string(
        DASHBOARD_PAGE,
        style=BASE_STYLE,
        user=session.get("dashboard_user"),
        role=session.get("dashboard_role"),
        csrf_token=get_csrf_token(),
    )


@app.route("/dashboard/logout", methods=["POST"])
@dashboard_required
def dashboard_logout():
    check_csrf()
    session.clear()

    return redirect(url_for("dashboard_login"))


@app.route("/health")
def health():
    return {"status": "ok", "website": WEBSITE_NAME}, 200


@app.route("/robots.txt")
def robots():
    return "User-agent: *\nAllow: /\nDisallow: /dashboard\n", 200, {
        "Content-Type": "text/plain"
    }


# ============================================================
# ERROR PAGES
# ============================================================

@app.errorhandler(403)
def forbidden(error):
    return "Access denied.", 403


@app.errorhandler(404)
def not_found(error):
    return "Page not found.", 404


# ============================================================
# LOCAL START
# ============================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
