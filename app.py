
import os
import json
import secrets
from pathlib import Path
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template_string, request, redirect,
    url_for, session, flash, abort
)
from werkzeug.security import check_password_hash

# ============================================================
# OGB CORE WEBSITE 8.0
# GAMING / ESPORTS — NEON PURPLE + BLACK
# ============================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("Set SECRET_KEY in PowerShell first.")

SERVER_NAME = "OG BRO SERVER"
BOT_NAME = "OGB CORE"

SERVER_INVITE = os.getenv(
    "SERVER_INVITE",
    "https://discord.gg/57pywv2JPW"
)
BOT_INVITE = os.getenv("BOT_INVITE", "")
CONTACT_EMAIL = os.getenv("CONTACT_EMAIL", "")
DASHBOARD_PASSWORD = os.getenv("DASHBOARD_PASSWORD", "")
PASSWORD_HASH = os.getenv("PASSWORD_HASH", "")
PORT = int(os.getenv("PORT", "5000"))

SETTINGS_FILE = Path(__file__).with_name("ogb_settings.json")


# ============================================================
# COMMAND CATALOGUE
# ============================================================

COMMANDS = {
    "Welcome": [
        "/welcome setup", "/welcome disable", "/welcome channel",
        "/welcome message", "/welcome embed", "/welcome test",
        "/welcome background", "/welcome autorole",
        "/welcome goodbye", "/welcome goodbye-message",
    ],
    "Verification": [
        "/verification setup", "/verification panel",
        "/verification approve", "/verification remove",
        "/verification lockdown", "/verification unlock",
        "/verification status", "/verification logs",
    ],
    "Protection": [
        "/protection enable", "/protection disable",
        "/protection status", "/protection antispam",
        "/protection antiraid", "/protection antilink",
        "/protection antiinvite", "/protection antimention",
        "/protection antibot", "/protection antinuke",
        "/protection whitelist", "/protection blacklist",
    ],
    "Moderation": [
        "/ban", "/unban", "/kick", "/timeout", "/untimeout",
        "/mute", "/unmute", "/warn", "/warnings", "/clear",
        "/purge", "/slowmode", "/lock", "/unlock", "/hide",
        "/unhide", "/nick", "/role add", "/role remove", "/modlogs",
    ],
    "Music": [
        "/play", "/pause", "/resume", "/skip", "/skipto",
        "/stop", "/leave", "/join", "/queue", "/nowplaying",
        "/volume", "/shuffle", "/loop", "/autoplay", "/lyrics",
        "/search", "/playlist create", "/playlist add",
        "/playlist remove", "/playlist load", "/playlist save",
        "/playlist list", "/playlist delete",
    ],
    "XP & Levels": [
        "/xp", "/rank", "/leaderboard", "/level", "/levels",
        "/xp add", "/xp remove", "/xp reset", "/xp settings",
        "/xp enable", "/xp disable", "/levelrole add",
        "/levelrole remove", "/levelrole list",
    ],
    "Temporary Voice": [
        "/tempvoice setup", "/tempvoice enable",
        "/tempvoice disable", "/tempvoice limit",
        "/tempvoice rename", "/tempvoice lock",
        "/tempvoice unlock", "/tempvoice hide",
        "/tempvoice show", "/tempvoice claim",
        "/tempvoice transfer", "/tempvoice kick",
        "/tempvoice permit", "/tempvoice reject",
        "/tempvoice bitrate",
    ],
    "AFK": [
        "/afk", "/afk remove", "/afk settings",
        "/afk channel", "/afk timeout", "/afk status",
    ],
    "Self Roles": [
        "/selfrole setup", "/selfrole create",
        "/selfrole delete", "/selfrole panel",
        "/selfrole add", "/selfrole remove", "/selfrole list",
    ],
    "Rewards": [
        "/reward add", "/reward remove",
        "/reward list", "/reward settings", "/reward claim",
    ],
    "Logging": [
        "/logs setup", "/logs member", "/logs moderation",
        "/logs messages", "/logs voice", "/logs roles",
        "/logs channels", "/logs server", "/logs enable",
        "/logs disable",
    ],
    "Utility": [
        "/avatar", "/banner", "/userinfo", "/serverinfo",
        "/botinfo", "/ping", "/uptime", "/invite", "/help",
        "/poll", "/suggest", "/remind", "/calculator",
        "/translate", "/embed",
    ],
    "Giveaways": [
        "/giveaway start", "/giveaway end",
        "/giveaway reroll", "/giveaway cancel",
        "/giveaway list",
    ],
    "Tickets": [
        "/ticket setup", "/ticket panel", "/ticket close",
        "/ticket reopen", "/ticket add", "/ticket remove",
        "/ticket claim", "/ticket transcript",
    ],
    "Server Management": [
        "/server setup", "/server announcement",
        "/server rules", "/server lock", "/server unlock",
        "/server backup", "/server stats",
        "/server autorole", "/server settings",
    ],
    "Owner": [
        "/owner reload", "/owner shutdown", "/owner restart",
        "/owner sync", "/owner maintenance",
        "/owner blacklist", "/owner whitelist", "/owner stats",
    ],
    "🎮 Games": [
        "/rps", "/guess", "/trivia", "/wordgame",
        "/tictactoe", "/connect4", "/gameprofile",
        "/gamestats", "/gameleaderboard", "/dailychallenge",
    ],
}


# ============================================================
# WEBSITE FEATURES
# ============================================================

FEATURES = [
    ("🛡️", "Server Protection",
     "Anti-spam, anti-raid, link filters and moderation safeguards."),
    ("👋", "Welcome System",
     "Welcome messages, goodbye messages and automatic roles."),
    ("🎵", "Music System",
     "Music commands with compatible Lavalink sources."),
    ("🎮", "Games",
     "Trivia, word games, Rock Paper Scissors and more."),
    ("⭐", "XP & Levels",
     "Member ranks, leaderboards and level rewards."),
    ("🎙️", "Temporary Voice",
     "Create and manage temporary voice rooms."),
    ("🎭", "Self Roles",
     "Gaming, platforms, languages and more."),
    ("🎫", "Ticket System",
     "Support panels, ticket claims and transcripts."),
    ("📋", "Logging",
     "Member, moderation, message and voice event logs."),
]


# ============================================================
# BASE DESIGN — NEON PURPLE / BLACK
# ============================================================

BASE_STYLE = r"""
:root {
    --bg:#080710;
    --panel:#121020;
    --purple:#9b5cff;
    --pink:#d45cff;
    --text:#f7f3ff;
    --muted:#aaa2bd;
    --line:#30264b;
}

* { box-sizing:border-box; }

html { scroll-behavior:smooth; }

body {
    margin:0;
    background:
        radial-gradient(circle at 75% 0%,#28134a 0,transparent 34%),
        var(--bg);
    color:var(--text);
    font-family:Inter,Segoe UI,Arial,sans-serif;
}

a { color:inherit; text-decoration:none; }

.wrap { width:min(1160px,92%); margin:auto; }

.nav {
    position:sticky;
    top:0;
    z-index:20;
    background:#090713ef;
    backdrop-filter:blur(14px);
    border-bottom:1px solid var(--line);
}

.navin {
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:18px;
    padding:15px 0;
}

.brand { font-weight:900; letter-spacing:1px; font-size:19px; }
.brand b { color:#bd8cff; }

.links {
    display:flex;
    gap:20px;
    align-items:center;
    color:var(--muted);
    font-size:14px;
}

.links a:hover { color:white; }

.btn {
    display:inline-flex;
    align-items:center;
    justify-content:center;
    padding:11px 17px;
    border-radius:12px;
    background:linear-gradient(100deg,#873dff,#c04fff);
    color:white;
    font-weight:800;
    border:0;
    cursor:pointer;
    box-shadow:0 8px 28px #8c38ff35;
}

.btn.secondary {
    background:#211a34;
    border:1px solid #49366e;
    box-shadow:none;
}

.hero {
    position:relative;
    isolation:isolate;
    min-height:560px;
    padding:82px 0 62px;
    display:grid;
    grid-template-columns:1.15fr .85fr;
    gap:30px;
    align-items:center;
}

.hero::before {
    content:"";
    position:absolute;
    inset:5% -5% 0 25%;
    z-index:-1;
    background:radial-gradient(ellipse,#8b35ff25,transparent 68%);
    filter:blur(18px);
    pointer-events:none;
}

.eyebrow {
    color:#c99cff;
    font-size:12px;
    font-weight:900;
    letter-spacing:2px;
    text-transform:uppercase;
}

.hero h1 {
    font-size:clamp(42px,7vw,72px);
    line-height:1.02;
    margin:14px 0;
}

.grad {
    background:linear-gradient(90deg,#fff,#bd8bff,#f18bff);
    -webkit-background-clip:text;
    background-clip:text;
    color:transparent;
}

.glowline {
    height:2px;
    width:90px;
    margin:18px 0;
    background:linear-gradient(90deg,#8c42ff,#ee8bff,transparent);
    box-shadow:0 0 18px #bd70ff;
}

.lead {
    color:var(--muted);
    font-size:17px;
    line-height:1.7;
    max-width:620px;
}

.heroart {
    position:relative;
    overflow:hidden;
    border:1px solid #53347a;
    border-radius:28px;
    padding:28px;
    background:
        linear-gradient(145deg,#21133aee,#100e1dee),
        url("https://images.unsplash.com/photo-1542751371-adc38448a05e?auto=format&fit=crop&w=1200&q=85") center/cover;
    box-shadow:0 0 70px #8a37ff25;
    text-align:center;
}

.heroart::after {
    content:"OGB";
    position:absolute;
    right:-12px;
    bottom:-42px;
    color:#ffffff09;
    font-size:130px;
    font-weight:1000;
    pointer-events:none;
}

.orb {
    width:170px;
    height:170px;
    margin:10px auto 20px;
    border-radius:50%;
    display:grid;
    place-items:center;
    font-size:58px;
    background:radial-gradient(circle,#d6a5ff,#873dff 55%,#28104b 72%);
    box-shadow:0 0 55px #a34aff80;
}

section { padding:46px 0; }

.sectionhead {
    display:flex;
    justify-content:space-between;
    gap:20px;
    align-items:end;
    margin-bottom:22px;
}

.sectionhead h2 { font-size:30px; margin:7px 0; }

.muted { color:var(--muted); }

.grid,.showcase,.teamgrid,.stepgrid,.faqgrid {
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:15px;
}

.card,.teamcard,.stepcard,.faqcard {
    background:linear-gradient(145deg,#17132a,#100e1b);
    border:1px solid var(--line);
    border-radius:17px;
    padding:21px;
}

.card h3,.show h3 { margin:10px 0; }

.card p,.show p {
    color:var(--muted);
    line-height:1.6;
}

.emoji { font-size:27px; }

.show {
    overflow:hidden;
    border:1px solid var(--line);
    border-radius:17px;
    background:#121020;
}

.show img {
    width:100%;
    height:155px;
    object-fit:cover;
    display:block;
}

.showcontent { padding:18px; }

.showtag,.pill {
    display:inline-block;
    border:1px solid #63458d;
    border-radius:30px;
    padding:7px 11px;
    color:#d7baff;
    font-size:11px;
    font-weight:800;
    letter-spacing:.5px;
}

.statgrid {
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:14px;
}

.stat {
    padding:20px;
    background:#151126;
    border:1px solid var(--line);
    border-radius:15px;
}

.stat strong {
    display:block;
    font-size:27px;
    color:#c69aff;
}

footer {
    border-top:1px solid var(--line);
    padding:25px 0;
    color:var(--muted);
    font-size:13px;
}

.field {
    width:100%;
    padding:13px;
    margin:8px 0 15px;
    border-radius:10px;
    border:1px solid #493b62;
    background:#090812;
    color:white;
}

.alert {
    padding:11px;
    border-radius:10px;
    background:#3a1830;
    color:#ffd9ee;
    margin:10px 0;
}

.dashgrid {
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:14px;
}

.status { color:#ffcb78; }

form.card label {
    display:block;
    margin:15px 0 6px;
    color:#d8cbea;
    font-weight:700;
    font-size:14px;
}

form.card input:not([type=checkbox]),
form.card textarea,
form.card select {
    width:100%;
    padding:12px 13px;
    border-radius:10px;
    border:1px solid #493b62;
    background:#090812;
    color:#fff;
    margin:5px 0 10px;
    font:inherit;
}

form.card textarea { resize:vertical; }

form.card input[type=checkbox] {
    accent-color:#a66bff;
    width:17px;
    height:17px;
}

form.card label.checkline {
    display:flex;
    align-items:center;
    gap:10px;
    margin:12px 0;
}

form.card hr {
    border:0;
    border-top:1px solid var(--line);
    margin:28px 0;
}

.small { font-size:12px; color:var(--muted); }


/* =========================================
   COMMANDS PAGE — PROFESSIONAL REDESIGN
========================================= */

.commandbox {
    margin-top:28px;
    padding:25px;
    background:linear-gradient(145deg,#171128,#0d0b18);
    border:1px solid #49316c;
    border-radius:22px;
    box-shadow:0 15px 50px #0006;
}

.toolbar {
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:14px;
    flex-wrap:wrap;
    margin-bottom:20px;
}

.search {
    flex:1;
    min-width:220px;
    padding:15px 18px;
    color:white;
    background:#090812;
    border:1px solid #60418b;
    border-radius:12px;
    outline:none;
    font-size:15px;
}

.search:focus {
    border-color:#bd83ff;
    box-shadow:0 0 15px #9b5cff45;
}

.tabs {
    display:flex;
    gap:9px;
    overflow-x:auto;
    padding:8px 0 16px;
    scrollbar-width:thin;
}

.tab {
    flex:0 0 auto;
    padding:10px 15px;
    color:#d6c9e8;
    background:#211a34;
    border:1px solid #49366e;
    border-radius:10px;
    cursor:pointer;
    font-weight:700;
}

.tab:hover,.tab.active {
    color:white;
    background:linear-gradient(110deg,#7835d9,#b34ce8);
    border-color:#c18aff;
    box-shadow:0 0 16px #9b5cff40;
}

.cmdlist {
    display:grid;
    grid-template-columns:repeat(2,minmax(0,1fr));
    gap:12px;
    margin-top:15px;
}

.cmd {
    min-width:0;
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:10px;
    padding:14px;
    color:#f5edff;
    background:#0c0a16;
    border:1px solid #302344;
    border-radius:12px;
    transition:.2s;
}

.cmd:hover {
    transform:translateY(-2px);
    border-color:#a76aff;
    background:#191128;
}

.cmd span {
    overflow-wrap:anywhere;
    font-family:Consolas,monospace;
    font-weight:700;
    font-size:14px;
}

.copy {
    flex:0 0 auto;
    padding:8px 13px;
    color:white;
    background:#7136c5;
    border:1px solid #a56aff;
    border-radius:9px;
    cursor:pointer;
    font-weight:800;
}

.copy:hover { background:#a34aff; }

.copyall-wrap {
    margin-top:22px;
    text-align:center;
}

.copyall {
    padding:13px 22px;
    color:white;
    background:linear-gradient(100deg,#7835d9,#c04fff);
    border:0;
    border-radius:12px;
    cursor:pointer;
    font-weight:900;
    box-shadow:0 8px 25px #8c38ff35;
}

.copyall:hover { filter:brightness(1.15); }

.formbox {
    max-width:460px;
    margin:70px auto;
    padding:30px;
    background:#151126;
    border:1px solid #49316c;
    border-radius:20px;
}

@media(max-width:850px) {
    .hero { grid-template-columns:1fr; padding-top:55px; }
    .grid,.showcase { grid-template-columns:repeat(2,1fr); }
    .dashgrid,.statgrid,.teamgrid,.stepgrid,.faqgrid {
        grid-template-columns:repeat(2,1fr);
    }
}

@media(max-width:560px) {
    .links a:not(.btn) { display:none; }
    .grid,.showcase,.cmdlist,.dashgrid,.statgrid,
    .teamgrid,.stepgrid,.faqgrid { grid-template-columns:1fr; }
    .show img { height:190px; }
    .sectionhead { display:block; }
    .hero h1 { font-size:44px; }
    .commandbox { padding:15px; }
    .toolbar { align-items:stretch; }
}


/* END OF BASE STYLE */
"""


# ============================================================
# MAIN HTML LAYOUT
# ============================================================

LAYOUT = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | OGB CORE</title>
<style>{{ style }}</style>
</head>
<body>

<div class="nav">
    <div class="wrap navin">
        <a class="brand" href="{{ url_for('home') }}">
            OGB <b>CORE</b>
        </a>
        <div class="links">
            <a href="{{ url_for('home') }}#features">Features</a>
            <a href="{{ url_for('commands') }}">Commands</a>
            <a href="{{ url_for('home') }}#showcase">Showcase</a>
            <a href="{{ url_for('dashboard') }}">Dashboard</a>
            <a class="btn" href="{{ server_invite }}"
               target="_blank" rel="noopener">Join Server</a>
        </div>
    </div>
</div>

{{ body|safe }}

<footer>
    <div class="wrap">
        © {{ year }} OGB CORE · {{ server_name }}
        <span style="float:right">Gaming Edition · Version 8.0</span>
    </div>
</footer>

<script>
async function copyText(text, button) {
    const oldLabel = button.textContent;

    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
        } else {
            const area = document.createElement("textarea");
            area.value = text;
            area.setAttribute("readonly", "");
            area.style.position = "fixed";
            area.style.opacity = "0";
            document.body.appendChild(area);
            area.select();
            const copied = document.execCommand("copy");
            area.remove();
            if (!copied) throw new Error("Copy failed");
        }
        button.textContent = "Copied!";
    } catch (error) {
        button.textContent = "Copy failed";
    }

    window.setTimeout(() => {
        button.textContent = oldLabel;
    }, 1200);
}
</script>

</body>
</html>
"""

# ============================================================
# HOMEPAGE
# ============================================================

HOME_BODY = r"""
<main>

<div class="wrap hero">
    <div>
        <div class="eyebrow">NEXT-GEN DISCORD GAMING PLATFORM</div>

        <h1>
            LEVEL UP YOUR<br>
            <span class="grad">COMMUNITY.</span>
        </h1>

        <div class="glowline"></div>

        <p class="lead">
            Welcome to OG BRO SERVER, powered by OGB CORE.
            Your gaming community hub for protection, moderation,
            music, voice rooms, self-roles, XP systems and custom
            Discord experiences.
        </p>

        <p style="display:flex;gap:10px;flex-wrap:wrap">
            <a class="btn" href="{{ url_for('commands') }}">
                Explore Commands
            </a>
            <a class="btn secondary" href="{{ server_invite }}"
               target="_blank" rel="noopener">
                Join OG BRO SERVER
            </a>
        </p>

        <div style="display:flex;gap:9px;flex-wrap:wrap;margin-top:22px">
            <span class="pill">⚡ Slash Commands</span>
            <span class="pill">🛡️ Protection</span>
            <span class="pill">🎮 Gaming</span>
        </div>
    </div>

    <div class="heroart">
        <div class="orb">⚡</div>
        <div class="eyebrow">OG BRO SERVER PRESENTS</div>
        <h2 style="font-size:34px;margin:8px">OGB CORE</h2>
        <p class="muted">PROTECT · CONNECT · PLAY · DOMINATE</p>
        <span class="pill">GAMING EDITION 8.0</span>
    </div>
</div>


<section id="about">
 <div class="wrap">
  <div class="eyebrow">ABOUT OGB</div>
  <h2>Built for communities that play together</h2>
  <p class="lead">
   OG BRO SERVER brings gamers and creators together with organised
   channels, useful bots and a community-first experience.
   OGB CORE is designed to make server management easier.
  </p>
 </div>
</section>


<section id="features">
 <div class="wrap">
  <div class="sectionhead">
   <div>
    <div class="eyebrow">BOT SYSTEMS</div>
    <h2>One bot. More control.</h2>
   </div>
   <p class="muted">Tools for your Discord server</p>
  </div>

  <div class="grid">
   {% for icon, name, desc in features %}
   <div class="card">
    <div class="emoji">{{ icon }}</div>
    <h3>{{ name }}</h3>
    <p>{{ desc }}</p>
   </div>
   {% endfor %}
  </div>
 </div>
</section>


<section id="services">
 <div class="wrap">
  <div class="eyebrow">WHAT WE CAN BUILD</div>
  <h2>Our services</h2>

  <div class="grid">
   <article class="card">
    <div class="emoji">🎮</div>
    <h3>Discord Server Creation</h3>
    <p>Gaming categories, channels, roles, permissions and a clean server layout.</p>
   </article>

   <article class="card">
    <div class="emoji">🤖</div>
    <h3>Custom Bot Development</h3>
    <p>Custom slash commands, automation, moderation and community tools.</p>
   </article>

   <article class="card">
    <div class="emoji">🛡️</div>
    <h3>Protection Setup</h3>
    <p>Verification, moderation safeguards, logging and anti-spam configuration.</p>
   </article>

   <article class="card">
    <div class="emoji">🎵</div>
    <h3>Music & Voice Systems</h3>
    <p>Music setup, temporary voice rooms and member-friendly voice tools.</p>
   </article>
  </div>
 </div>
</section>


<section id="showcase">
 <div class="wrap">
  <div class="eyebrow">GAMING SHOWCASE</div>
  <h2>Our world. Our community.</h2>

  <p class="lead">
   A look at gaming setups, teamwork and technology behind our projects.
  </p>

  <div class="showcase">

   <article class="show">
    <img
     src="https://images.unsplash.com/photo-1542751371-adc38448a05e?auto=format&fit=crop&w=900&q=85"
     alt="Esports gaming arena"
     loading="lazy">
    <div class="showcontent">
     <div class="emoji">🏆</div>
     <h3>Esports Atmosphere</h3>
     <p>Gaming-first community look and feel.</p>
     <span class="showtag">GAMING</span>
    </div>
   </article>

   <article class="show">
    <img
     src="https://images.unsplash.com/photo-1511512578047-dfb367046420?auto=format&fit=crop&w=900&q=85"
     alt="Gaming controller"
     loading="lazy">
    <div class="showcontent">
     <div class="emoji">🎮</div>
     <h3>Gaming Setup</h3>
     <p>Spaces for players to connect and play.</p>
     <span class="showtag">COMMUNITY</span>
    </div>
   </article>

   <article class="show">
    <img
     src="https://images.unsplash.com/photo-1519389950473-47ba0277781c?auto=format&fit=crop&w=900&q=85"
     alt="Team working together"
     loading="lazy">
    <div class="showcontent">
     <div class="emoji">🤝</div>
     <h3>Teamwork</h3>
     <p>Building better communities together.</p>
     <span class="showtag">TEAM</span>
    </div>
   </article>

   <article class="show">
    <img
     src="https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=85"
     alt="Electronic circuit board"
     loading="lazy">
    <div class="showcontent">
     <div class="emoji">⚙️</div>
     <h3>Technology</h3>
     <p>Custom tools and digital experiences.</p>
     <span class="showtag">DEVELOPMENT</span>
    </div>
   </article>

  </div>
 </div>
</section>


<section id="how-it-works">
 <div class="wrap">
  <div class="eyebrow">GET STARTED</div>
  <h2>How it works</h2>

  <div class="stepgrid">
   <div class="stepcard">
    <div class="emoji">01</div>
    <h3>Join the server</h3>
    <p>Visit OG BRO SERVER and explore the community.</p>
   </div>

   <div class="stepcard">
    <div class="emoji">02</div>
    <h3>Choose what you need</h3>
    <p>Browse OGB CORE commands and services.</p>
   </div>

   <div class="stepcard">
    <div class="emoji">03</div>
    <h3>Build your community</h3>
    <p>Set up the features your Discord community needs.</p>
   </div>
  </div>
 </div>
</section>


<section id="team">
 <div class="wrap">
  <div class="eyebrow">THE PEOPLE BEHIND OGB</div>
  <h2>Meet the team</h2>

  <div class="teamgrid">
   <div class="teamcard">
    <div class="emoji">👑</div>
    <h3>ENFILER YT</h3>
    <p>Owner · OG BRO SERVER</p>
   </div>

   <div class="teamcard">
    <div class="emoji">⚡</div>
    <h3>OGB X LIGHT</h3>
    <p>Co-founder · OG BRO SERVER</p>
   </div>

   <div class="teamcard">
    <div class="emoji">🤖</div>
    <h3>OGB CORE</h3>
    <p>Community bot project</p>
   </div>
  </div>
 </div>
</section>


<section id="faq">
 <div class="wrap">
  <div class="eyebrow">FAQ</div>
  <h2>Quick answers</h2>

  <div class="faqgrid">
   <div class="faqcard">
    <h3>Is OGB CORE connected to Discord?</h3>
    <p>
     The website catalogue is separate from the live bot.
     Live actions require a connected bot backend.
    </p>
   </div>

   <div class="faqcard">
    <h3>Can you create Discord servers?</h3>
    <p>
     Yes. We can help plan categories, channels, roles and permissions.
    </p>
   </div>

   <div class="faqcard">
    <h3>Can I copy commands?</h3>
    <p>
     Yes. Use the Copy button beside each command or copy all visible commands.
    </p>
   </div>
  </div>
 </div>
</section>


<section id="contact">
 <div class="wrap">
  <div class="card"
       style="display:flex;justify-content:space-between;gap:20px;align-items:center;flex-wrap:wrap">
   <div>
    <div class="eyebrow">JOIN THE COMMUNITY</div>
    <h2>Ready to level up?</h2>
    <p>Join OG BRO SERVER and discover OGB CORE.</p>
   </div>

   <a class="btn" href="{{ server_invite }}"
      target="_blank" rel="noopener">
      Join Discord
   </a>
  </div>
 </div>
</section>

</main>
"""


# ============================================================
# COMMANDS PAGE
# ============================================================

COMMANDS_BODY = r"""
<main class="wrap">
<section>

    <div class="eyebrow">OGB CORE COMMAND CENTER</div>

    <h1 style="font-size:42px">
        All <span class="grad">Slash Commands</span>
    </h1>

    <p class="lead">
        Explore the command catalogue. Search, filter and copy commands.
    </p>

    <div class="commandbox">

        <div class="toolbar">
            <input
                id="search"
                class="search"
                placeholder="🔎 Search commands..."
                oninput="filterCommands()">

            <span class="pill">{{ total }} commands listed</span>
        </div>

        <div class="tabs" id="tabs">

            <button class="tab active"
                    onclick="setCategory('all',this)">
                All Commands
            </button>

            {% for category in commands %}
            <button class="tab"
                    onclick="setCategory({{ category|tojson }},this)">
                {{ category }}
            </button>
            {% endfor %}

        </div>

        <div class="cmdlist" id="cmdlist">

            {% for category, items in commands.items() %}
                {% for cmd in items %}

                <div class="cmd"
                     data-category="{{ category }}"
                     data-command="{{ cmd }}">

                    <span>{{ cmd }}</span>

                    <button class="copy"
                            onclick="copyText({{ cmd|tojson }},this)">
                        Copy
                    </button>

                </div>

                {% endfor %}
            {% endfor %}

        </div>

        <p id="empty" class="muted" style="display:none">
            No matching commands found.
        </p>

        <div class="copyall-wrap">
            <button class="copyall" onclick="copyAllVisible(this)">
                📋 Copy All Visible Commands
            </button>
        </div>

    </div>

    <p class="small" style="margin-top:16px">
        This is the command catalogue. Commands must be implemented
        and synced in the Discord bot before they work in Discord.
    </p>

</section>
</main>

<script>
let activeCategory = "all";

function setCategory(category, button) {
    activeCategory = category;

    document.querySelectorAll(".tab").forEach(tab => {
        tab.classList.remove("active");
    });

    button.classList.add("active");
    filterCommands();
}

function filterCommands() {
    const query = document
        .getElementById("search")
        .value
        .toLowerCase();

    let shown = 0;

    document.querySelectorAll(".cmd").forEach(command => {
        const categoryMatch =
            activeCategory === "all" ||
            command.dataset.category === activeCategory;

        const textMatch =
            command.dataset.command.toLowerCase().includes(query);

        const visible = categoryMatch && textMatch;

        command.style.display = visible ? "flex" : "none";

        if (visible) shown++;
    });

    document.getElementById("empty").style.display =
        shown ? "none" : "block";
}

function copyAllVisible(button) {
    const commands = Array.from(
        document.querySelectorAll(".cmd")
    )
    .filter(row => row.style.display !== "none")
    .map(row => row.dataset.command);

    if (commands.length) {
        copyText(commands.join("\n"), button);
    }
}
</script>
"""


# ============================================================
# OWNER LOGIN PAGE
# ============================================================

LOGIN_BODY = r"""
<main class="wrap">

<form class="formbox" method="POST">

    <div class="eyebrow">PRIVATE ACCESS</div>

    <h1>
        Owner <span class="grad">Login</span>
    </h1>

    <p class="muted">
        Sign in to open the OGB CORE owner dashboard.
    </p>

    <input type="hidden" name="csrf" value="{{ csrf }}">

    <label>Password</label>

    <input
        class="field"
        type="password"
        name="password"
        placeholder="Owner password"
        required
        autofocus>

    {% with messages = get_flashed_messages() %}
        {% for msg in messages %}
        <div class="alert">{{ msg }}</div>
        {% endfor %}
    {% endwith %}

    <button class="btn" style="width:100%" type="submit">
        Unlock Dashboard
    </button>

</form>
</main>
"""


# ============================================================
# OWNER DASHBOARD
# ============================================================

DASH_BODY = r"""
<main class="wrap">
<section>

    <div class="sectionhead">
        <div>
            <div class="eyebrow">OGB CORE · OWNER ACCESS</div>
            <h1>Owner <span class="grad">Control Center</span></h1>
            <p class="muted">
                Manage your website settings and review bot modules.
            </p>
        </div>

        <a class="btn secondary" href="{{ url_for('logout') }}">
            Log out
        </a>
    </div>

    {% with messages = get_flashed_messages() %}
        {% for message in messages %}
        <div class="alert">{{ message }}</div>
        {% endfor %}
    {% endwith %}

    <div class="dashgrid">

        <div class="card">
            <div class="eyebrow">Website</div>
            <h2>ONLINE</h2>
            <p class="muted">Flask website is running.</p>
        </div>

        <div class="card">
            <div class="eyebrow">Discord Bot</div>
            <h2 class="status">NOT CONNECTED</h2>
            <p class="muted">Live status needs backend integration.</p>
        </div>

        <div class="card">
            <div class="eyebrow">Commands Listed</div>
            <h2>{{ total }}</h2>
            <p class="muted">Commands in the website catalogue.</p>
        </div>

        <div class="card">
            <div class="eyebrow">Saved Settings</div>
            <h2>{{ saved_count }}</h2>
            <p class="muted">Website-side preferences.</p>
        </div>

    </div>


    <div class="grid" style="margin-top:22px">

        <a class="card" href="#bot">
            <div class="emoji">🤖</div>
            <h3>Bot Management</h3>
            <p>Bot information and command centre.</p>
        </a>

        <a class="card" href="#server">
            <div class="emoji">🏠</div>
            <h3>Server Management</h3>
            <p>Server details and community links.</p>
        </a>

        <a class="card" href="#moderation">
            <div class="emoji">🛡️</div>
            <h3>Moderation</h3>
            <p>Moderation preferences.</p>
        </a>

        <a class="card" href="#protection">
            <div class="emoji">🔐</div>
            <h3>Protection</h3>
            <p>Anti-spam and anti-raid preferences.</p>
        </a>

        <a class="card" href="#welcome">
            <div class="emoji">👋</div>
            <h3>Welcome System</h3>
            <p>Welcome message and channel settings.</p>
        </a>

        <a class="card" href="#music">
            <div class="emoji">🎵</div>
            <h3>Music Control</h3>
            <p>Music source preferences.</p>
        </a>

        <a class="card" href="#roles">
            <div class="emoji">🎭</div>
            <h3>Self Roles</h3>
            <p>Role panel preferences.</p>
        </a>

        <a class="card" href="#levels">
            <div class="emoji">🏆</div>
            <h3>XP & Rewards</h3>
            <p>AFK and XP preferences.</p>
        </a>

        <a class="card" href="#logs">
            <div class="emoji">📋</div>
            <h3>Logs</h3>
            <p>Logging channel settings.</p>
        </a>

        <a class="card" href="#owner">
            <div class="emoji">⚙️</div>
            <h3>Owner Settings</h3>
            <p>Save preferences and review project status.</p>
        </a>

    </div>


    <form method="POST"
          action="{{ url_for('dashboard') }}"
          class="card"
          style="margin-top:24px">

        <input type="hidden" name="csrf" value="{{ csrf }}">

        <div id="bot">
            <div class="eyebrow">01 · BOT MANAGEMENT</div>
            <h2>OGB CORE</h2>
            <p class="muted">
                Website and Discord bot are separate until
                a secure backend connection is implemented.
            </p>
            <a class="btn secondary" href="{{ url_for('commands') }}">
                Open Commands
            </a>
        </div>

        <hr>

        <div id="server">
            <div class="eyebrow">02 · SERVER MANAGEMENT</div>
            <h2>Community Settings</h2>

            <label>Server display name</label>
            <input name="server_display_name"
                   value="{{ settings.server_display_name }}"
                   maxlength="80">

            <label>Announcement channel</label>
            <input name="announcement_channel"
                   value="{{ settings.announcement_channel }}"
                   maxlength="100">

            <label>Rules channel</label>
            <input name="rules_channel"
                   value="{{ settings.rules_channel }}"
                   maxlength="100">
        </div>

        <hr>

        <div id="moderation">
            <div class="eyebrow">03 · MODERATION</div>
            <h2>Moderation Preferences</h2>

            <label>Default slowmode (seconds)</label>
            <input type="number" min="0" max="21600"
                   name="slowmode_seconds"
                   value="{{ settings.slowmode_seconds }}">

            <label>Moderator log channel</label>
            <input name="mod_log_channel"
                   value="{{ settings.mod_log_channel }}"
                   maxlength="100">
        </div>

        <hr>

        <div id="protection">
            <div class="eyebrow">04 · PROTECTION</div>
            <h2>Protection Preferences</h2>

            <label class="checkline">
                <input type="checkbox" name="pref_antispam"
                {% if settings.pref_antispam %}checked{% endif %}>
                Anti-spam
            </label>

            <label class="checkline">
                <input type="checkbox" name="pref_antiraid"
                {% if settings.pref_antiraid %}checked{% endif %}>
                Anti-raid
            </label>

            <label class="checkline">
                <input type="checkbox" name="pref_antilink"
                {% if settings.pref_antilink %}checked{% endif %}>
                Anti-link
            </label>

            <label class="checkline">
                <input type="checkbox" name="pref_antinuke"
                {% if settings.pref_antinuke %}checked{% endif %}>
                Anti-nuke
            </label>

            <p class="small">
                These are saved preferences, not active Discord protection.
            </p>
        </div>

        <hr>

        <div id="welcome">
            <div class="eyebrow">05 · WELCOME SYSTEM</div>
            <h2>Welcome Settings</h2>

            <label>Welcome channel</label>
            <input name="welcome_channel"
                   value="{{ settings.welcome_channel }}"
                   maxlength="100">

            <label>Welcome message</label>
            <textarea name="welcome_message"
                      rows="3"
                      maxlength="500">{{ settings.welcome_message }}</textarea>
        </div>

        <hr>

        <div id="music">
            <div class="eyebrow">06 · MUSIC CONTROL</div>
            <h2>Music Preferences</h2>

            <label>Preferred source</label>
            <select name="music_provider">
                {% for provider in providers %}
                <option value="{{ provider }}"
                {% if settings.music_provider == provider %}selected{% endif %}>
                    {{ provider }}
                </option>
                {% endfor %}
            </select>

            <label>Music channel</label>
            <input name="music_channel"
                   value="{{ settings.music_channel }}"
                   maxlength="100">
        </div>

        <hr>

        <div id="roles">
            <div class="eyebrow">07 · SELF ROLES</div>
            <h2>Role Panel Settings</h2>

            <label>Self-role channel</label>
            <input name="selfrole_channel"
                   value="{{ settings.selfrole_channel }}"
                   maxlength="100">

            <label>Role groups</label>
            <input name="selfrole_groups"
                   value="{{ settings.selfrole_groups }}"
                   maxlength="200">
        </div>

        <hr>

        <div id="levels">
            <div class="eyebrow">08 · XP & REWARDS</div>
            <h2>Community Activity</h2>

            <label>AFK voice timeout (minutes)</label>
            <input type="number" min="1" max="240"
                   name="afk_minutes"
                   value="{{ settings.afk_minutes }}">

            <label>XP channel</label>
            <input name="xp_channel"
                   value="{{ settings.xp_channel }}"
                   maxlength="100">
        </div>

        <hr>

        <div id="logs">
            <div class="eyebrow">09 · LOGS</div>
            <h2>Logging Preferences</h2>

            <label>General logs channel</label>
            <input name="logs_channel"
                   value="{{ settings.logs_channel }}"
                   maxlength="100">

            <p class="small">
                Real Discord logs require bot backend integration.
            </p>
        </div>

        <hr>

        <div id="owner">
            <div class="eyebrow">10 · OWNER SETTINGS</div>
            <h2>Save All Settings</h2>

            <p class="muted">
                Preferences are stored in ogb_settings.json.
            </p>

            <button class="btn" type="submit">
                Save Dashboard Settings
            </button>
        </div>

    </form>

    <p class="small">
        Last refreshed: {{ now }}
    </p>

</section>
</main>
"""


# ============================================================
# DEFAULT DASHBOARD SETTINGS
# ============================================================

DEFAULT_SETTINGS = {
    "server_display_name": SERVER_NAME,
    "announcement_channel": "",
    "rules_channel": "",
    "slowmode_seconds": "0",
    "mod_log_channel": "",
    "pref_antispam": False,
    "pref_antiraid": False,
    "pref_antilink": False,
    "pref_antinuke": False,
    "welcome_channel": "",
    "welcome_message": "Welcome to OG BRO SERVER! Enjoy your stay.",
    "music_provider": "YouTube",
    "music_channel": "",
    "selfrole_channel": "",
    "selfrole_groups": "Gaming, Platform, Language, Time zone, Personality",
    "afk_minutes": "15",
    "xp_channel": "",
    "logs_channel": "",
}

PROVIDERS = [
    "YouTube",
    "Spotify (track resolution required)",
    "SoundCloud",
    "Apple Music (integration required)",
    "Deezer (integration required)",
    "Auto / supported sources",
]


# ============================================================
# SETTINGS FUNCTIONS
# ============================================================

def load_dashboard_settings():
    settings = DEFAULT_SETTINGS.copy()

    try:
        if SETTINGS_FILE.exists():
            stored = json.loads(
                SETTINGS_FILE.read_text(encoding="utf-8")
            )

            if isinstance(stored, dict):
                for key in settings:
                    if key in stored:
                        settings[key] = stored[key]

    except (OSError, ValueError, TypeError):
        pass

    return settings


def save_dashboard_settings(settings):
    SETTINGS_FILE.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


# ============================================================
# PAGE RENDERER
# ============================================================

def render_page(title, body, **context):
    html = render_template_string(
        LAYOUT,
        title=title,
        body=render_template_string(body, **context),
        style=BASE_STYLE,
        year=datetime.now().year,
        server_name=SERVER_NAME,
        server_invite=SERVER_INVITE,
    )
    return html


# ============================================================
# OWNER PASSWORD CHECK
# ============================================================

def owner_password_ok(candidate):
    if PASSWORD_HASH:
        return check_password_hash(PASSWORD_HASH, candidate)

    if not DASHBOARD_PASSWORD:
        return False

    return secrets.compare_digest(
        DASHBOARD_PASSWORD,
        candidate
    )


# ============================================================
# LOGIN REQUIRED
# ============================================================

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)

    return wrapper


# ============================================================
# SECURITY HEADERS
# ============================================================

@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store"
    return response


# ============================================================
# HOMEPAGE ROUTE
# ============================================================

@app.route("/")
def home():
    return render_page(
        "Home",
        HOME_BODY,
        features=FEATURES,
        server_invite=SERVER_INVITE,
    )


# ============================================================
# COMMANDS ROUTE
# ============================================================

@app.route("/commands")
def commands():
    total = sum(len(items) for items in COMMANDS.values())

    return render_page(
        "Commands",
        COMMANDS_BODY,
        commands=COMMANDS,
        total=total,
    )


# ============================================================
# LOGIN ROUTE
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if not DASHBOARD_PASSWORD and not PASSWORD_HASH:
        return (
            "Dashboard password is not configured. "
            "Set DASHBOARD_PASSWORD or PASSWORD_HASH.",
            503
        )

    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        token = session.get("csrf_token", "")

        if (
            not token
            or not secrets.compare_digest(
                token,
                request.form.get("csrf", "")
            )
        ):
            abort(400, "Invalid form token. Refresh and try again.")

        if owner_password_ok(request.form.get("password", "")):
            session.clear()
            session["logged_in"] = True
            session["csrf_token"] = secrets.token_urlsafe(32)

            return redirect(url_for("dashboard"))

        flash("Incorrect password. Please try again.")

    if not session.get("csrf_token"):
        session["csrf_token"] = secrets.token_urlsafe(32)

    return render_page(
        "Login",
        LOGIN_BODY,
        csrf=session["csrf_token"],
    )


# ============================================================
# DASHBOARD ROUTE
# ============================================================

@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    settings = load_dashboard_settings()

    if request.method == "POST":
        token = session.get("csrf_token", "")

        if (
            not token
            or not secrets.compare_digest(
                token,
                request.form.get("csrf", "")
            )
        ):
            abort(400, "Invalid form token. Refresh and try again.")

        text_fields = [
            "server_display_name",
            "announcement_channel",
            "rules_channel",
            "slowmode_seconds",
            "mod_log_channel",
            "welcome_channel",
            "welcome_message",
            "music_provider",
            "music_channel",
            "selfrole_channel",
            "selfrole_groups",
            "afk_minutes",
            "xp_channel",
            "logs_channel",
        ]

        for key in text_fields:
            settings[key] = request.form.get(key, "").strip()

        for key in (
            "pref_antispam",
            "pref_antiraid",
            "pref_antilink",
            "pref_antinuke",
        ):
            settings[key] = request.form.get(key) == "on"

        try:
            settings["slowmode_seconds"] = str(
                max(0, min(21600, int(settings["slowmode_seconds"] or 0)))
            )

            settings["afk_minutes"] = str(
                max(1, min(240, int(settings["afk_minutes"] or 15)))
            )

        except ValueError:
            flash("Enter valid slowmode and AFK timeout numbers.")
            return redirect(url_for("dashboard"))

        try:
            save_dashboard_settings(settings)
            flash("Dashboard settings saved successfully.")

        except OSError:
            flash("Could not save settings. Check folder permissions.")

        return redirect(url_for("dashboard"))

    total = sum(len(items) for items in COMMANDS.values())

    return render_page(
        "Owner Dashboard",
        DASH_BODY,
        total=total,
        settings=settings,
        providers=PROVIDERS,
        saved_count=sum(
            1 for value in settings.values()
            if value not in ("", False, None)
        ),
        csrf=session.setdefault(
            "csrf_token",
            secrets.token_urlsafe(32)
        ),
        now=datetime.now().strftime("%d %b %Y, %H:%M:%S"),
    )


# ============================================================
# LOGOUT ROUTE
# ============================================================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():
    return {
        "status": "ok",
        "site": BOT_NAME,
        "time": datetime.utcnow().isoformat() + "Z",
    }


# ============================================================
# START WEBSITE
# ============================================================

if __name__ == "__main__":
    if not DASHBOARD_PASSWORD and not PASSWORD_HASH:
        print(
            "WARNING: Set DASHBOARD_PASSWORD "
            "before using the owner dashboard."
        )

    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False,
    )
