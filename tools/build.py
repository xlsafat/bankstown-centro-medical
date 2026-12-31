#!/usr/bin/env python3
"""Generates the static pages for Bankstown Centro Medical Practice.

Edit the data near the top (phone, address, services, team, FAQ), then run:
    python3 tools/build.py
from the repo root. It rewrites the .html files in the repo root, plus the
Arabic (ar/) and Chinese (zh/) versions. Their wording is in translations.py.
It also writes llms.txt and index.md, the plain-text versions for AI agents.
"""
import html as htmllib
import json
import re
import os
import sys

sys.dont_write_bytecode = True
from i18n import Translator, norm
from translations import T, SAME, PATTERNS

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# ------------------------------------------------------------------ data
NAME = "Bankstown Centro Medical Practice"
PHONE = "(02) 8103 1111"
PHONE_HREF = "tel:+61281031111"
AH_PHONE = "(02) 8103 1088"
AH_PHONE_HREF = "tel:+61281031088"
FAX = "(02) 8103 1100"
EMAIL = "reception@bankstownmed.com.au"
ADDR1 = "Shop 247A, Bankstown Central"
ADDR2 = "North Terrace, Bankstown NSW 2200"
ADDR_HINT = "Inside Pharmacy 4 Less, next to Woolworths"
DOMAIN = "https://bankstowncentro.com.au"
# Short addresses that .htaccess redirects to our-team.html and visit-us.html.
# Full addresses, because the redirects only exist on the live site.
ABOUT_URL = DOMAIN + "/about"
CONTACT_URL = DOMAIN + "/contact"
BOOK = "https://www.hotdoc.com.au/medical-centres/bankstown-NSW-2200/bankstown-centro-medical-centre/doctors"
HEALTHENGINE = "https://healthengine.com.au/medical-centre/nsw/bankstown/bankstown-centro-medical-practice/s101600"
MAPS_DIR = "https://www.google.com/maps/dir/?api=1&destination=Bankstown+Centro+Medical+Practice,+North+Terrace,+Bankstown+NSW+2200"
MAP_EMBED = "https://maps.google.com/maps?q=Bankstown%20Centro%20Medical%20Practice%2C%20North%20Terrace%2C%20Bankstown%20NSW%202200&z=16&output=embed"

EXT = 'target="_blank" rel="noopener"'
CUR = ' aria-current="page"'

# ------------------------------------------------------------------ icons
ICONS = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "play": '<path d="M7 4.5v15l13-7.5z"/>',
    "pause": '<path d="M8 4v16M16 4v16"/>',
    "arrow": '<path d="M5 12h14M13 5l7 7-7 7"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
    "steth": '<path d="M5 3v6a5 5 0 0 0 10 0V3"/><path d="M10 14v2a5 5 0 0 0 10 0v-2"/><circle cx="20" cy="12" r="2"/>',
    "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21.2l8.8-8.8a5.5 5.5 0 0 0 0-7.8z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 4 10 15 15 0 0 1-4 10 15 15 0 0 1-4-10 15 15 0 0 1 4-10z"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "alert": '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    "pill": '<path d="m10.5 20.5 10-10a4.9 4.9 0 1 0-7-7l-10 10a4.9 4.9 0 1 0 7 7zM8.5 8.5l7 7"/>',
    "flask": '<path d="M9 2v6L4 18a2 2 0 0 0 1.8 3h12.4a2 2 0 0 0 1.8-3L15 8V2M8 2h8M7 15h10"/>',
    "car": '<path d="M5 17h14v-5l-2-5H7l-2 5zM5 17v2M19 17v2M3 12h18"/><circle cx="8" cy="14.5" r=".5"/><circle cx="16" cy="14.5" r=".5"/>',
    "bus": '<rect x="4" y="3" width="16" height="15" rx="2"/><path d="M4 11h16M8 18v3M16 18v3M8 15h.01M16 15h.01"/>',
    "access": '<circle cx="12" cy="4" r="2"/><path d="M19 13v-2a7 7 0 0 0-7-7"/><path d="M5 9h7l-1 5h5l2 6"/><path d="M9.5 21a5 5 0 0 1-3.4-8.6"/>',
    "text": '<path d="M4 7V4h16v3M9 20h6M12 4v16"/>',
    "syringe": '<path d="m18 2 4 4M17 7l3-3M19 9 8.7 19.3a2.4 2.4 0 0 1-3.4 0l-.6-.6a2.4 2.4 0 0 1 0-3.4L15 5M9 11l4 4M5 19l-3 3M14 4l6 6"/>',
    "baby": '<circle cx="12" cy="8" r="5"/><path d="M9 8h.01M15 8h.01M10 10.5a3 3 0 0 0 4 0M8 21v-4a4 4 0 0 1 8 0v4"/>',
    "brain": '<path d="M12 5a3 3 0 1 0-6 .1 4 4 0 0 0-2.5 5.8A4 4 0 0 0 6 18a4 4 0 0 0 6 1V5zM12 5a3 3 0 1 1 6 .1 4 4 0 0 1 2.5 5.8A4 4 0 0 1 18 18a4 4 0 0 1-6 1"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "apple": '<path d="M12 7c-2-2-7-1.5-7 4 0 4 3 9 5 9 1 0 1.3-.5 2-.5s1 .5 2 .5c2 0 5-5 5-9 0-5.5-5-6-7-4zM12 7c0-2 1-4 3-4"/>',
    "bone": '<path d="M17 10c.7-.7 1.7-.7 2.8-.4a2.5 2.5 0 0 0 .3-4.7 2.5 2.5 0 0 0-4.8-.3c.3 1.1.3 2-.3 2.8l-5 5c-.7.7-1.7.7-2.8.4a2.5 2.5 0 0 0-.3 4.8 2.5 2.5 0 0 0 4.7.3c-.3-1.1-.3-2.1.4-2.8z"/>',
    "foot": '<path d="M4 16v-2.4C4 11.5 3 10.5 3 8c0-2.7 1.5-6 4.5-6C9.4 2 10 3.8 10 5.5c0 3.1-2 5.7-2 8.7V16a2 2 0 1 1-4 0zM20 20v-2.4c0-2.1 1-3.1 1-5.6 0-2.7-1.5-6-4.5-6C14.6 6 14 7.8 14 9.5c0 3.1 2 5.7 2 8.7V20a2 2 0 1 0 4 0z"/>',
    "fax": '<path d="M6 9V2h12v7M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
    "card": '<rect x="1" y="4" width="22" height="16" rx="2"/><path d="M1 10h22"/>',
    "ext": '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6M15 3h6v6M10 14 21 3"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>',
    "drop": '<path d="M12 2.7 6.3 8.3a8 8 0 1 0 11.4 0z"/>',
    "female": '<circle cx="12" cy="9" r="6"/><path d="M12 15v7M9 19h6"/>',
    "weight": '<circle cx="12" cy="5" r="3"/><path d="M6.5 8a2 2 0 0 0-1.9 1.5L2 20h20L19.4 9.5A2 2 0 0 0 17.5 8z"/>',
    "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
    "briefcase": '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
    "video": '<path d="M22 8 16 12l6 4z"/><rect x="2" y="6" width="14" height="12" rx="2"/>',
    "lungs": '<path d="M12 4v8M12 12c-1.5 1-3 1-3 1M12 12c1.5 1 3 1 3 1"/><path d="M8 7C5 7 3 12 3 16c0 2 1 4 3 4 2.5 0 3-2 3-4V9M16 7c3 0 5 5 5 9 0 2-1 4-3 4-2.5 0-3-2-3-4V9"/>',
    "smile": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01"/>',
}

def icon(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true" viewBox="0 0 24 24">{ICONS[name]}</svg>'

# ------------------------------------------------------------------ chrome
NAV = [
    ("index.html", "Home"),
    ("services.html", "Services"),
    ("our-team.html", "Your team"),
    ("visit-us.html", "Visit &amp; contact"),
    ("after-hours.html", "After hours"),
]

HEAD_INIT = """<script>
(function(){document.documentElement.className+=' js';try{var t=localStorage.getItem('bcmp-theme');if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}
if(localStorage.getItem('bcmp-text')==='large'){document.documentElement.setAttribute('data-text','large');}}catch(e){}})();
</script>"""

SCHEMA = {
    "@type": ["LocalBusiness", "MedicalClinic"],
    "@id": DOMAIN + "/#practice",
    "name": NAME,
    "alternateName": ["Bankstown Centro Medical Centre", "Bankstown Centro Medical Center"],
    "url": DOMAIN + "/",
    "logo": DOMAIN + "/assets/img/icon-512.png",
    "image": DOMAIN + "/assets/img/og-image.jpg",
    "telephone": "+61281031111",
    "faxNumber": "+61281031100",
    "email": EMAIL,
    "priceRange": "Bulk billed (Medicare)",
    "isAcceptingNewPatients": True,
    "medicalSpecialty": ["PrimaryCare", "Gynecologic", "Endocrine"],
    "availableLanguage": ["English", "Arabic", "Mandarin"],
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "Shop 247A, Bankstown Central, North Terrace",
        "addressLocality": "Bankstown",
        "addressRegion": "NSW",
        "postalCode": "2200",
        "addressCountry": "AU",
    },
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "23:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday", "Sunday"], "opens": "09:00", "closes": "21:00"},
    ],
    "sameAs": [
        "https://www.hotdoc.com.au/medical-centres/bankstown-NSW-2200/bankstown-centro-medical-centre/doctors",
        HEALTHENGINE,
    ],
}
WEBSITE_SCHEMA = {
    "@type": "WebSite",
    "@id": DOMAIN + "/#website",
    "name": NAME,
    "url": DOMAIN + "/",
    "inLanguage": ["en", "ar", "zh-Hans"],
    "publisher": {"@id": DOMAIN + "/#practice"},
}


def ld_json(data):
    return '\n<script type="application/ld+json">\n' + json.dumps(data, indent=2, ensure_ascii=False) + "\n</script>"


def head(title, desc, path):
    canonical = DOMAIN + "/" + ("" if path == "index.html" else path)
    full_title = title if path == "index.html" else f"{title} | {NAME}"
    schema = ""
    if path == "index.html":
        schema = ld_json({"@context": "https://schema.org", "@graph": [SCHEMA, WEBSITE_SCHEMA]})
        schema += "<!--FAQ-SCHEMA-->"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<!--ALTERNATES-->
<meta name="theme-color" content="#1c2233">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{DOMAIN}/assets/img/og-image.jpg">
<link rel="icon" href="assets/img/icon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/img/icon-180.png">
{HEAD_INIT}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400..700&family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..600&display=swap">
<link rel="stylesheet" href="assets/css/site.css?v=27">{schema}
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>"""


def brand(sub="GP &middot; Specialists &middot; Allied Health"):
    return f"""<a class="brand" href="index.html" aria-label="{NAME} home">
      <img src="assets/img/logo-mark-240.png" alt="" width="48" height="44">
      <span class="brand-text"><span class="brand-name">Bankstown Centro</span><span class="brand-sub">Medical Practice</span></span>
    </a>"""


def header(path):
    links = "\n".join(
        f'        <li><a href="{href}"{CUR if href == path else ""}>{label}</a></li>'
        for href, label in NAV
    )
    mlinks = "\n".join(
        f'      <li><a class="mm-link" href="{href}"{CUR if href == path else ""}>{label}{icon("arrow")}</a></li>'
        for href, label in NAV
    )
    return f"""
<div class="topbar">
  <div class="container topbar-inner">
    <div class="topbar-contact">
      <a href="mailto:{EMAIL}" aria-label="Email {EMAIL}">{icon("mail")}<span>{EMAIL}</span></a>
      <span class="topbar-addr">{icon("pin")}<span>Address: {ADDR1}, {ADDR2}</span></span>
    </div>
    <div class="topbar-end">
      <!--LANG-->
      <a class="topbar-call" href="{PHONE_HREF}"><span class="topbar-call-label">Call now:</span> <strong>{PHONE}</strong></a>
    </div>
  </div>
</div>
<header class="site-header">
  <div class="container header-inner">
    {brand()}
    <nav aria-label="Main">
      <ul class="nav-links">
{links}
      </ul>
    </nav>
    <div class="header-actions">
      <a class="btn btn-primary btn-sm header-book" href="{BOOK}" {EXT} data-book>{icon("calendar")} Book online</a>
      <button class="icon-btn" type="button" data-text-toggle aria-pressed="false" aria-label="Larger text" title="Larger text">A+</button>
      <button class="icon-btn" type="button" data-theme-toggle aria-pressed="false" aria-label="Switch to dark mode" title="Light / dark mode">{icon("moon")}</button>
      <button class="icon-btn menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Menu">{icon("menu", "i i-open")}{icon("x", "i i-close")}</button>
    </div>
  </div>
  <div class="mobile-menu" id="mobile-menu">
    <ul>
{mlinks}
    </ul>
    <!--LANG-->
    <div class="mm-actions">
      <a class="btn btn-outline" href="{PHONE_HREF}">{icon("phone")} Call</a>
      <a class="btn btn-primary" href="{BOOK}" {EXT} data-book>{icon("calendar")} Book</a>
    </div>
  </div>
</header>
<main id="main">"""


def footer():
    return f"""</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        {brand()}
        <p>Bulk billed GP care, specialists and allied health under one roof &mdash; open 7 days inside Bankstown Central.</p>
        <p class="mb-0">We speak English, Arabic &amp; Mandarin.</p>
      </div>
      <div>
        <h3>Contact</h3>
        <ul>
          <li><a href="{PHONE_HREF}">Phone: {PHONE}</a></li>
          <li><a href="{AH_PHONE_HREF}">After hours: {AH_PHONE}</a></li>
          <li>Fax: {FAX}</li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        </ul>
      </div>
      <div>
        <h3>Find us</h3>
        <ul>
          <li>{ADDR1}</li>
          <li>{ADDR2}</li>
          <li>{ADDR_HINT}</li>
          <li><a href="{MAPS_DIR}" {EXT}>Get directions &rarr;</a></li>
        </ul>
      </div>
      <div>
        <h3>Pages</h3>
        <ul>
          <li><a href="services.html">Services</a></li>
          <li><a href="{ABOUT_URL}">Your team</a></li>
          <li><a href="{CONTACT_URL}">Visit &amp; contact</a></li>
          <li><a href="after-hours.html">After hours</a></li>
          <li><a href="privacy-policy.html">Privacy policy</a></li>
        </ul>
      </div>
    </div>
    <p class="ack">We acknowledge the Traditional Custodians of the land on which our practice stands, and pay our respects to Elders past and present.</p>
    <div class="footer-bottom">
      <span>&copy; <span data-year>2026</span> {NAME}</span>
      <span>This website provides general information only and is not a substitute for medical advice.</span>
    </div>
  </div>
</footer>

<nav class="action-bar" aria-label="Quick actions">
  <a href="{PHONE_HREF}">{icon("phone")}Call</a>
  <a class="primary" href="{BOOK}" {EXT} data-book>{icon("calendar")}Book online</a>
  <a href="{MAPS_DIR}" {EXT}>{icon("pin")}Directions</a>
</nav>

<dialog class="book-dialog" id="book-dialog" aria-labelledby="book-dialog-title">
  <div class="bd-inner">
    <button class="bd-close" type="button" data-book-close aria-label="Close">{icon("x")}</button>
    <h2 id="book-dialog-title" tabindex="-1" autofocus>How would you like to <em>book?</em></h2>
    <p class="bd-lead">Choose whichever is easiest for you.</p>
    <div class="bd-options">
      <a class="bd-option" href="{BOOK}" {EXT}>
        <span class="bd-ico">{icon("calendar")}</span>
        <span class="bd-text"><strong>Book on HotDoc</strong><span>Choose your doctor and time online</span></span>
        {icon("arrow", "i bd-arrow")}
      </a>
      <a class="bd-option" href="{HEALTHENGINE}" {EXT}>
        <span class="bd-ico is-green">{icon("calendar")}</span>
        <span class="bd-text"><strong>Book on HealthEngine</strong><span>Book online in a few taps</span></span>
        {icon("arrow", "i bd-arrow")}
      </a>
      <a class="bd-option" href="{PHONE_HREF}">
        <span class="bd-ico is-navy">{icon("phone")}</span>
        <span class="bd-text"><strong>Call reception</strong><span>{PHONE}</span></span>
        {icon("arrow", "i bd-arrow")}
      </a>
    </div>
    <p class="bd-note">{icon("info")}<span>Walk-ins are welcome too. In an emergency, always call <a href="tel:000">000</a>.</span></p>
  </div>
</dialog>

<dialog class="book-dialog promo-dialog" id="promo-dialog" aria-labelledby="promo-title promo-title-2">
  <div class="bd-inner">
    <button class="bd-close" type="button" data-promo-close aria-label="Close">{icon("x")}</button>
    <div class="promo-item">
      <h2 id="promo-title" tabindex="-1" autofocus>100% Medicare <em>bulk billed</em></h2>
      <p>GP visits and allied health, with a valid Medicare card.</p>
    </div>
    <div class="promo-item">
      <h2 id="promo-title-2">Iron infusion <em>available</em></h2>
      <p>Done here at the clinic. Ask reception about the fee.</p>
    </div>
    <div class="promo-actions">
      <a class="btn btn-primary" href="{BOOK}" {EXT} data-book>{icon("calendar")}Book online</a>
      <a class="btn btn-outline" href="{PHONE_HREF}">{icon("phone")}Call {PHONE}</a>
    </div>
  </div>
</dialog>

<script src="assets/js/site.js?v=9" defer></script>
</body>
</html>
"""


# ---- After Hours page runs as a standalone page: no menu, no links back
# ---- to the main site, only after-hours contact details.
def ah_header():
    return f"""
<div class="topbar">
  <div class="container topbar-inner">
    <div class="topbar-contact">
      <span class="topbar-addr">{icon("pin")}<span>Address: {ADDR1}, {ADDR2}</span></span>
    </div>
    <div class="topbar-end">
      <!--LANG-->
      <a class="topbar-call" href="{AH_PHONE_HREF}"><span class="topbar-call-label">After Hours:</span> <strong>{AH_PHONE}</strong></a>
    </div>
  </div>
</div>
<header class="site-header is-ah">
  <div class="container header-inner">
    <span class="brand">
      <img src="assets/img/logo-mark-240.png" alt="" width="48" height="44">
      <span class="brand-text"><span class="brand-name">Bankstown Centro</span><span class="brand-sub">After Hours Doctor</span></span>
    </span>
    <div class="header-actions">
      <a class="btn btn-primary btn-sm ah-call" href="{AH_PHONE_HREF}">{icon("phone")} <span>{AH_PHONE}</span></a>
      <button class="icon-btn" type="button" data-text-toggle aria-pressed="false" aria-label="Larger text" title="Larger text">A+</button>
      <button class="icon-btn" type="button" data-theme-toggle aria-pressed="false" aria-label="Switch to dark mode" title="Light / dark mode">{icon("moon")}</button>
    </div>
  </div>
</header>
<main id="main">"""


def ah_footer():
    return f"""</main>

<footer class="site-footer">
  <div class="container">
    <div class="footer-grid ah-footer-grid">
      <div>
        <span class="brand"><img src="assets/img/logo-mark-240.png" alt="" width="48" height="44"><span class="brand-text"><span class="brand-name">Bankstown Centro</span><span class="brand-sub">After Hours Doctor</span></span></span>
        <p class="mb-0">In an emergency, always call <a href="tel:000">000</a>.</p>
      </div>
      <div>
        <h3>After hours</h3>
        <ul>
          <li><a href="{AH_PHONE_HREF}">Phone: {AH_PHONE}</a></li>
          <li>Mon&ndash;Fri 6:00 pm &ndash; 11:00 pm</li>
          <li>Sat 12:00 pm &ndash; 9:00 pm</li>
          <li>Sun 9:00 am &ndash; 9:00 pm</li>
        </ul>
      </div>
      <div>
        <h3>Find us</h3>
        <ul>
          <li>{ADDR1}</li>
          <li>{ADDR2}</li>
          <li>{ADDR_HINT}</li>
          <li><a href="{MAPS_DIR}" {EXT}>Get directions &rarr;</a></li>
        </ul>
      </div>
    </div>
    <p class="ack">We acknowledge the Traditional Custodians of the land on which our practice stands, and pay our respects to Elders past and present.</p>
    <div class="footer-bottom">
      <span>&copy; <span data-year>2026</span> {NAME}</span>
      <span>This website provides general information only and is not a substitute for medical advice.</span>
    </div>
  </div>
</footer>

<nav class="action-bar ah-action-bar" aria-label="Quick actions">
  <a class="primary" href="{AH_PHONE_HREF}">{icon("phone")}Call {AH_PHONE}</a>
  <a href="{MAPS_DIR}" {EXT}>{icon("pin")}Directions</a>
</nav>

<script src="assets/js/site.js?v=9" defer></script>
</body>
</html>
"""


def page_hero(title, sub, crumb):
    return f"""
<section class="page-hero">
  <div class="container">
    <p class="crumbs"><a href="index.html">Home</a> &rsaquo; {crumb}</p>
    <h1>{title}</h1>
    <p>{sub}</p>
  </div>
</section>"""


# ------------------------------------------------------------------ shared blocks
HOURS_TABLE = f"""<table class="hours-table">
  <caption class="sr-only">Opening hours</caption>
  <tbody>
    <tr data-days="1"><th scope="row">Monday</th><td>9 am &ndash; 6 pm<span class="sub">After hours 6 pm &ndash; 11 pm</span></td></tr>
    <tr data-days="2"><th scope="row">Tuesday</th><td>9 am &ndash; 6 pm<span class="sub">After hours 6 pm &ndash; 11 pm</span></td></tr>
    <tr data-days="3"><th scope="row">Wednesday</th><td>9 am &ndash; 6 pm<span class="sub">After hours 6 pm &ndash; 11 pm</span></td></tr>
    <tr data-days="4"><th scope="row">Thursday</th><td>9 am &ndash; 6 pm<span class="sub">After hours 6 pm &ndash; 11 pm</span></td></tr>
    <tr data-days="5"><th scope="row">Friday</th><td>9 am &ndash; 6 pm<span class="sub">After hours 6 pm &ndash; 11 pm</span></td></tr>
    <tr data-days="6"><th scope="row">Saturday</th><td>9 am &ndash; 9 pm</td></tr>
    <tr data-days="0"><th scope="row">Sunday</th><td>9 am &ndash; 9 pm</td></tr>
  </tbody>
</table>
<p class="muted mt-2" style="font-size:.9rem">The practice is closed when Bankstown Central shopping centre is closed (e.g. some public holidays). Please call ahead on public holidays.</p>"""

STATUS_PILL = f'<span class="status-pill" data-status-pill><span class="dot"></span><span data-status-label>Open 7 days</span></span>'
AH_STATUS_PILL = STATUS_PILL.replace("data-status-pill", 'data-status-pill data-scope="ah"')

MAP = f"""<div class="map-wrap"><iframe title="Map showing {NAME} in Bankstown Central" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></div>"""

BOOK_BAND = f"""
<section class="section">
  <div class="container">
    <div class="band">
      <div>
        <h2>Ready to see a doctor?</h2>
        <p>Book online in under a minute with HotDoc or HealthEngine, or give our friendly reception team a call.</p>
      </div>
      <div class="actions">
        <a class="btn btn-white" href="{BOOK}" {EXT} data-book>{icon("calendar")} Book online</a>
        <a class="btn btn-ghost-light" href="{PHONE_HREF}">{icon("phone")} {PHONE}</a>
      </div>
    </div>
  </div>
</section>"""

# ------------------------------------------------------------------ services data
# GP services shown with an "Available" tag instead of "Bulk billed".
AVAILABLE_TAG = {"Iron infusions", "Medical forms &amp; certificates"}

GP = "gp"; SP = "specialist"; AH = "allied"
SERVICES = [
    (GP, "steth", "General consultations", "Check-ups, coughs and colds, infections, skin concerns, referrals, scripts and everything in between &mdash; for the whole family."),
    (GP, "activity", "Chronic disease management", "Ongoing care plans for diabetes, asthma, heart disease, high blood pressure and other long-term conditions."),
    (GP, "syringe", "Immunisations", "Childhood, adult and travel vaccines, plus seasonal flu shots, recorded on the Australian Immunisation Register."),
    (GP, "female", "Women&rsquo;s health", "Cervical screening, contraception, pregnancy care, menopause support and general women&rsquo;s health with our female GPs."),
    (GP, "users", "Men&rsquo;s health", "Health checks, heart and prostate health, mental wellbeing and lifestyle advice in a relaxed, confidential setting."),
    (GP, "baby", "Children &amp; family health", "Care for babies, kids and teens &mdash; development checks, vaccinations and those unexpected illnesses."),
    (GP, "brain", "Mental health", "Support for stress, anxiety and depression, including GP Mental Health Treatment Plans and referral to our psychologist."),
    (GP, "check", "Health checks", "Preventive health assessments, including 45&ndash;49 and 75+ health checks, to catch problems early."),
    (GP, "drop", "Iron infusions", "In-clinic iron infusions for diagnosed iron deficiency, delivered under GP supervision."),
    (GP, "file", "Medical forms &amp; certificates", "Work and study certificates, plus medicals and forms. Some forms attract a fee &mdash; please ask at reception."),
    (SP, "female", "Obstetrics &amp; gynaecology", "Specialist care for pregnancy, periods, fertility and gynaecological conditions. GP referral letter required."),
    (SP, "weight", "Endocrinology &amp; weight management", "Specialist care for diabetes, thyroid and hormone conditions, and medical weight management. GP referral letter required."),
    (AH, "smile", "Psychology", "Talking therapy for anxiety, depression, stress and life challenges."),
    (AH, "apple", "Dietitian", "Personalised nutrition advice for weight, diabetes, heart health, gut health and more."),
    (AH, "bone", "Physiotherapy", "Treatment and rehabilitation for injuries, back and joint pain, and recovery after surgery."),
]
CAT_META = {
    GP: ("General practice", "Bulk billed with a valid Medicare card", "green"),
    SP: ("Specialists", "Private fees apply &middot; referral letter needed", "blue"),
    AH: ("Allied health", "Bulk billed", "green"),
}

# ------------------------------------------------------------------ team data
TEAM = [
    ("General Practitioners", "gp", [
        ("Dr Magda Mohammed", "General Practitioner", ["Female GP", "Arabic &amp; English", "Bulk billed"], "MM", ""),
        ("Dr Jennifer Huang", "General Practitioner", ["Female GP", "Mandarin &amp; English", "Bulk billed"], "JH", ""),
        ("Dr Ruhi Asna", "General Practitioner", ["Female GP", "English", "Bulk billed"], "RA", ""),
        ("Dr Osama Agami", "General Practitioner", ["Male GP", "Arabic &amp; English", "Bulk billed"], "OA", ""),
    ]),
    ("Specialists", "sp", [
        ("Dr Wafa Al Omari", "Obstetrician &amp; Gynaecologist", ["Female", "Arabic &amp; English", "Referral letter needed"], "WA", "gold"),
        ("Dr Anis Zand Irani", "Endocrinologist", ["Male", "Arabic &amp; English", "Referral letter needed"], "AZ", "gold"),
    ]),
    ("Allied Health", "ah", [
        ("Dr Fayza Al Shamali", "Psychologist", ["Mental health", "Arabic &amp; English", "Bulk billed"], "FA", "green"),
        ("Isaac Zaouk", "Dietitian", ["Nutrition", "Bulk billed"], "IZ", "green"),
        ("Mervin", "Physiotherapist", ["Injury &amp; rehab", "Bulk billed"], "M", "green"),
        ("Miss Fatima", "Physiotherapist", ["Female", "Injury &amp; rehab", "Bulk billed"], "F", "green"),
    ]),
]

# Each doctor's own HotDoc profile (opens straight to their booking page).
# Doctors not listed here fall back to the practice's HotDoc page.
HOTDOC_DOCTOR = BOOK + "/"
DOCTOR_LINKS = {
    "Dr Magda Mohammed": HOTDOC_DOCTOR + "dr-magda-mohammed-4",
    "Dr Jennifer Huang": HOTDOC_DOCTOR + "dr-jennifer-huang",
    "Dr Ruhi Asna": HOTDOC_DOCTOR + "dr-ruhi-asna-1",
    "Dr Wafa Al Omari": HOTDOC_DOCTOR + "dr-wafa-al-omari",
    "Dr Anis Zand Irani": HOTDOC_DOCTOR + "dr-anis-zand-irani",
}

# Profile photos (assets/img/team/). Doctors without a photo show their initials.
# The three below come from the practice's HotDoc profiles.
DOCTOR_PHOTOS = {
    "Dr Jennifer Huang": "assets/img/team/jennifer-huang.jpg",
    "Dr Wafa Al Omari": "assets/img/team/wafa-al-omari.jpg",
    "Dr Anis Zand Irani": "assets/img/team/anis-zand-irani.jpg",
}

# ------------------------------------------------------------------ FAQ
FAQ = [
    ("Do you bulk bill?",
     f"<p>Yes. GP consultations are <strong>bulk billed for patients with a valid Medicare card</strong> &mdash; so there&rsquo;s nothing to pay. Allied health (psychology, dietitian and physiotherapy) is also bulk billed. Specialist appointments and services not covered by Medicare (such as iron infusions, circumcision and some medical forms) attract a fee. Our reception team is happy to explain any costs before your visit.</p>"),
    ("Do I need an appointment, or can I walk in?",
     f"<p>Booking ahead is the best way to avoid waiting &mdash; <a href=\"{BOOK}\" {EXT}>book online with HotDoc</a> or <a href=\"{HEALTHENGINE}\" {EXT}>HealthEngine</a> or call <a href=\"{PHONE_HREF}\">{PHONE}</a>. Walk-ins are welcome &mdash; you&rsquo;ll be seen as soon as a doctor is available.</p>"),
    ("What are your opening hours?",
     "<p>Monday to Friday 9 am &ndash; 6 pm, then <a href=\"after-hours.html\">after hours</a> 6 pm &ndash; 11 pm. Saturday &amp; Sunday 9 am &ndash; 9 pm.</p>"),
    ("Can I see a female doctor?",
     "<p>Yes. Dr Jennifer Huang, Dr Magda Mohammed and Dr Ruhi Asna are female GPs, and Dr Osama Agami is a male GP. Just let us know your preference when you book. <a href=\"our-team.html\">Meet the team</a>.</p>"),
    ("Do your doctors speak other languages?",
     "<p>Yes &mdash; our team speaks <strong>English, Arabic and Mandarin</strong>. Dr Jennifer Huang speaks Mandarin, and most of our other doctors speak Arabic. If you need another language, we can book a free interpreter through TIS National (131&nbsp;450).</p>"),
    ("Where exactly are you inside Bankstown Central?",
     f"<p>We&rsquo;re at <strong>{ADDR1}</strong>, inside Pharmacy 4 Less, right next to Woolworths. There&rsquo;s free parking in the centre. <a href=\"visit-us.html\">See the map and directions</a>.</p>"),
    ("How do I get my test results?",
     "<p>Your doctor will tell you when to expect your results. For anything that needs discussing, we&rsquo;ll ask you to book a follow-up appointment (this can often be a phone consult). For privacy reasons, results are not given out by reception or email.</p>"),
    ("What should I bring to my appointment?",
     "<p>Your <strong>Medicare card</strong>, any concession or DVA card, a list of your current medicines, and any referral letters or recent test results. If you&rsquo;re new to the practice, please arrive 10 minutes early to fill in a short registration form.</p>"),
    ("What payment methods do you accept?",
     "<p>Cash, EFTPOS, Visa, Mastercard and HICAPS (for private health fund claims).</p>"),
]


def faq_html(items):
    out = []
    for i, (q, a) in enumerate(items):
        out.append(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><div class="answer">{a}</div></details>')
    return '<div class="faq">\n' + "\n".join(out) + "\n</div>"


# ------------------------------------------------------------------ plain text for AI agents
def to_md(s):
    """A small piece of page HTML as one line of Markdown."""
    s = re.sub(r'<a href="([^"]+)"[^>]*>(.*?)</a>', lambda m: f"[{m[2]}]({m[1] if ':' in m[1] else DOMAIN + '/' + m[1]})", s)
    s = re.sub(r"</?strong>", "**", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", htmllib.unescape(s)).strip()


def to_text(s):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def faq_schema():
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "@id": DOMAIN + "/#faq",
        "inLanguage": "en",
        "mainEntity": [
            {"@type": "Question", "name": to_text(q), "acceptedAnswer": {"@type": "Answer", "text": to_text(a)}}
            for q, a in FAQ
        ],
    }


SUMMARY = "Bulk billed GP care, specialists and allied health under one roof, open 7 days inside Bankstown Central, Sydney. We speak English, Arabic and Mandarin."


def contact_md():
    return f"""- Phone: {PHONE}
- After hours: {AH_PHONE}
- Fax: {FAX}
- Email: {EMAIL}
- Address: {ADDR1}, {ADDR2} ({ADDR_HINT})
- Book online: [HotDoc]({BOOK}) or [HealthEngine]({HEALTHENGINE})
- In an emergency, always call 000."""


def hours_md():
    rows = re.findall(r'<th scope="row">(.*?)</th><td>(.*?)</td>', HOURS_TABLE)
    note = re.search(r"<p[^>]*>(.*?)</p>", HOURS_TABLE).group(1)
    return "\n".join(f"- {day}: {to_md(h.replace('<span', ', <span')).replace(' ,', ',')}" for day, h in rows) + "\n\n" + to_md(note)


def llms_txt():
    return f"""# {NAME}

> {SUMMARY}

## Contact

{contact_md()}

## Pages

- [Home]({DOMAIN}/): overview, opening hours and frequently asked questions ([Markdown version]({DOMAIN}/index.md))
- [Services]({DOMAIN}/services.html): general practice, specialist and allied health services
- [Your team]({DOMAIN}/our-team.html): GPs, specialists and allied health practitioners, with languages spoken
- [Visit and contact]({DOMAIN}/visit-us.html): address, map, directions, opening hours and what to bring
- [After hours]({DOMAIN}/after-hours.html): evening and weekend doctor
- [Privacy policy]({DOMAIN}/privacy-policy.html): how health information is collected, used and kept

## Other languages

- [Arabic]({DOMAIN}/ar/): the full site in Arabic
- [Simplified Chinese]({DOMAIN}/zh/): the full site in Simplified Chinese
"""


def index_md():
    parts = [f"# {NAME}", SUMMARY, "## Contact and booking", contact_md(), "## Opening hours", hours_md(), "## Services"]
    for cat, (title, note, _) in CAT_META.items():
        parts.append(f"### {title}\n\n{to_md(note)}.")
        parts.append("\n".join(f"- **{to_md(t)}**: {to_md(d)}" for c, _, t, d in SERVICES if c == cat))
    parts.append("## Team")
    for title, _, people in TEAM:
        parts.append(f"### {title}")
        parts.append("\n".join(f"- **{n}**, {to_md(role)}: {to_md(', '.join(tags))}" for n, role, tags, _, _ in people))
    parts.append("## Frequently asked questions")
    parts += [f"### {to_md(q)}\n\n{to_md(a)}" for q, a in FAQ]
    parts.append("## More pages")
    parts.append(f"""- [Services]({DOMAIN}/services.html)
- [Your team]({DOMAIN}/our-team.html)
- [Visit and contact]({DOMAIN}/visit-us.html)
- [After hours]({DOMAIN}/after-hours.html)
- [Privacy policy]({DOMAIN}/privacy-policy.html)""")
    parts.append("This website provides general information only and is not a substitute for medical advice.")
    return "\n\n".join(parts) + "\n"


# ================================================================== PAGES
MARQUEE = "".join(f'<span class="mq-item">{t}</span><span class="mq-star">&#10022;</span>' for t in ["Bulk billed GP care", "Open 7 days", "Walk-ins welcome", "Hello", "<span lang=\"ar\">مرحبا</span>", "<span lang=\"zh\">你好</span>", "Pathology on site", "Female doctors", "Open until 11 pm weeknights", "Allied health bulk billed"])


def index():
    p = "index.html"
    preview = [s for s in SERVICES if s[2] in ("General consultations", "Women&rsquo;s health", "Chronic disease management", "Immunisations", "Mental health", "Iron infusions")]
    svc_cards = "\n".join(
        f'<a class="card svc-tease" href="services.html"><span class="svc-no">0{i + 1}</span><div class="ico{" green" if i % 2 else ""}">{icon(ic)}</div><h3>{t}</h3><p>{d}</p><span class="svc-more">Learn more {icon("arrow")}</span></a>'
        for i, (_, ic, t, d) in enumerate(preview)
    )
    return head(NAME + " | Bulk Billed GP in Bankstown Central",
                "Bulk billed GP, specialists and allied health inside Bankstown Central. Open 7 days, female doctors, Arabic & Mandarin spoken. Book online or call (02) 8103 1111.", p) + header(p) + f"""
<section class="hero has-video">
  <video class="hero-video" autoplay muted loop playsinline preload="metadata" poster="assets/img/family-care-poster.jpg" aria-hidden="true" data-autoplay-video>
    <source src="assets/video/family-care.mp4" type="video/mp4">
  </video>
  <div class="container">
    <div class="hero-copy">
      <h1>Your trusted <em>family medical centre</em> in Bankstown</h1>
      <p class="lead">Caring, bulk billed GP care for every stage of life &mdash; plus specialists and allied health, right inside Bankstown Central. We speak English, Arabic &amp; Mandarin.</p>
      <div class="hero-ctas">
        <a class="btn btn-primary" href="{BOOK}" {EXT} data-book>{icon("calendar")} Make an appointment</a>
        <a class="btn btn-ghost-light" href="{PHONE_HREF}">{icon("phone")} {PHONE}</a>
      </div>
      <p class="hero-emergency">{icon("alert")}<span>In an emergency, always call <a href="tel:000">000</a>.</span></p>
    </div>

    <aside class="hero-cards" aria-label="Opening status and location">
      <div class="glass-card">
        <span class="glass-ico">{icon("clock")}</span>
        <div><span class="glass-label">Opening hours</span>
          <div class="glass-value">Mon&ndash;Fri 9 am&ndash;6 pm<br>After hours 6 pm&ndash;11 pm<br>Sat&ndash;Sun 9 am&ndash;9 pm</div>
          <div class="glass-status">{STATUS_PILL} <span data-status-detail aria-live="polite"></span></div>
        </div>
      </div>
      <a class="glass-card" href="{MAPS_DIR}" {EXT}>
        <span class="glass-ico">{icon("pin")}</span>
        <div><span class="glass-label">Location</span>
          <div class="glass-value">{ADDR1}, {ADDR2}</div>
          <div class="glass-sub">{ADDR_HINT} &middot; Get directions &rarr;</div>
        </div>
      </a>
      <div class="glass-card is-green">
        <span class="glass-ico">{icon("heart")}</span>
        <div><span class="glass-label">Bulk billing</span>
          <div class="glass-value">Bulk billed GP consults for all patients with a valid Medicare card.</div>
        </div>
      </div>
    </aside>
  </div>
  <button class="video-toggle hero-video-toggle" type="button" data-video-toggle aria-label="Pause background video" aria-pressed="false">{icon("pause", "i i-pause")}{icon("play", "i i-play")}</button>
</section>

<section class="quick" aria-label="Quick links">
  <div class="container">
    <div class="quick-grid">
      <a class="quick-tile is-accent" href="{BOOK}" {EXT} data-book><span class="ico">{icon("calendar")}</span><strong>Book online</strong><span>HotDoc or HealthEngine</span></a>
      <a class="quick-tile" href="{PHONE_HREF}"><span class="ico">{icon("phone")}</span><strong>Call reception</strong><span>{PHONE}</span></a>
      <a class="quick-tile" href="after-hours.html"><span class="ico">{icon("moon")}</span><strong>After hours</strong><span>Weeknights 6 pm &ndash; 11 pm</span></a>
      <a class="quick-tile" href="visit-us.html"><span class="ico">{icon("pin")}</span><strong>Find us</strong><span>Next to Woolworths</span></a>
    </div>
  </div>
</section>

<section class="marquee-wrap" aria-label="Highlights">
  <div class="marquee" aria-hidden="true">
    <div class="marquee-track">{MARQUEE}{MARQUEE}</div>
  </div>
  <p class="sr-only">Bulk billed GP care, open 7 days, walk-ins welcome, pathology on site, female doctors, open until 11 pm weeknights.</p>
</section>

<section class="stats" aria-label="At a glance">
  <div class="container stats-grid">
    <div class="stat"><span class="stat-num" data-count="7">7</span><span class="stat-label">days a week, including weekends</span></div>
    <div class="stat"><span class="stat-num" data-count="11" data-suffix=" pm">11 pm</span><span class="stat-label">closing time on weeknights</span></div>
    <div class="stat"><span class="stat-num" data-count="3">3</span><span class="stat-label">languages: English, Arabic &amp; Mandarin</span></div>
    <div class="stat"><span class="stat-num" data-count="{sum(len(x[2]) for x in TEAM)}">{sum(len(x[2]) for x in TEAM)}</span><span class="stat-label">GPs, specialists &amp; allied health</span></div>
  </div>
</section>

<section class="section">
  <div class="container split">
    <div>
      <h2>Care that fits around your life</h2>
      <p class="lead">Pop in while you shop. We&rsquo;re open every day, we bulk bill, and our team speaks your language.</p>
      <ul class="feature-list">
        <li>{icon("check")}<div><strong>Bulk billed GP visits</strong> &mdash; nothing to pay with a valid Medicare card.</div></li>
        <li>{icon("check")}<div><strong>Open 7 days</strong>, open until 11 pm on weeknights and 9 pm on weekends.</div></li>
        <li>{icon("check")}<div><strong>Female doctors</strong> available, plus an on-site obstetrician &amp; gynaecologist.</div></li>
        <li>{icon("check")}<div><strong>Everything nearby</strong> &mdash; pathology on site, pharmacy at the door, radiology close by.</div></li>
        <li>{icon("check")}<div><strong>AGPAL accredited</strong> for quality and safety.</div></li>
      </ul>
      <div class="row-actions">
        <a class="btn btn-primary" href="our-team.html">Your Bankstown Doctors</a>
      </div>
    </div>
    <div class="grid grid-2">
      <div class="card"><div class="ico green">{icon("card")}</div><h3>Bulk billing</h3><p>GP consults are free for Medicare card holders.</p></div>
      <div class="card"><div class="ico">{icon("globe")}</div><h3>3 languages</h3><p>English, Arabic &amp; Mandarin spoken.</p></div>
      <div class="card"><div class="ico">{icon("flask")}</div><h3>Pathology on site</h3><p>Have blood tests done in the same visit.</p></div>
      <div class="card"><div class="ico green">{icon("access")}</div><h3>Easy access</h3><p>Free parking and wheelchair access.</p></div>
    </div>
  </div>
</section>

<section class="section section-alt">
  <div class="container">
    <div class="section-head center">
      <h2>Services for every stage of life</h2>
      <p class="lead">From everyday GP care to specialist and allied health appointments &mdash; without leaving the shopping centre.</p>
    </div>
    <div class="grid grid-3">
{svc_cards}
    </div>
    <p class="center mt-4"><a class="btn btn-outline" href="services.html">See all services {icon("arrow")}</a></p>
  </div>
</section>

<section class="section family">
  <div class="container split">
    <div class="family-media" data-reveal="left">
      <video class="family-video" muted loop playsinline preload="none" poster="assets/img/family-visit-poster.jpg" aria-label="A doctor talking with a mother and her daughter" data-autoplay-video data-lazy-video>
        <source data-src="assets/video/family-visit.mp4" type="video/mp4">
      </video>
      <button class="video-toggle" type="button" data-video-toggle aria-label="Pause video" aria-pressed="false">{icon("pause", "i i-pause")}{icon("play", "i i-play")}</button>
      <div class="family-badge"><span class="glass-ico">{icon("smile")}</span><div><strong>Bulk billed</strong><span>for kids &amp; families</span></div></div>
    </div>
    <div data-reveal>
      <h2>Gentle care from <em>babies to grandparents</em></h2>
      <p class="lead">One practice for everyone at home. Our GPs take time to listen, explain things clearly and look after your family as it grows.</p>
      <ul class="family-list">
        <li><span class="family-ico">{icon("baby")}</span><div><strong>Babies &amp; children</strong><span>Check-ups, immunisations and sick visits.</span></div></li>
        <li><span class="family-ico">{icon("users")}</span><div><strong>Parents &amp; adults</strong><span>Women&rsquo;s and men&rsquo;s health, mental health and health checks.</span></div></li>
        <li><span class="family-ico">{icon("heart")}</span><div><strong>Older adults</strong><span>Chronic disease care plans and 75+ health checks.</span></div></li>
      </ul>
      <div class="row-actions">
        <a class="btn btn-primary" href="{BOOK}" {EXT} data-book>{icon("calendar")} Make an appointment</a>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container split">
    <div>
      <h2>Open 7 days a week</h2>
      <p class="mb-0">{STATUS_PILL} <span class="muted" data-status-detail></span></p>
      <div class="mt-3">{HOURS_TABLE}</div>
    </div>
    <div>
      {MAP}
      <div class="callout mt-3">{icon("pin")}<div><p><strong>{ADDR1}, {ADDR2}</strong><br>{ADDR_HINT}. <a href="{MAPS_DIR}" {EXT}>Get directions</a></p></div></div>
    </div>
  </div>
</section>

<section class="section section-alt">
  <div class="container">
    <div class="grid grid-3">
      <div class="card"><div class="ico green">{icon("card")}</div><h3>Fees &amp; billing</h3><p>GP visits are bulk billed with a valid Medicare card. Specialist appointments and some services (e.g. iron infusions, circumcision, medical forms) attract a fee &mdash; we&rsquo;ll always tell you first.</p></div>
      <div class="card"><div class="ico">{icon("file")}</div><h3>New patients</h3><p>Welcome! Bring your Medicare card, any concession card and a list of your medicines. Please arrive 10 minutes early to fill in a short registration form.</p></div>
      <div class="card"><div class="ico">{icon("flask")}</div><h3>Getting your results</h3><p>Your doctor will let you know when to expect results and will book a follow-up if anything needs discussing. Results aren&rsquo;t given out over email.</p></div>
    </div>
    <div class="trust mt-4">
      <img src="assets/img/agpal.png" alt="Proudly AGPAL Accredited" width="170" height="64" loading="lazy">
      <img src="assets/img/medicare-bulk-billing.png" alt="Medicare Bulk Billing Practice" width="96" height="64" loading="lazy">
      <span class="trust-item">{icon("access")} Wheelchair accessible</span>
    </div>
  </div>
</section>

<section class="section section-alt payments">
  <div class="container center">
    <h2 class="payments-title">Payment methods accepted</h2>
    <div class="badge-row">
      <span class="pay-badge"><span class="pb-eftpos">eftpos</span></span>
      <span class="pay-badge"><span class="pb-hicaps"><i aria-hidden="true">+</i>HICAPS<i aria-hidden="true">+</i></span></span>
      <span class="pay-badge"><span class="pb-visa">VISA</span></span>
      <span class="pay-badge"><span class="pb-mc"><i aria-hidden="true"></i><i aria-hidden="true"></i><span class="sr-only">Mastercard</span></span></span>
      <span class="pay-badge"><span class="pb-cash">Cash</span></span>
    </div>

    <h2 class="payments-title payments-title-2">Bulk billed with a valid Medicare card</h2>
    <p class="muted">Private health fund claims can be processed on the spot via HICAPS for eligible services.</p>
    <div class="badge-row">
      <span class="pay-badge sm"><span class="fb fb-medicare">medicare</span></span>
      <span class="pay-badge sm"><span class="fb fb-bupa">bupa</span></span>
      <span class="pay-badge sm"><span class="fb fb-medibank">Medibank</span></span>
      <span class="pay-badge sm"><span class="fb fb-hcf">HCF</span></span>
      <span class="pay-badge sm"><span class="fb fb-nib">nib</span></span>
      <span class="pay-badge sm"><span class="fb fb-ahm">ahm</span></span>
      <span class="pay-badge sm"><span class="fb fb-cbhs">CBHS</span></span>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head center">
      <h2>Frequently asked questions</h2>
    </div>
    {faq_html(FAQ)}
  </div>
</section>
{BOOK_BAND}""" + footer()


def services():
    p = "services.html"
    groups = []
    for cat in (GP, SP, AH):
        title, note, color = CAT_META[cat]
        cards = "\n".join(
            f'<div class="card svc-card" data-cat="{c}"><div class="ico{" green" if c == GP else ""}">{icon(ic)}</div><h3>{t}</h3><p>{d}</p><span class="tag {color if c != GP and True else "green"}">{note if c != GP else ("Available" if t in AVAILABLE_TAG else "Bulk billed")}</span></div>'
            for c, ic, t, d in SERVICES if c == cat
        )
        groups.append(f"""<div data-group="{cat}">
      <div class="svc-group-title"><h2>{title}</h2><span class="tag {color}">{note}</span></div>
      <div class="grid grid-3">
{cards}
      </div>
    </div>""")
    return head("Services", "GP, women's health, immunisations, mental health, iron infusions, on-site specialists (O&G, endocrinology), plus bulk billed psychology, dietitian and physiotherapy in Bankstown Central.", p) + header(p) + page_hero(
        "Our services", "Everyday GP care, specialist clinics and allied health &mdash; all under one roof in Bankstown Central.", "Services") + f"""
<section class="section">
  <div class="container">
    <div class="svc-tools">
      <div class="chips" role="group" aria-label="Filter services">
        <button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>
        <button class="chip" type="button" data-filter="gp" aria-pressed="false">General practice</button>
        <button class="chip" type="button" data-filter="specialist" aria-pressed="false">Specialists</button>
        <button class="chip" type="button" data-filter="allied" aria-pressed="false">Allied health</button>
      </div>
      <label class="search"><span class="sr-only">Search services</span>{icon("search")}<input type="search" placeholder="Search e.g. pregnancy, flu shot" data-svc-search></label>
    </div>
    <div data-svc-list>
    {"".join(groups)}
      <p class="svc-empty" data-svc-empty hidden>No services match that search. Not sure? Call us on <a href="{PHONE_HREF}">{PHONE}</a> and we&rsquo;ll help.</p>
    </div>

    <div class="grid grid-2 mt-4">
      <div class="callout">{icon("info")}<div><p><strong>Need a specialist referral?</strong> See one of our GPs first. Specialist appointments require a valid referral letter and attract a private fee &mdash; Medicare rebates apply.</p></div></div>
      <div class="callout">{icon("flask")}<div><p><strong>On-site pathology &amp; pharmacy.</strong> Get blood tests done during your visit and fill your script on the way out. Radiology is close by.</p></div></div>
    </div>
  </div>
</section>
{BOOK_BAND}""" + footer()


def team():
    p = "our-team.html"
    sections = []
    for title, key, people in TEAM:
        cards = []
        # listed alphabetically by first name (ignoring Dr/Mr/Ms)
        for name, role, tags, init, color in sorted(people, key=lambda x: re.sub(r"^(Dr|Mr|Ms|Mrs|Miss)\s+", "", x[0]).lower()):
            tag_html = "".join(f'<li{" class=" + chr(34) + "is-bb" + chr(34) if t == "Bulk billed" else ""}>{t}</li>' for t in tags)
            link = DOCTOR_LINKS.get(name, BOOK)
            label = f"{name} on HotDoc (opens in a new tab)"
            cta = f'<a class="btn btn-primary btn-sm" href="{link}" {EXT} aria-label="Book with {label}">Book with {name.split(" ")[1]}</a>' if key == "gp" else f'<a class="btn btn-outline btn-sm" href="{PHONE_HREF}">{icon("phone")} Call to book</a>'
            if name in DOCTOR_PHOTOS:
                pic = f'<img class="avatar avatar-photo" src="{DOCTOR_PHOTOS[name]}" alt="Photo of {name}" width="135" height="137" loading="lazy">'
            else:
                pic = f'<div class="avatar" aria-hidden="true">{init}</div>'
            cards.append(f"""<article class="profile">{pic}<div class="profile-main"><h3>{name}</h3><p class="role">{role}</p></div><div class="profile-side"><ul class="facts">{tag_html}</ul>{cta}</div></article>""")
        sections.append(f"""<div class="mag"><div class="mag-head"><h2>{title}</h2></div>
    <div class="mag-list">
      {"".join(cards)}
    </div></div>""")
    return head("Your Bankstown Doctors", "Meet our female and male GPs, specialists (O&G, endocrinology) and psychologist at Bankstown Centro Medical Practice.", p) + header(p) + page_hero(
        "Your Bankstown Doctors", "Caring GPs, visiting specialists and allied health professionals who speak English, Arabic and Mandarin.", "Your Team") + f"""
<section class="section">
  <div class="container">
    {"".join(sections)}
    <div class="callout mt-4">{icon("info")}<div><p>Doctor availability changes from week to week. For the latest sessions, check <a href="{BOOK}" {EXT}>HotDoc</a> or <a href="{HEALTHENGINE}" {EXT}>HealthEngine</a>, or call reception on <a href="{PHONE_HREF}">{PHONE}</a>.</p></div></div>
  </div>
</section>

<section class="section section-alt">
  <div class="container">
    <div class="grid grid-3">
      <div class="card"><div class="ico">{icon("globe")}</div><h3>We speak your language</h3><p>Our team speaks English, Arabic and Mandarin. Need another language? We can arrange a free interpreter through TIS National (131&nbsp;450).</p></div>
      <div class="card"><div class="ico green">{icon("female")}</div><h3>Female &amp; male doctors</h3><p>Choose from three female GPs and one male GP, plus an on-site female obstetrician &amp; gynaecologist.</p></div>
      <div class="card"><div class="ico">{icon("shield")}</div><h3>Accredited care</h3><p>We&rsquo;re accredited by AGPAL against the RACGP Standards for General Practices.</p></div>
    </div>
  </div>
</section>
{BOOK_BAND}""" + footer()


def after_hours():
    p = "after-hours.html"
    return head("After Hours Doctor", "After-hours GP in Bankstown: weeknights 6pm to 11pm, Saturday 12pm to 9pm, Sunday 9am to 9pm. Call (02) 8103 1088.", p) + ah_header() + f"""
<section class="page-hero">
  <div class="container">
    <h1>After-hours doctor</h1>
    <p>Feeling unwell in the evening? See a doctor without going to the emergency department.</p>
  </div>
</section>
<section class="section">
  <div class="container split" style="align-items:start">
    <div>
      <p class="mb-0">{AH_STATUS_PILL}</p>
      <p class="status-detail" data-status-detail data-scope="ah" aria-live="polite"></p>
      <h2>When you can see us</h2>
      <div class="card mt-3">
      <table class="hours-table">
        <caption class="sr-only">After-hours times</caption>
        <tbody>
          <tr data-days="1,2,3,4,5"><th scope="row">Monday &ndash; Friday</th><td>6:00 pm &ndash; 11:00 pm</td></tr>
          <tr data-days="6"><th scope="row">Saturday</th><td>12:00 pm &ndash; 9:00 pm</td></tr>
          <tr data-days="0"><th scope="row">Sunday</th><td>9:00 am &ndash; 9:00 pm</td></tr>
        </tbody>
      </table>
      <p class="mb-0 mt-3 muted">Walk-ins welcome, or call ahead.</p>
      </div>
      <h2 class="mt-4">How to be seen</h2>
      <ol class="steps">
        <li><div><strong>Call the after-hours line</strong> on <a href="{AH_PHONE_HREF}">{AH_PHONE}</a> to check wait times, or just walk in.</div></li>
        <li><div><strong>Come to {ADDR1}</strong> &mdash; inside Pharmacy 4 Less, next to Woolworths.</div></li>
        <li><div><strong>Bring your Medicare card</strong> and a list of any medicines you take.</div></li>
      </ol>
      <div class="row-actions mt-3">
        <a class="btn btn-primary" href="{AH_PHONE_HREF}">{icon("phone")} Call {AH_PHONE}</a>
        <a class="btn btn-outline" href="{MAPS_DIR}" {EXT}>{icon("pin")} Directions</a>
      </div>
      
    </div>

    <div>
      <div class="callout warn">{icon("alert")}<div>
        <p><strong>Is it an emergency? Call 000.</strong></p>
        <p>Call 000 straight away for chest pain, trouble breathing, stroke signs (face drooping, arm weakness, slurred speech), severe bleeding, a seizure, or if someone is unconscious.</p>
      </div></div>
      <div class="card mt-3">
        <h3>Other help, any time</h3>
        <ul class="feature-list mb-0">
          <li>{icon("phone")}<div><strong>healthdirect &mdash; <a href="tel:1800022222">1800 022 222</a></strong><br><span class="muted">24/7 advice from a registered nurse.</span></div></li>
          <li>{icon("alert")}<div><strong>Poisons Information &mdash; <a href="tel:131126">13 11 26</a></strong><br><span class="muted">24/7, for poisoning, bites and stings.</span></div></li>
          <li>{icon("heart")}<div><strong>Lifeline &mdash; <a href="tel:131114">13 11 14</a></strong><br><span class="muted">24/7 crisis support. Or text 0477&nbsp;13&nbsp;11&nbsp;14.</span></div></li>
          <li>{icon("pin")}<div><strong>Bankstown-Lidcombe Hospital</strong><br><span class="muted">Emergency department, Eldridge Road, Bankstown.</span></div></li>
        </ul>
      </div>
    </div>
  </div>
</section>
""" + ah_footer()


def visit():
    p = "visit-us.html"
    return head("Visit & Contact", "Find Bankstown Centro Medical Practice at Shop 247A Bankstown Central, inside Pharmacy 4 Less next to Woolworths. Phone (02) 8103 1111.", p) + header(p) + f"""
<section class="v-hero">
  <div class="container">
    <div>
      <p class="crumbs"><a href="index.html">Home</a> &rsaquo; Visit &amp; Contact</p>
      <h1>Come and <em>see us</em></h1>
      <p class="lead">We&rsquo;re inside Bankstown Central, right next to Woolworths &mdash; easy to find, with free parking and wheelchair access.</p>
      <div class="hero-ctas">
        <a class="btn btn-primary" href="{PHONE_HREF}">{icon("phone")} Call {PHONE}</a>
        <a class="btn btn-ghost-light" href="{MAPS_DIR}" {EXT}>{icon("pin")} Get directions</a>
      </div>
    </div>
    <aside class="glass-card v-now" aria-label="Opening status">
      <span class="glass-ico">{icon("clock")}</span>
      <div>
        <span class="glass-label">Right now</span>
        <div class="glass-status mt-0">{STATUS_PILL}</div>
        <div class="glass-value v-now-detail" data-status-detail aria-live="polite">Mon&ndash;Fri 9 am&ndash;6 pm<br>After hours 6 pm&ndash;11 pm<br>Sat&ndash;Sun 9 am&ndash;9 pm</div>
        <div class="glass-sub">{ADDR1} &middot; {ADDR_HINT}</div>
      </div>
    </aside>
  </div>
</section>

<section class="v-contact" aria-label="Contact details">
  <div class="container">
    <div class="v-contact-grid">
      <div class="v-card is-featured">
        <span class="v-ico">{icon("phone")}</span>
        <h2 class="v-card-title">Call reception</h2>
        <a class="v-big" href="{PHONE_HREF}">{PHONE}</a>
        <p>Bookings, questions and general enquiries.</p>
        <a class="btn btn-primary btn-sm" href="{PHONE_HREF}">Call now</a>
      </div>
      <div class="v-card">
        <span class="v-ico green">{icon("mail")}</span>
        <h2 class="v-card-title">Email &amp; fax</h2>
        <a class="v-email" href="mailto:{EMAIL}">{EMAIL}</a>
        <p>Fax: {FAX}<br><span class="muted">Non-urgent enquiries only &mdash; please don&rsquo;t email medical questions.</span></p>
        <a class="btn btn-outline btn-sm" href="mailto:{EMAIL}">Send an email</a>
      </div>
    </div>
  </div>
</section>

<section class="section v-find">
  <div class="container">
    <div class="section-head center">
      <h2>Three steps to <em>our door</em></h2>
    </div>
    <div class="v-map">
      <iframe title="Map showing {NAME} in Bankstown Central" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
      <div class="v-map-card">
        <span class="glass-label v-dark-label">Our address</span>
        <h3>{ADDR1}</h3>
        <p class="muted">{ADDR2}</p>
        <ol class="steps">
          <li><div>Head into <strong>Bankstown Central</strong> (North Terrace).</div></li>
          <li><div>Make your way to <strong>Woolworths</strong>.</div></li>
          <li><div>We&rsquo;re <strong>inside Pharmacy 4 Less</strong>, right next door.</div></li>
        </ol>
        <a class="btn btn-primary btn-block mt-3" href="{MAPS_DIR}" {EXT}>{icon("pin")} Open in Google Maps</a>
      </div>
    </div>

    <div class="v-getting grid grid-3">
      <div class="v-tile"><span class="v-ico">{icon("car")}</span><div><h3>Free parking</h3><p>Park at Bankstown Central, with accessible bays. Check car park signs for time limits.</p></div></div>
      <div class="v-tile"><span class="v-ico">{icon("bus")}</span><div><h3>Public transport</h3><p>Bankstown station and buses are a short walk away. Plan at <a href="https://transportnsw.info" {EXT}>transportnsw.info</a>.</p></div></div>
      <div class="v-tile"><span class="v-ico green">{icon("access")}</span><div><h3>Wheelchair access</h3><p>Step-free access and an accessible toilet in the centre.</p></div></div>
    </div>
  </div>
</section>

<section class="section section-alt">
  <div class="container v-hours">
    <div class="v-hours-card">
      <div class="v-hours-head">
        <h2>Opening hours</h2>
        <p class="mb-0">{STATUS_PILL} <span class="muted" data-status-detail></span></p>
      </div>
      {HOURS_TABLE}
    </div>
    <div class="v-bring">
      <h2>What to <em>bring</em></h2>
      <ul class="feature-list">
        <li>{icon("check")}<div><strong>Medicare card</strong> &mdash; for bulk billing.</div></li>
        <li>{icon("check")}<div><strong>Concession or DVA card</strong>, if you have one.</div></li>
        <li>{icon("check")}<div><strong>List of your medicines</strong>, including vitamins.</div></li>
        <li>{icon("check")}<div><strong>Referral letters or test results</strong> from other doctors.</div></li>
      </ul>
      <div class="callout">{icon("info")}<div><p><strong>New patient?</strong> Please arrive 10 minutes early to fill in a short registration form.</p></div></div>
    </div>
  </div>
</section>

<section class="section v-privacy-wrap">
  <div class="container">
    <div class="v-privacy">
      <div class="v-privacy-intro">
        <span class="v-ico">{icon("shield")}</span>
        <h2>Your health information <em>stays private</em></h2>
        <p>We follow the Australian Privacy Principles and the RACGP&rsquo;s guidelines for managing health information. Here&rsquo;s the short version.</p>
        <a class="btn btn-primary" href="privacy-policy.html">{icon("file")} Read our privacy policy</a>
      </div>
      <ul class="v-privacy-list">
        <li>{icon("check")}<div><strong>Kept secure</strong><span>Your records are protected against unauthorised access, and all staff are bound by confidentiality.</span></div></li>
        <li>{icon("check")}<div><strong>Shared only when needed</strong><span>We share information with other health providers (such as specialists or pathology) only for your care, or when the law requires it.</span></div></li>
        <li>{icon("check")}<div><strong>Your right to access</strong><span>You can ask for a copy of your medical record by writing to reception.</span></div></li>
        <li>{icon("check")}<div><strong>Questions or concerns?</strong><span>Talk to reception on <a href="{PHONE_HREF}">{PHONE}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</span></div></li>
      </ul>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head center">
      <h2>Questions before you visit?</h2>
    </div>
    {faq_html([FAQ[1], FAQ[5], FAQ[4]])}
  </div>
</section>
{BOOK_BAND}""" + footer()


def privacy():
    p = "privacy-policy.html"
    return head("Privacy Policy", "How Bankstown Centro Medical Practice collects, uses and protects your personal and health information.", p) + header(p) + page_hero(
        "Privacy policy", "How we collect, use and protect your personal and health information.", "Privacy Policy") + f"""
<section class="section">
  <div class="container prose">
    <h2>Purpose</h2>
    <p>This policy explains how personal information about you and your health is collected, recorded and managed at {NAME}. Our practice follows the RACGP&rsquo;s <em>Privacy and managing health information in general practice</em> guidance, which incorporates federal and state privacy legislation and the Australian Privacy Principles. You can ask reception for a printed copy of this policy at any time, free of charge.</p>

    <h2>What information we collect</h2>
    <p>The personal information we collect includes your name, date of birth, address, contact details, Medicare number, healthcare identifiers and health fund details. Medical information may include your medical history, family history, medicines, allergies and test results. Our doctors need this information to provide you with safe, high-quality care.</p>
    <p>If you are unsure why information is being requested, please ask your doctor or our staff. If you wish to remain anonymous or use a pseudonym, please talk to our staff &mdash; this may not always be practical.</p>

    <h2>Your medical records</h2>
    <p>We take steps to make sure your medical records:</p>
    <ul>
      <li>are accurate, complete, well organised and legible</li>
      <li>are kept up to date</li>
      <li>contain enough information for another doctor to care for you</li>
      <li>contain a summary of your care</li>
      <li>can be used, with your permission, to remind you about follow-ups, check-ups and reviews.</li>
    </ul>

    <h2>Sharing your information</h2>
    <p>It is normal for the doctors in this practice to have access to your records. It&rsquo;s also important that other people involved in your care &mdash; such as specialists, allied health professionals, pathology and imaging providers &mdash; receive the relevant parts of your history. Your doctor will let you know when this is needed.</p>
    <p>We will not share information that identifies you with anyone else unless:</p>
    <ul>
      <li>you have consented to it, or</li>
      <li>we are legally required to (your doctor will first discuss this with you where possible), or</li>
      <li>it is necessary for you to obtain Medicare payments or other health insurance rebates, or</li>
      <li>there is an overriding public health or safety interest.</li>
    </ul>
    <p>Only the information needed will be provided. Your information will not be sent overseas unless you are informed and consent, and the receiving country has privacy protections substantially similar to the Australian Privacy Principles.</p>

    <h2>Quality improvement and research</h2>
    <p>We may use de-identified patient information to review and improve the quality of care at our practice. Information that identifies you will only be used for research with your consent, or where permitted by law and approved under guidelines issued by the Australian Government.</p>

    <h2>Keeping your information secure</h2>
    <p>Your information is stored securely in electronic and paper records, protected against unauthorised access, loss and misuse. Staff are bound by confidentiality agreements.</p>

    <h2>Accessing your health information</h2>
    <p>You can ask to access or obtain a copy of your medical record. Please make your request in writing to reception. We will respond within a reasonable time (usually 30 days). Your doctor may need to consider whether access could cause harm to you or anyone else, and may remove information that affects the privacy of others. A fee may apply to cover the cost of providing copies.</p>

    <h2>Our website</h2>
    <p>This website does not collect personal information through forms or tracking cookies. Online bookings are handled by HotDoc and HealthEngine under their own privacy policies. Your theme and text-size preferences are stored only in your own browser.</p>

    <h2>Direct marketing</h2>
    <p>We do not use your information for direct marketing.</p>

    <h2>Concerns and complaints</h2>
    <p>If you have a concern about the privacy of your information, or its accuracy, please speak with our staff or ask for the Practice Manager. Inaccurate information can be corrected, and your concerns noted in your record (the original notes will be kept for legal reasons). You can also contact us in writing at {ADDR1}, {ADDR2}, or by email at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    <p>If you are not satisfied with our response, you can contact:</p>
    <ul>
      <li><strong>Office of the Australian Information Commissioner</strong> &mdash; 1300 363 992 &middot; <a href="https://www.oaic.gov.au" {EXT}>oaic.gov.au</a></li>
      <li><strong>Information and Privacy Commission NSW</strong> &mdash; 1800 472 679 &middot; <a href="https://www.ipc.nsw.gov.au" {EXT}>ipc.nsw.gov.au</a></li>
      <li><strong>Health Care Complaints Commission NSW</strong> &mdash; 1800 043 159 &middot; <a href="https://www.hccc.nsw.gov.au" {EXT}>hccc.nsw.gov.au</a></li>
    </ul>
  </div>
</section>
""" + footer()


def not_found():
    p = "404.html"
    return head("Page not found", "The page you were looking for could not be found.", p).replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/') + header(p) + f"""
<section class="section">
  <div class="container center">
    <h1>Sorry, we can&rsquo;t find that page</h1>
    <p class="lead">It may have moved. Try one of these instead:</p>
    <div class="row-actions" style="justify-content:center">
      <a class="btn btn-primary" href="/index.html">Home</a>
      <a class="btn btn-outline" href="{BOOK}" {EXT} data-book>Book online</a>
      <a class="btn btn-outline" href="{PHONE_HREF}">Call {PHONE}</a>
    </div>
  </div>
</section>
""" + footer().replace('src="assets/', 'src="/assets/')


PAGES = {
    "index.html": index,
    "services.html": services,
    "our-team.html": team,
    "after-hours.html": after_hours,
    "visit-us.html": visit,
    "privacy-policy.html": privacy,
    "404.html": not_found,
}

# ------------------------------------------------------------------ languages
# code, folder, name shown in the switcher, label for screen readers
LANGS = [
    ("en", "", "English", "Language"),
    ("ar", "ar/", "العربية", "اللغة"),
    ("zh-Hans", "zh/", "中文", "语言"),
]
ARABIC_FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap">\n'
CONSTANTS = {"PHONE": PHONE, "AH_PHONE": AH_PHONE, "FAX": FAX, "EMAIL": EMAIL, "ADDR1": ADDR1, "ADDR2": ADDR2, "NAME": NAME}


def lang_switch(page, current):
    """Links to the same page in each language."""
    up = "" if current == "en" else "../"
    label = next(l[3] for l in LANGS if l[0] == current)
    if page == "404.html":  # only exists in English and can appear at any address
        up, page = "/", "index.html"
    links = "".join(
        f'<a href="{up}{folder}{page}" lang="{code}" hreflang="{code}"{" aria-current=" + chr(34) + "true" + chr(34) if code == current else ""}>{name}</a>'
        for code, folder, name, _ in LANGS
    )
    return f'<nav class="lang-switch" aria-label="{label}">{links}</nav>'


def alternates(page):
    if page == "404.html":
        return ""
    path = "" if page == "index.html" else page
    links = [f'<link rel="alternate" hreflang="{code}" href="{DOMAIN}/{folder}{path}">' for code, folder, _, _ in LANGS]
    return "\n".join(links + [f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}/{path}">'])


def finish(html, page, code):
    # The FAQ data is in English, so only the English page carries it
    html = html.replace("<!--FAQ-SCHEMA-->", ld_json(faq_schema()) if code == "en" else "")
    html = html.replace("<!--ALTERNATES-->\n", alternates(page) + "\n" if alternates(page) else "")
    return html.replace("<!--LANG-->", lang_switch(page, code))


def localise(html, page, code, folder, tr):
    html = tr.page(html)
    path = "" if page == "index.html" else page
    html = html.replace('<html lang="en">', f'<html lang="{code}"' + (' dir="rtl">' if tr.rtl else ">"))
    for attr in ('rel="canonical" href', 'property="og:url" content'):
        html = html.replace(f'{attr}="{DOMAIN}/{path}"', f'{attr}="{DOMAIN}/{folder}{path}"')
    for url in (ABOUT_URL, CONTACT_URL):
        html = html.replace(f'href="{url}"', f'href="{url.replace(DOMAIN + "/", DOMAIN + "/" + folder)}"')
    html = re.sub(r'\b(src|href|poster)="assets/', r'\1="../assets/', html)
    if code == "ar":
        html = html.replace('<link rel="stylesheet" href="../assets/css', ARABIC_FONT + '<link rel="stylesheet" href="../assets/css')
    return html


def write(name, html):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", name, len(html))


translators = {}
for col, code in ((1, "ar"), (2, "zh-Hans")):
    table = {norm(row[0]): row[col] for row in T}
    table.update({s: s for s in SAME})
    translators[code] = Translator(code, table, [(p[0], p[col]) for p in PATTERNS], CONSTANTS, rtl=code == "ar")

for name, fn in PAGES.items():
    html = fn()
    if name == "404.html":
        # absolute links so the 404 works at any depth
        for href, _ in NAV:
            html = html.replace(f'href="{href}"', f'href="/{href}"')
        html = html.replace('href="privacy-policy.html"', 'href="/privacy-policy.html"').replace('href="services.html"', 'href="/services.html"')
        html = html.replace('src="assets/img/logo-mark-240.png"', 'src="/assets/img/logo-mark-240.png"')
    write(name, finish(html, name, "en"))
    if name == "404.html":
        continue
    for code, folder, _, _ in LANGS[1:]:
        write(folder + name, finish(localise(html, name, code, folder, translators[code]), name, code))

write("llms.txt", llms_txt())
write("index.md", index_md())

for code, tr in translators.items():
    for text in tr.missing:
        print(f"NO TRANSLATION ({code}), shown in English: {text}")
