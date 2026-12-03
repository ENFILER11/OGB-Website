from flask import Flask, render_template_string, url_for
from pathlib import Path
import os
import json
import time
from urllib.request import Request, urlopen

app = Flask(__name__)

# ==========================================
# OGB CORE - OG BRO SERVER WEBSITE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "static" / "images"

SERVER_INVITE = "https://discord.gg/57pywv2JPW"
BOT_INVITE = SERVER_INVITE  # bot button opens your server

# ------------------------------------------
# EDIT THESE: rules and roles shown on the site
# ------------------------------------------

RULES = [
    ("🤝", "Respect everyone", "No insults, harassment or hate. Treat every member like a bro."),
    ("🚫", "No spam or ads", "No spam, self-promo or unwanted invite links."),
    ("🔞", "Keep it clean", "No NSFW or disturbing content anywhere in the server."),
    ("🎮", "Play fair", "No cheating, hacking or toxic behavior in matches."),
    ("🔊", "Voice etiquette", "No mic spam, ear-rape or soundboard abuse."),
    ("🛡️", "Follow the staff", "Listen to staff decisions. Questions? Ask politely."),
]

ROLES = [
    ("🔥", "4v4 Player", "For 4v4 matches"),
    ("⚔️", "1v1 Player", "For 1v1 matches"),
    ("💻", "PC Player", "Plays on PC"),
    ("📱", "Mobile Player", "Plays on mobile"),
    ("🎤", "Singer", "For the singers of the server"),
]

# ------------------------------------------
# Live server stats (cached for 5 minutes)
# ------------------------------------------

_stats_cache = {"time": 0, "data": None}


def get_stats():
    now = time.time()
    if now - _stats_cache["time"] < 300:
        return _stats_cache["data"]

    data = None
    try:
        code = SERVER_INVITE.rstrip("/").split("/")[-1]
        url = f"https://discord.com/api/v10/invites/{code}?with_counts=true"
        req = Request(url, headers={"User-Agent": "OGBCoreSite/1.0"})
        with urlopen(req, timeout=5) as resp:
            info = json.load(resp)
        members = info.get("approximate_member_count")
        online = info.get("approximate_presence_count")
        if members is not None:
            data = {"members": members, "online": online}
    except Exception:
        data = None

    _stats_cache["time"] = now
    _stats_cache["data"] = data
    return data


HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OGB CORE | OG BRO SERVER</title>
<meta name="description" content="OGB CORE - The heart of OG BRO SERVER.">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:Arial,Helvetica,sans-serif;background:#080510;color:#fff;line-height:1.6}
a{color:inherit;text-decoration:none}
.container{width:90%;max-width:1200px;margin:auto}

nav{position:sticky;top:0;z-index:1000;background:rgba(10,5,25,.96);border-bottom:1px solid #39205e;backdrop-filter:blur(12px)}
.nav-inner{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:18px 0}
.logo{font-size:24px;font-weight:900;color:#c084fc;text-shadow:0 0 15px #8b5cf6;white-space:nowrap}
.nav-links{display:flex;flex-wrap:wrap;gap:18px;font-size:14px}
.nav-links a{color:#ddd6fe;transition:.2s}
.nav-links a:hover{color:#c084fc}

.btn{display:inline-block;padding:13px 22px;border-radius:12px;font-weight:bold;text-align:center;border:1px solid #a855f7;background:linear-gradient(135deg,#7c3aed,#9333ea);color:#fff;transition:.2s;cursor:pointer}
.btn:hover{transform:translateY(-3px);box-shadow:0 0 25px #7c3aed80}
.btn-outline{background:transparent;border:1px solid #8b5cf6}
.btn-free{background:linear-gradient(135deg,#6d28d9,#a855f7);border:none}

.hero{min-height:580px;display:flex;align-items:center;text-align:center;padding:70px 0;background:radial-gradient(circle at 50% 30%,#4c1d9580,transparent 60%),#080510}
.hero h1{font-size:clamp(42px,8vw,85px);line-height:1.1;margin-bottom:20px;text-shadow:0 0 30px #8b5cf6}
.hero h1 span{color:#c084fc}
.hero p{color:#ddd6fe;font-size:18px;max-width:700px;margin:0 auto 25px}
.hero-buttons{display:flex;justify-content:center;flex-wrap:wrap;gap:14px;margin-top:25px}
.hero-banner{width:100%;max-width:1000px;max-height:350px;object-fit:cover;border-radius:20px;margin-bottom:35px;border:1px solid #7c3aed;box-shadow:0 0 35px #7c3aed40}

.stats{display:flex;justify-content:center;flex-wrap:wrap;gap:12px;margin:0 auto 25px}
.stat{display:inline-flex;align-items:center;gap:8px;padding:8px 18px;border-radius:30px;background:#160b2c;border:1px solid #6d28d9;color:#e9d5ff;font-weight:bold;font-size:15px}
.dot{width:10px;height:10px;border-radius:50%;background:#22c55e;box-shadow:0 0 10px #22c55e}
.dot-purple{background:#a855f7;box-shadow:0 0 10px #a855f7}

section{padding:80px 0}
.section-title{text-align:center;font-size:clamp(30px,5vw,45px);margin-bottom:15px;color:#c084fc}
.section-subtitle{text-align:center;color:#bdb4d8;max-width:700px;margin:0 auto 40px}
.section-dark{background:#10091d}

.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:22px}
.card{background:linear-gradient(145deg,#1a1030,#10091d);border:1px solid #39205e;border-radius:18px;padding:25px;transition:.25s}
.card:hover{transform:translateY(-5px);border-color:#a855f7;box-shadow:0 0 25px #7c3aed25}
.card h3{color:#d8b4fe;margin-bottom:12px;font-size:21px}
.card p{color:#c4b5fd}
.card-icon{font-size:32px;margin-bottom:12px}

.command{background:#080510;border:1px solid #39205e;border-radius:10px;padding:12px 15px;margin-top:10px;color:#d8b4fe;font-family:monospace;overflow-wrap:anywhere}

.rule-num{display:inline-block;min-width:32px;height:32px;line-height:32px;text-align:center;border-radius:50%;background:#6d28d9;color:#fff;font-weight:bold;font-size:14px;margin-right:8px}

.role-chip{display:inline-block;padding:3px 12px;border-radius:30px;background:#2a1457;border:1px solid #6d28d9;color:#e9d5ff;font-size:13px;margin-top:6px}

.showcase{text-align:center;background:radial-gradient(circle at center,#4c1d9540,transparent 65%)}
.showcase-box{max-width:850px;margin:auto;padding:35px;border:1px solid #6d28d9;border-radius:20px;background:#160b2c}

.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}
.gallery img{width:100%;height:220px;object-fit:cover;border-radius:15px;border:1px solid #39205e;transition:.2s}
.gallery img:hover{transform:scale(1.03);border-color:#a855f7}
.tour{grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}
.tour img{height:auto;max-height:520px;object-fit:contain;background:#05030a}

.free-service{background:radial-gradient(circle at top,#581c8750,transparent 70%),#10091d}
.free-label{display:inline-block;background:#6d28d9;color:#fff;padding:7px 16px;border-radius:30px;font-weight:bold;margin-bottom:20px}
.service-box{max-width:900px;margin:auto;text-align:center;padding:40px 25px;border:1px solid #7c3aed;border-radius:22px;background:#160b2c;box-shadow:0 0 35px #7c3aed20}
.service-box h2{font-size:clamp(30px,5vw,48px);color:#d8b4fe;margin-bottom:15px}
.service-box p{color:#ddd6fe;margin-bottom:20px}
.service-list{list-style:none;margin:25px 0;color:#e9d5ff}
.service-list li{margin:10px 0}

.contact{text-align:center;background:#080510}
.contact p{color:#c4b5fd;margin:15px 0 25px}

.dashboard-hero{text-align:center;padding:70px 0;background:#10091d}
.dashboard-hero h1{color:#c084fc;font-size:45px}

footer{background:#05030a;border-top:1px solid #39205e;padding:30px 0;text-align:center;color:#a78bfa;font-size:14px}
footer p{margin:5px 0}

@media (max-width:700px){
.nav-inner{flex-direction:column;gap:12px}
.nav-links{justify-content:center;gap:12px;font-size:13px}
.hero{min-height:auto;padding:50px 0}
section{padding:55px 0}
.hero p{font-size:16px}
.showcase-box{padding:25px 18px}
.service-box{padding:30px 18px}
.btn{width:100%}
.hero-buttons{flex-direction:column}
}
</style>
</head>
<body>

<nav>
<div class="container nav-inner">
<a class="logo" href="/">OGB CORE</a>
<div class="nav-links">
<a href="/">Home</a>
<a href="/#features">Features</a>
<a href="/#commands">Commands</a>
<a href="/#rules">Rules</a>
<a href="/#roles">Roles</a>
<a href="/#tour">Tour</a>
<a href="/#gallery">Photos</a>
<a href="/dashboard">Dashboard</a>
<a href="/#contact">Contact</a>
</div>
</div>
</nav>

{% if page == "home" %}

<header class="hero">
<div class="container">
{% if banner %}<img class="hero-banner" src="{{ banner }}" alt="OGB CORE gaming banner">{% endif %}
<h1>OGB <span>CORE</span></h1>
<p>The powerful Discord bot for OG BRO SERVER. Music, welcome system, XP, level roles, AFK tools and server features.</p>

{% if stats %}
<div class="stats">
<span class="stat"><span class="dot dot-purple"></span>{{ stats.members }} Members</span>
{% if stats.online is not none %}
<span class="stat"><span class="dot"></span>{{ stats.online }} Online</span>
{% endif %}
</div>
{% endif %}

<div class="hero-buttons">
<a class="btn" href="{{ server_invite }}" target="_blank">Join OG BRO SERVER</a>
{% if bot_invite_ok %}<a class="btn btn-outline" href="{{ bot_invite }}" target="_blank">Get OGB CORE</a>{% endif %}
<a class="btn btn-outline" href="/dashboard">Open Dashboard</a>
</div>
</div>
</header>

<section id="features">
<div class="container">
<h2 class="section-title">OGB CORE Features</h2>
<p class="section-subtitle">Powerful tools to help manage and enjoy your community.</p>
<div class="cards">
<div class="card"><div class="card-icon">🎵</div><h3>Music System</h3><p>Music commands and playlist features for your server.</p></div>
<div class="card"><div class="card-icon">👋</div><h3>Welcome System</h3><p>Welcome new members and help them find their way.</p></div>
<div class="card"><div class="card-icon">🛡️</div><h3>Server Protection</h3><p>Moderation tools to help keep your community safe.</p></div>
<div class="card"><div class="card-icon">⭐</div><h3>XP &amp; Level Roles</h3><p>Reward active members with experience and roles.</p></div>
<div class="card"><div class="card-icon">🎙️</div><h3>Voice Tools</h3><p>Voice channel tools and AFK features.</p></div>
<div class="card"><div class="card-icon">⚙️</div><h3>Server Utilities</h3><p>Useful commands for your Discord community.</p></div>
</div>
</div>
</section>

<section id="commands" class="section-dark">
<div class="container">
<h2 class="section-title">Command Center</h2>
<p class="section-subtitle">Example commands for OGB CORE. Check your bot's actual prefix and commands.</p>
<div class="cards">
<div class="card"><h3>General</h3>
<div class="command">OGB help</div><div class="command">OGB ping</div><div class="command">OGB userinfo</div></div>
<div class="card"><h3>Music</h3>
<div class="command">OGB play</div><div class="command">OGB pause</div><div class="command">OGB resume</div><div class="command">OGB skip</div></div>
<div class="card"><h3>Voice</h3>
<div class="command">OGB join</div><div class="command">OGB leave</div><div class="command">OGB lock</div><div class="command">OGB unlock</div></div>
<div class="card"><h3>Moderation</h3>
<div class="command">OGB ban</div><div class="command">OGB kick</div><div class="command">OGB timeout</div><div class="command">OGB clear</div></div>
</div>
</div>
</section>

<section id="rules">
<div class="container">
<h2 class="section-title">Server Rules</h2>
<p class="section-subtitle">Read these before you join. Stay active, respect everyone, enjoy.</p>
<div class="cards">
{% for icon, title, text in rules %}
<div class="card">
<h3><span class="rule-num">{{ loop.index }}</span>{{ icon }} {{ title }}</h3>
<p>{{ text }}</p>
</div>
{% endfor %}
</div>
</div>
</section>

<section id="roles" class="section-dark">
<div class="container">
<h2 class="section-title">Pick Your Roles</h2>
<p class="section-subtitle">Choose your roles in #get-roles after you join.</p>
<div class="cards">
{% for icon, title, text in roles %}
<div class="card">
<div class="card-icon">{{ icon }}</div>
<h3>{{ title }}</h3>
<p>{{ text }}</p>
<span class="role-chip">Self-role</span>
</div>
{% endfor %}
</div>
</div>
</section>

<section id="tour" class="showcase">
<div class="container">
<div class="showcase-box" style="max-width:1000px;">
<h2 class="section-title">Server Tour</h2>
<p class="section-subtitle">A look inside OG BRO SERVER: channels, welcome card and roles panel.</p>
{% if tour_photos %}
<div class="gallery tour">
{% for photo in tour_photos %}
<img src="{{ url_for('static', filename='images/' + photo) }}" alt="OG BRO SERVER tour" loading="lazy">
{% endfor %}
</div>
{% else %}
<p class="section-subtitle">Add screenshots named tour-1.png, tour-2.png... to static/images to show them here.</p>
{% endif %}
<div style="margin-top:30px;">
<a class="btn" href="{{ server_invite }}" target="_blank">Join Our Community</a>
</div>
</div>
</div>
</section>

<section id="gallery" class="section-dark">
<div class="container">
<h2 class="section-title">Our Gallery</h2>
<p class="section-subtitle">Screenshots and images from OG BRO SERVER.</p>
{% if photos %}
<div class="gallery">
{% for photo in photos %}
<img src="{{ url_for('static', filename='images/' + photo) }}" alt="OG BRO SERVER photo" loading="lazy">
{% endfor %}
</div>
{% else %}
<p class="section-subtitle">Add your photos to static/images to display them here.</p>
{% endif %}
</div>
</section>

<section class="free-service" id="create-server">
<div class="container">
<div class="service-box">
<span class="free-label">100% FREE FOR NOW</span>
<h2>Create Your Own Discord Server</h2>
<p>Want to build your own community but don't know how to create or configure a Discord server? Our OG BRO SERVER team can help you!</p>
<ul class="service-list">
<li>✓ Help creating your Discord server</li>
<li>✓ Channels and categories setup</li>
<li>✓ Roles and permissions setup</li>
<li>✓ Bot and welcome system setup</li>
<li>✓ Basic server organization</li>
</ul>
<p>Contact our team on OG BRO SERVER and tell us what kind of community you want.</p>
<div class="hero-buttons">
<a class="btn btn-free" href="{{ server_invite }}" target="_blank">🛠️ Create My Server — FREE</a>
<a class="btn btn-outline" href="{{ server_invite }}" target="_blank">Contact Our Team</a>
</div>
<p style="margin-top:20px;font-size:13px;">Free service for now. Contact the team to check availability and arrange setup.</p>
</div>
</div>
</section>

<section id="contact" class="contact">
<div class="container">
<h2 class="section-title">Contact Us</h2>
<p>Need help with OGB CORE or want your own Discord server? Join our community and contact the team.</p>
<a class="btn" href="{{ server_invite }}" target="_blank">Contact OG BRO SERVER</a>
</div>
</section>

{% else %}

<section class="dashboard-hero">
<div class="container">
<h1>OGB CORE Dashboard</h1>
<p style="color:#ddd6fe;margin:15px 0 25px;">Welcome to the OGB CORE website dashboard.</p>
{% if stats %}
<div class="stats">
<span class="stat"><span class="dot dot-purple"></span>{{ stats.members }} Members</span>
{% if stats.online is not none %}
<span class="stat"><span class="dot"></span>{{ stats.online }} Online</span>
{% endif %}
</div>
{% endif %}
<a class="btn" href="{{ server_invite }}" target="_blank">Join OG BRO SERVER</a>
</div>
</section>

<section>
<div class="container">
<h2 class="section-title">Dashboard Overview</h2>
<p class="section-subtitle">This is a website information dashboard. It is not connected to live Discord bot settings yet.</p>
<div class="cards">
<div class="card"><h3>🎵 Music</h3><p>Music features and commands.</p></div>
<div class="card"><h3>👋 Welcome</h3><p>Welcome system information.</p></div>
<div class="card"><h3>⭐ XP System</h3><p>Experience and level roles information.</p></div>
<div class="card"><h3>🛡️ Moderation</h3><p>Moderation tools information.</p></div>
<div class="card"><h3>🎙️ Voice</h3><p>Voice channel and AFK tools information.</p></div>
<div class="card"><h3>🛠️ Free Server Setup</h3><p>Our team can help you create a Discord server.</p>
<a class="btn btn-free" href="{{ server_invite }}" target="_blank">Request FREE Setup</a></div>
</div>
<div style="text-align:center;margin-top:35px;"><a class="btn btn-outline" href="/">Back to Home</a></div>
</div>
</section>

{% endif %}

<footer>
<div class="container">
<p><strong>OG BRO SERVER</strong></p>
<p>Powered by <strong>OGB CORE</strong></p>
<p>© 2026 OG BRO SERVER. All rights reserved.</p>
</div>
</footer>

</body>
</html>
"""

# ==========================================
# IMAGE FUNCTIONS
# ==========================================

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def list_images():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    return sorted(
        f.name
        for f in IMAGE_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in ALLOWED_EXTENSIONS
    )


def get_photos():
    # Everything except the banner and the tour screenshots
    return [
        n for n in list_images()
        if not n.lower().startswith(("banner", "tour"))
    ]


def get_tour_photos():
    return [n for n in list_images() if n.lower().startswith("tour")]


def get_banner():
    for name in ("banner.png", "banner.jpg", "banner.jpeg", "banner.webp"):
        if (IMAGE_DIR / name).exists():
            return url_for("static", filename="images/" + name)
    return None


# ==========================================
# ROUTES
# ==========================================

def common_context():
    return dict(
        server_invite=SERVER_INVITE,
        bot_invite=BOT_INVITE,
        bot_invite_ok=BOT_INVITE.startswith("http"),
        stats=get_stats(),
    )


@app.route("/")
def home():
    return render_template_string(
        HTML,
        page="home",
        banner=get_banner(),
        photos=get_photos(),
        tour_photos=get_tour_photos(),
        rules=RULES,
        roles=ROLES,
        **common_context(),
    )


@app.route("/dashboard")
def dashboard():
    return render_template_string(
        HTML,
        page="dashboard",
        banner=None,
        photos=[],
        tour_photos=[],
        rules=RULES,
        roles=ROLES,
        **common_context(),
    )


if __name__ == "__main__":
    # Set FLASK_DEBUG=1 only while testing on your own device
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )