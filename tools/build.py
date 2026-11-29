"""Builds the static e-portfolio pages.

Run from the project root:  python tools/build.py
Output: plain HTML (index.html, projects.html, projects/*.html, ...) ready for GitHub Pages, plus sitemap.xml.

Where things live
  - Content: the data blocks below (PROJECTS, CASES, OTHER_WORK, INTERNSHIPS, REFLECT, SKILLS).
  - Design system: assets/css/site.css (tokens -> primitives -> sections). Black and white; light is the default theme.
  - Behaviour: assets/js/site.js (nav, theme), assets/js/mv/model-viewer.js (3D viewer, built from tools/js with `npm run build`).
  - 3D models: assets/models/*.glb. How to add one: docs/adding-3d-models.md.

Primitives are the small functions under "primitives" (button, tag, card, spec_table, chapter, model_viewer, ...).
Pages are composed from them in the "pages" part.
"""
from pathlib import Path
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parent.parent
NAME = "Yassine El Gares"
EMAIL = "yassine.elgares@medtech.tn"
LINKEDIN = "https://www.linkedin.com/in/yassine-el-gares-a9b354291/"
GITHUB = "https://github.com/Yassine511"
CV = "assets/docs/Yassine_El_Gares_CV.pdf"
UPDATED = "November 2026"
YEAR = "2026"
# Full address of the published site (share image, canonical links, sitemap).
# Change it if you publish from a project repository, e.g. "https://yassine511.github.io/portfolio/".
SITE_URL = "https://yassine511.github.io/"

# ================================================================ icons
# Real logos in assets/icons. id: (label, ink) -- ink marks are black and get inverted on the dark theme.
LOGOS = {
    "python": ("Python", False), "fastapi": ("FastAPI", False), "react": ("React", False), "spring": ("Spring Boot", False),
    "postgres": ("PostgreSQL", False), "angular": ("Angular", False), "docker": ("Docker", False),
    "raspberry-pi": ("Raspberry Pi", False), "figma": ("Figma", False), "langchain": ("LangGraph", True),
    "github": ("GitHub", True), "linkedin": ("LinkedIn", False), "ollama": ("Ollama", True), "tailscale": ("Tailscale", True),
    "nextjs": ("Next.js", True), "supabase": ("Supabase", False), "espressif": ("Espressif", False), "kicad": ("KiCad", False),
    "pdf2": ("PDF", False),
}


def logo(key, cls=""):
    label, ink = LOGOS[key]
    c = f"{cls} {'ic-ink' if ink else ''}".strip()
    return f'<img class="{c}" src="{{P}}assets/icons/{key}.svg" alt="" width="16" height="16" loading="lazy" decoding="async">'


# Line icons (24px grid, stroke = currentColor)
SVG = {
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "out": '<path d="M7 17 17 7M8 7h9v9"/>',
    "down": '<path d="M12 4v12M6 11l6 6 6-6M5 20h14"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>',
    "menu": '<path d="M4 8h16M4 16h16"/>',
    "reset": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
    "top": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 9h6v6H9z"/>',
    "bottom": '<rect x="4" y="4" width="16" height="16" rx="2" stroke-dasharray="3 3"/><path d="M9 9h6v6H9z"/>',
    "wire": '<path d="M12 3 3 8v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "pin": '<circle cx="12" cy="11" r="3"/><path d="M12 21s-7-5.5-7-11a7 7 0 0 1 14 0c0 5.5-7 11-7 11Z"/>',
    "pause": '<path d="M9 5v14M15 5v14"/>',
    "cube": '<path d="M12 3 3 8v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "trophy": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M17 5h3a3 3 0 0 1-3 4M7 5H4a3 3 0 0 0 3 4"/>',
    "check": '<path d="m5 12 5 5L20 7"/>',
    "doc": '<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
}


def icon(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{SVG[name]}</svg>'


ARROW = icon("arrow", "i i-arrow")

# ================================================================ content
DOMAINS = [
    ("embedded", "Embedded and firmware"),
    ("hardware", "PCB and power"),
    ("signal", "Signal processing"),
    ("software", "Software and AI"),
    ("networks", "Networks"),
]

# The five case studies. Order = order on the home page and the projects page.
PROJECTS = [
    {
        "slug": "hydroponics", "name": "Hydroponics Monitoring System", "short": "Hydroponics",
        "when": "Fall 2026", "role": "Firmware lead, PCB and power contributor", "result": None,
        "domains": ["embedded", "hardware"],
        "line": "An ESP32-S3 controller on a custom 2-layer board: seven sensors on FreeRTOS, a safety task that owns the grow-lamp relay, 3S battery backup and a Bluetooth LE desktop app.",
        "card": "ESP32-S3 firmware on FreeRTOS, a safety core that owns the grow-lamp relay, and the 2-layer board it runs on.",
        "about": "A system that watches over a hydroponic garden on its own. Our team built the controller board, the firmware that reads the water and the air around the plants and keeps the grow lamp in a safe state, a battery backup for power cuts, and a desktop app that shows everything live. I led the firmware and worked on the board and its power design.",
        "img": "assets/img/hydro-board-iso.webp", "w": 1600, "h": 1000, "render": True,
        "alt": "3D render of the hydroponics controller board: an ESP32-S3 module, green screw terminals and two MOSFETs",
        "tools": [("espressif", "ESP32-S3"), (None, "FreeRTOS"), ("kicad", "KiCad"), (None, "C"), ("python", "Python")],
    },
    {
        "slug": "health-station", "name": "Health Station", "short": "Health Station",
        "when": "Spring 2026", "role": "Team leader", "result": "3rd, Project of the Year 2026",
        "domains": ["embedded", "signal", "hardware", "software"],
        "line": "A portable station for heart rate, ECG, SpO<sub>2</sub>, temperature and pill intake, split between an ESP32 and a Raspberry Pi.",
        "card": "ECG, heart rate, SpO₂, temperature and pills on one station. I led the team of six.",
        "about": "A portable station that checks heart rate, ECG, blood oxygen and body temperature, and reminds its user to take their pills, with a web dashboard for the user and a caregiver. I led the team of six, from the first sketch of the system to a working device on Project Day, where it placed third.",
        "img": "assets/img/health-team.webp", "w": 1800, "h": 1350, "pos": "50% 55%",
        "alt": "The Health Station team at its Project Day 2026 stand, behind the red device and a laptop",
        "tools": [("espressif", "ESP32"), ("raspberry-pi", "Raspberry Pi"), ("supabase", "Supabase"), ("nextjs", "Next.js")],
    },
    {
        "slug": "home-guard", "name": "Home Guard", "short": "Home Guard",
        "when": "Fall 2025", "role": "Team member", "result": "1st, Real-Time Embedded Systems 2025",
        "domains": ["embedded", "networks"],
        "line": "An STM32 robot in C that drives through a room, measures gas and air conditions, and reports over Tailscale.",
        "card": "An STM32 robot in C that scans a room, measures the air and reports over a private network.",
        "about": "A small robot that drives itself through a room, steers around obstacles and measures gas and air quality as it goes, then reports what it finds to a remote system over a private network. I wrote its firmware and the drivers for its sensors and motors. It took first place in the Real-Time Embedded Systems course.",
        "img": "assets/img/homeguard-robot.webp", "w": 1346, "h": 853, "pos": "50% 55%",
        "alt": "The Home Guard robot: a black enclosure on four wheels with ultrasonic sensors at the front",
        "tools": [(None, "STM32"), (None, "C"), ("tailscale", "Tailscale")],
    },
    {
        "slug": "secure-fit", "name": "Secure Fit", "short": "Secure Fit",
        "when": "Spring 2025", "role": "Team member, one of four", "result": "Winner, Project of the Year 2025",
        "domains": ["embedded", "software"],
        "line": "An app-controlled smart bicycle lock driven by a Raspberry Pi, with a web interface designed in Figma.",
        "card": "A bicycle lock you open from a web app, driven by a Raspberry Pi.",
        "about": "A smart bicycle lock that its owner opens from a web app. A Raspberry Pi drives the lock, and every screen of the app was designed in Figma before any code was written. Built in a team of four, it won MEDTECH Project of the Year 2025.",
        "img": "assets/img/securefit-lock.webp", "w": 1600, "h": 1200, "pos": "50% 62%",
        "alt": "The Secure Fit lock prototype, a white 3D-printed padlock with a blue bicycle logo",
        "tools": [("raspberry-pi", "Raspberry Pi"), ("python", "Python"), ("figma", "Figma")],
    },
]

# The Teamwill internship project. It has its own write-up page but lives under Experience, not Projects.
ISO = {
        "slug": "iso-42001", "name": "ISO 42001 Conformity Platform", "short": "ISO 42001",
        "when": "Summer 2026", "role": "AI Software Engineering Intern, Teamwill", "result": None,
        "domains": ["software"],
        "line": "A LangGraph pipeline that checks policy documents against 65 ISO/IEC 42001 requirements, where every LLM citation must be found word for word in the source.",
        "card": "An LLM pipeline that audits policies against ISO/IEC 42001, and abstains when it cannot prove a citation.",
        "about": "My internship project at Teamwill Consulting: a platform that reviews a company's AI policies against the ISO/IEC 42001 standard. A language model reads the documents and points to the evidence for each of the 65 requirements, and every quote is checked against the source before a reviewer sees it.",
        "tools": [("python", "Python"), ("langchain", "LangGraph"), ("fastapi", "FastAPI"), ("react", "React")],
}

# Open-source and course projects (no internship work: that lives on the Experience page).
# (name, when, context, description, tools, repository)
OTHER_WORK = [
    ("ESP Open Health Library", "2026", "Open source", "The four Health Station sensor drivers (MAX30102, AD8232, MLX90614, FC-51) released as reusable ESP-IDF components, each with an example and its own documentation, plus the IIR ECG filter pipeline.", [("espressif", "ESP-IDF"), (None, "C"), (None, "DSP")], f"{GITHUB}/ESP-Open-Health-Library"),
    ("Smart Learning System", "Fall 2026", "Computer Networks course", "Private AI learning platform for several students: local Ollama models, per-student PDF retrieval, reached only over Tailscale. Tested on three virtual machines, then deployed to a physical server.", [("python", "Python"), ("docker", "Docker"), ("ollama", "Ollama"), ("tailscale", "Tailscale")], f"{GITHUB}/smart-learning-system"),
    ("Multiplayer quiz arena", "Fall 2026", "CS411 course", "A 2D arena where 3 to 10 players race to answer networking questions, with one authoritative server over raw TCP and UDP and native pygame clients.", [("python", "Python"), (None, "pygame"), (None, "TCP/UDP")], f"{GITHUB}/multiplayer-game-arena"),
]

INTERNSHIPS = [
    {"id": "teamwill", "when": "Jun – Jul 2026", "title": "AI Software Engineering Intern", "org": "Teamwill Consulting, Tunis",
     "line": "Built an ISO/IEC 42001 conformity platform where every LLM citation must be found word for word in the source, or the finding abstains.",
     "points": [
         "Built an ISO/IEC 42001 (AI management system) conformity platform: a LangGraph pipeline with hybrid retrieval (BM25 and vector search) and an LLM judge that assesses policy documents against 65 requirements.",
         "Designed a deterministic checker that must find each LLM-quoted passage word for word in the source, or the finding abstains. On the held-out test set, no unlocatable citation was shown to users.",
         "Evaluated it on a held-out gold set with confidence intervals; scores use only human-confirmed findings.",
     ],
     "stack": [("python", "Python"), ("fastapi", "FastAPI"), ("langchain", "LangGraph"), ("react", "React"), ("postgres", "PostgreSQL")],
     "link": ("projects/iso-42001.html", "Read the project write-up")},
    {"id": "gti", "when": "Jun – Jul 2025", "title": "Software Engineering Intern", "org": "GTI Financial Software, Tunis",
     "line": "Built credit-request, review and status-tracking features for the E-Credit platform.",
     "points": [
         "Developed E-Credit platform features: credit requests, application review workflows and status tracking.",
         "Implemented Spring Boot REST APIs over PostgreSQL with JWT authentication, connected to Angular screens.",
     ],
     "stack": [("spring", "Spring Boot"), ("postgres", "PostgreSQL"), ("angular", "Angular"), (None, "JWT")],
     "link": (f"{GITHUB}/E-credit", "See the code on GitHub")},
    {"id": "3s-globalnet", "when": "Jul – Aug 2024", "title": "Network Infrastructure Intern", "org": "3S GlobalNet, Tunis",
     "line": "Shadowed day-to-day IT support and enterprise network operations.",
     "points": [
         "Introductory internship observing day-to-day IT support and enterprise network operations.",
         "Documented basic networking concepts, support ticket handling and workplace practices through guided shadowing.",
     ],
     "stack": [(None, "Networking"), (None, "IT support")],
     "link": None},
]

REFLECT = {
    "hydroponics": [
        ("Decide what happens on failure before writing the happy path.",
         "The relay starts switched off, and only one task on its own core may touch it. A sensor that stops answering switches the lamp off. Writing those rules first made the rest of the firmware simpler, because every other task could fail without endangering the plant or the hardware."),
        ("A missing value is not zero.",
         "Each reading carries a health state (warming up, timed out, unpowered, uncalibrated) so a missing value never looks like a real number. It took more code, but the app can now tell the user why a value is missing, and the safety logic never acts on a stale reading."),
        ("Keep “written” and “tested on hardware” apart.",
         "Calibration and low-power mode build and pass host tests, but have not been flashed yet. Writing that down in the README and the decision log keeps the team clear about what is proven, and tells the next person exactly what to test first."),
        ("Write the trade-offs down.",
         "We chose an open Bluetooth LE link with no pairing, so any computer can reconnect at once. The cost is that the link is not encrypted. That trade-off is stated in the documentation, so it can be revisited when the system leaves the lab."),
    ],
    "health-station": [
        ("Split a team along the hardware boundary.",
         "As team leader I split the system into ESP32 acquisition and Raspberry Pi processing, joined by JSON over UART. Once that contract was fixed, the firmware, the Pi service and the dashboard could be built in parallel and tested on their own."),
        ("Analog signals need real signal processing.",
         "The raw ECG was unusable until it went through a chain of IIR filters (high-pass, low-pass, a 50/60 Hz notch and a median filter). Applying filter theory from class to a live signal made the difference visible on screen, and made the theory stick."),
        ("Know what a prototype is not.",
         "The station is built for learning, not as a certified medical device, and we said so on the project. Being clear about limits mattered more on a health project than on any other."),
    ],
    "home-guard": [
        ("Drivers are the foundation everything else stands on.",
         "Writing STM32 drivers for the distance, gas, environment, Wi-Fi and motor modules in C taught me to read datasheets closely and to test each peripheral alone before combining them on the robot."),
        ("Reach a device without exposing it.",
         "Sending readings over Tailscale gave the robot a private network path to the analysis system with no public port to open. I reused the same approach later for the Smart Learning System."),
    ],
    "secure-fit": [
        ("Design the user's path before the code.",
         "We drew the app flows in Figma first, so every lock and unlock state was agreed before anyone wrote the Raspberry Pi code. Fewer surprises came up at integration."),
        ("A demo is a product test.",
         "Presenting at Project Day meant the lock had to work every time, for strangers, in a noisy tent. Preparing for that made reliability the priority over adding features."),
    ],
    "teamwill": [
        ("Never trust an LLM citation you cannot locate.",
         "LLMs are good at reading policies and equally good at inventing evidence. I built a deterministic checker that must find each quoted passage word for word in the source, or the finding abstains. On the held-out test set, no unlocatable citation reached a user."),
        ("Measure reliability instead of claiming it.",
         "I evaluated the platform on a held-out gold set with confidence intervals, and scores use only human-confirmed findings. Publishing the weak points alongside the strong ones made the results believable."),
    ],
    "gti": [
        ("Working inside an existing product.",
         "At GTI I added features to the E-Credit platform rather than starting from scratch: credit requests, review workflows and status tracking. I learned to read an unfamiliar codebase, follow its conventions, and secure REST APIs with JWT."),
    ],
    "3s": [
        ("How real networks are run.",
         "Shadowing IT support and enterprise network operations showed me the day-to-day side of infrastructure: tickets, documentation and the discipline needed to change a network without breaking it."),
    ],
}

# Toolkit, grouped by domain. Only tools named in the CV and the projects.
SKILLS = [
    ("Embedded firmware", "FW", "Real-time firmware with one owner per resource and fail-safe defaults.",
     [("espressif", "ESP32 / ESP-IDF"), (None, "STM32"), (None, "FreeRTOS"), (None, "C"), (None, "PlatformIO")]),
    ("Hardware and PCB", "HW", "Two-layer boards, sensor front ends, power paths and battery backup.",
     [("kicad", "KiCad"), ("raspberry-pi", "Raspberry Pi"), (None, "I²C / 1-Wire / ADC"), (None, "MOSFET switching")]),
    ("Software and AI", "SW", "Backends, dashboards and LLM pipelines whose answers can be checked.",
     [("python", "Python"), ("langchain", "LangGraph / RAG"), ("fastapi", "FastAPI"), ("react", "React"), ("spring", "Spring Boot"), ("postgres", "PostgreSQL")]),
    ("Networks and infrastructure", "NET", "Private device networks, containers and socket-level protocols.",
     [("tailscale", "Tailscale"), ("docker", "Docker"), (None, "TCP / UDP"), (None, "Linux")]),
    ("Languages", "LANG", "Working languages for documentation, teams and presentations.",
     [(None, "English"), (None, "French"), (None, "Arabic")]),
]

# Hotspots on the hydroponics board. x/y/z: metres in the GLB's own coordinates (KiCad export:
# x = board x, z = board y, y = height). Positions come from each part's bounds in the exported model;
# parts without a 3D model (J9, J10, J12, F1) use their footprint outline on the board.
# Not shown at the moment (the page keeps the 3D board uncluttered); pass it as the last argument
# of model_viewer() in hydroponics() to bring back numbered pins and the component list.
HYDRO_HOTSPOTS = [
    ("U1", "ESP32-S3-WROOM-1 module", 0.0724, 0.0060, 0.1004, "Runs the FreeRTOS firmware: acquisition on core 1; safety, power and radio on core 0. The Rev 5 spec calls for the N16R8 variant (16 MB flash, 8 MB PSRAM)."),
    ("SW1, SW2", "Reset and boot buttons", 0.0697, 0.0105, 0.0826, "Reset and boot-mode buttons for flashing over native USB."),
    ("J1", "USB data port", 0.0847, 0.0060, 0.1428, "Native USB on GPIO 19 and 20 through 22 Ω series resistors: programming and diagnostics."),
    ("J2", "BME280 terminal", 0.1039, 0.0170, 0.1390, "Air temperature, humidity and pressure on the shared I²C bus (GPIO 21/47, 4.7 kΩ pull-ups)."),
    ("J3", "5 V operating input", 0.1215, 0.0060, 0.1428, "The external 5 V / 2 A operating feed. It powers the 5 V-only branches and one isolation path to the source bus."),
    ("J4", "DS18B20 terminal", 0.1358, 0.0170, 0.1390, "Water temperature on 1-Wire (GPIO 14) with a 4.7 kΩ data pull-up."),
    ("J8", "DFR0026 terminal", 0.1630, 0.0170, 0.1390, "Ambient light on ADC1 channel 0 through a 10 kΩ series resistor and 1 µF to ground."),
    ("J11", "SGP30 terminal", 0.1968, 0.0170, 0.1392, "TVOC and CO₂-equivalent module on the same I²C bus. It stays powered on battery."),
    ("J12", "3.3 V buck module", 0.1340, 0.0030, 0.1184, "MP1584 set to 3.3 V: the retained rail for the ESP32-S3 and the four sensors that keep running during an outage."),
    ("Q2", "External-power sense switch", 0.1577, 0.0220, 0.1070, "IRLZ44N whose gate follows the external 5 V (220 Ω in, 10 kΩ pull-down). While external power is present it holds Q1 off."),
    ("Q1", "Battery-path switch", 0.1709, 0.0220, 0.1090, "IRLZ44N between the 5 V buck output and the source bus. Its gate is biased from the battery side (1 kΩ / 100 kΩ), so it turns on when Q2 lets go, that is when external power drops."),
    ("D1, D2", "1N5822 Schottky diodes", 0.1672, 0.0090, 0.1212, "3 A / 40 V diode OR: D2 from the external 5 V, D1 from the battery path, both into the source bus, so neither feed can back-drive the other."),
    ("J9", "5 V buck module", 0.1757, 0.0030, 0.0930, "MP1584 set to 5 V: steps the 11.1 V battery down for the backup path."),
    ("J10", "3S charger module", 0.2112, 0.0030, 0.0801, "Footprint for the USB-C charging module that charges the 3S LiPo pack through its BMS."),
    ("F1", "2 A fuse", 0.1747, 0.0040, 0.0766, "DC-rated 2 A fuse in the protected battery load path."),
    ("J6", "Battery input", 0.1856, 0.0170, 0.0593, "3S LiPo pack, 11.1 V nominal, 5200 mAh, behind an HX-3S BMS."),
    ("J7", "HC-SR04 terminal", 0.1596, 0.0170, 0.0595, "Reservoir level: trigger on GPIO 17, echo on GPIO 18 through a 1 kΩ / 2 kΩ divider. External 5 V only."),
    ("J14", "pH-4502C terminal", 0.1345, 0.0170, 0.0595, "Reservoir pH on ADC1 channel 6 through a 10 kΩ / 15 kΩ divider, on the ferrite-filtered 5 V branch."),
    ("J5", "SEN0244 terminal", 0.1110, 0.0170, 0.0595, "TDS estimate on ADC1 channel 5 with 100 nF to ground, on the filtered 5 V branch."),
    ("J13", "Relay terminal", 0.0910, 0.0170, 0.0595, "External 5 V, the relay control signal and ground for the external relay module. The Safety task is the only code allowed to switch it, and it starts off."),
]

# ================================================================ shell

NAV = [
    ("projects.html", "Projects"),
    ("experience.html", "Experience"),
    ("about.html", "About"),
]
# The drawer (phones) also lists the pages the top bar leaves to the footer.
DRAWER = NAV + [("reflections.html", "Reflections"), ("resume.html", "Resume and video")]


def head(title, desc, path, current=None):
    full_title = f"{NAME}: engineering portfolio" if title is None else f"{title} · {NAME}"
    def cur(href):
        return ' aria-current="page"' if href == current else ""
    links = "".join(f'<a class="nav__link" href="{{P}}{href}"{cur(href)}>{label}</a>' for href, label in NAV)
    drawer = "".join(f'<a class="drawer__link" href="{{P}}{href}"{cur(href)}>{label}{icon("arrow")}</a>' for href, label in DRAWER)
    resume_cur = cur("resume.html")
    canonical = SITE_URL + ("" if path == "index.html" else path)
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}assets/img/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{{P}}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{{P}}assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{{P}}assets/css/site.css?v=3">
<script>(function(){{var d=document.documentElement;d.classList.add('js');setTimeout(function(){{d.classList.add('is-ready')}},700);try{{var t=localStorage.getItem('theme');if(t==='light'||t==='dark'){{d.dataset.theme=t;var m=document.querySelector('meta[name=theme-color]');if(m)m.content=t==='light'?'#ffffff':'#0a0a0a';}}}}catch(e){{}}}})()</script>
</head>
<body>
<header class="nav">
  <a class="skip-link" href="#main">Skip to content</a>
  <div class="wrap nav__bar">
    <a class="brand" href="{{P}}index.html" aria-label="{NAME}, home">{NAME}</a>
    <nav class="nav__links" aria-label="Main">{links}</nav>
    <div class="nav__actions">
      <button class="icon-btn theme-toggle" type="button" aria-pressed="false" aria-label="Switch to dark theme">{icon("moon", "i i-moon")}{icon("sun", "i i-sun")}</button>
      <a class="btn btn--primary btn--sm nav__cta" href="{{P}}resume.html"{resume_cur}><span><span class="cta-long">Resume</span><span class="cta-short">CV</span> &amp; video</span></a>
      <button class="icon-btn nav__toggle" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Open the menu">{icon("menu")}</button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer">
  <nav aria-label="Mobile">{drawer}</nav>
  <button class="btn theme-toggle drawer__theme" type="button" aria-pressed="false" aria-label="Switch to dark theme">{icon("moon", "i i-moon")}{icon("sun", "i i-sun")}Light or dark theme</button>
  <a class="btn btn--primary" href="{{P}}{CV}" download>{icon("down", "i i-down")}Download the CV</a>
</div>
<main id="main" tabindex="-1">
"""


def footer():
    pages = [("projects.html", "Projects"), ("experience.html", "Experience"), ("about.html", "About"),
             ("reflections.html", "Reflections"), ("resume.html", "Resume and video")]
    links = "".join(f'<li><a href="{{P}}{h}">{l}</a></li>' for h, l in pages)
    return f"""</main>
<footer class="footer" id="contact" aria-labelledby="contact-h">
  <div class="wrap footer__cta">
    <h2 id="contact-h">Let's connect.</h2>
    <p class="muted">Internships, projects or just a question about my work: email is the fastest way to reach me.</p>
    <a class="footer__mail" href="mailto:{EMAIL}">{EMAIL}</a>
    <div class="btn-row">
      <a class="btn" href="{LINKEDIN}" rel="noopener">{logo("linkedin", "i")}LinkedIn</a>
      <a class="btn" href="{GITHUB}" rel="noopener">{logo("github", "i")}GitHub</a>
      <a class="btn" href="{{P}}{CV}" download>{icon("down", "i i-down")}Download the CV</a>
    </div>
  </div>
  <div class="wrap footer__legal">
    <nav aria-label="Footer"><ul class="footer__links">{links}</ul></nav>
    <p>&copy; {YEAR} {NAME} · Tunis · updated {UPDATED}<br>Photographs from MEDTECH Project Day 2025 and 2026, by the project teams.</p>
  </div>
</footer>
<script type="module" src="{{P}}assets/js/site.js"></script>
</body>
</html>
"""


def page(path, title, desc, body, current=None, scripts=""):
    depth = path.count("/")
    prefix = "../" * depth
    html = head(title, desc, path, current) + body + footer().replace("</body>", scripts + "</body>")
    html = html.replace("{P}", prefix)
    html = add_srcset(html, out_dir=(ROOT / path).parent)
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    PAGES.append(path)
    print("wrote", path)


PAGES = []


try:  # Pillow makes the smaller copies; without it the build still runs and uses the copies already on disk.
    from PIL import Image
except ImportError:
    Image = None

# Widths of the smaller copies (name-<w>.webp) offered to the browser next to the original.
VARIANT_WIDTHS = (400, 800, 1200, 1600)


def variants(path):
    """[(file, width)] for an image: its smaller copies, made on first use, then the original. Widths are read from the files."""
    if Image is None:
        found = []
        for w in VARIANT_WIDTHS:
            p = path.with_name(f"{path.stem}-{w}.webp")
            if p.exists():
                found.append((p, w))
        return found
    with Image.open(path) as im:
        full_w = im.width
        out = []
        for w in VARIANT_WIDTHS:
            if w >= full_w * 0.9:
                break
            p = path.with_name(f"{path.stem}-{w}.webp")
            # Remade when missing or older than the original, so a replaced photo never leaves stale copies.
            if not p.exists() or p.stat().st_mtime < path.stat().st_mtime:
                im.resize((w, round(im.height * w / full_w)), Image.LANCZOS).save(p, "WEBP", quality=82, method=6)
                print("  made", p.relative_to(ROOT))
            with Image.open(p) as small:
                out.append((p, small.width))
    return out + [(path, full_w)]


def add_srcset(html, out_dir):
    """Offer every .webp in several widths so each screen downloads only what it shows."""

    def repl(m):
        tag, src = m.group(0), m.group(1)
        if "srcset" in tag or "data-nosrcset" in tag or re.search(r"-(?:400|800|1200|1600)\.webp$", src):
            return tag
        path = (out_dir / src).resolve()
        if not path.exists():
            return tag
        cands = variants(path)
        if len(cands) < 2:
            return tag
        base = src.rsplit("/", 1)[0] + "/" if "/" in src else ""
        srcset = ", ".join(f"{base}{p.name} {w}w" for p, w in cands)
        sizes = re.search(r'data-sizes="([^"]+)"', tag)
        sizes = sizes.group(1) if sizes else SIZES["half"]
        tag = re.sub(r'\s*data-sizes="[^"]+"', "", tag)
        return tag.replace(f'src="{src}"', f'src="{src}" srcset="{srcset}" sizes="{sizes}"')

    return re.sub(r'<img[^>]*?src="([^"]+\.webp)"[^>]*>', repl, html)


# `sizes` for each layout slot: how wide the picture is drawn, so the browser picks the right copy.
# Content column: .wrap is at most 1240px wide; a case-study chapter body is about 63% of it.
SIZES = {
    "half": "(max-width: 899px) 100vw, (max-width: 1240px) 50vw, 640px",        # home bands
    "card": "(max-width: 767px) 100vw, (max-width: 1240px) 50vw, 620px",        # project cards
    "wrap": "(max-width: 1240px) 100vw, 1240px",                                 # full content width
    "chapter": "(max-width: 899px) 100vw, (max-width: 1240px) 60vw, 780px",     # one picture in a chapter
    "chapter-duo": "(max-width: 767px) 100vw, (max-width: 899px) 50vw, (max-width: 1240px) 30vw, 390px",  # two side by side in a chapter
    "lead-main": "(max-width: 767px) 100vw, (max-width: 1240px) 60vw, 760px",   # larger picture of a two-up lead
    "lead-side": "(max-width: 767px) 100vw, (max-width: 1240px) 60vw, 800px",   # smaller picture of a two-up lead (tall box: a landscape photo is drawn wider)
    "next": "(max-width: 767px) 100vw, (max-width: 1240px) 40vw, 500px",
}


# ================================================================ primitives


def btn(href, label, kind="", ic=None, download=False, external=False):
    cls = f"btn {'btn--' + kind if kind else ''}".strip()
    extra = (" download" if download else "") + (' rel="noopener"' if external else "")
    mark = icon(ic, f"i i-{ic}") if ic and ic in SVG else ""
    tail = ARROW if not ic and not download else ""
    return f'<a class="{cls}" href="{href}"{extra}>{mark}{label}{tail}</a>'


def tags(items):
    out = ""
    for key, label in items:
        out += f'<span class="tag">{logo(key) if key else ""}{label}</span>'
    return f'<div class="tag-row">{out}</div>'


def result_badge(text):
    return f'<span class="badge">{icon("trophy")}{text}</span>' if text else ""


def img(src, alt, w, h, pos=None, lazy=True, sizes=None, cls=""):
    """lazy: True (below the fold), False (above the fold) or "high" (the page's main picture: fetched first)."""
    st = f' style="object-position:{pos}"' if pos else ""
    ld = ' loading="lazy"' if lazy is True else (' fetchpriority="high"' if lazy == "high" else "")
    sz = f' data-sizes="{SIZES.get(sizes, sizes)}"' if sizes else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{src}" alt="{alt}" width="{w}" height="{h}"{ld} decoding="async"{st}{sz}>'


def shot(src, alt, w, h, cls="", pos=None, lazy=True, sizes="chapter"):
    return f'<figure class="shot {cls}">{img(src, alt, w, h, pos, lazy, sizes)}</figure>'


def app_frame(src, alt, w, h, title="Hydroponics Control", lazy=True, sizes="chapter"):
    return (f'<figure class="app-window"><div class="app-window__bar" aria-hidden="true"><i></i><i></i><i></i><span>{title}</span></div>'
            f'{img(src, alt, w, h, lazy=lazy, sizes=sizes)}</figure>')


def section_head(title, lede=None, hid=None):
    l = f'<p class="lede">{lede}</p>' if lede else ""
    return f'<div class="section-head"><h2 id="{hid}">{title}</h2>{l}</div>'


def spec_table(rows, label):
    trs = "".join(f'<tr><th scope="row">{k}</th><td>{v}</td></tr>' for k, v in rows)
    return f'<table class="spec" aria-label="{label}"><tbody>{trs}</tbody></table>'


def chapter(num, hid, title, intro, body, wide=False):
    i = f"<p>{intro}</p>" if intro else ""
    return f"""
<section class="chapter{' chapter--wide' if wide else ''}" aria-labelledby="{hid}">
  <div class="chapter__head"><h2 id="{hid}">{title}</h2>{i}</div>
  <div class="chapter__body">{body}</div>
</section>"""


def points(items, one=False, plain=False):
    lis = "".join(f'<li><h3 data-n="{i + 1:02d}">{t}</h3>{p}</li>' for i, (t, p) in enumerate(items))
    return f'<ul class="points{" points--one" if one else ""}{" points--plain" if plain else ""}">{lis}</ul>'


def prose(*paras):
    return '<div class="prose">' + "".join(f"<p>{p}</p>" for p in paras) + "</div>"


def lessons(items):
    return '<ol class="lessons">' + "".join(f"<li><h3>{t}</h3><p>{p}</p></li>" for t, p in items) + "</ol>"


def doc_link(href, name, meta, icon_key, external=False):
    rel = ' rel="noopener"' if external else ""
    dl = "" if external or not href.endswith(".pdf") else " download"
    go = icon("out") if external else icon("down")
    return (f'<li><a class="doc" href="{href}"{rel}{dl}><span class="doc__icon">{logo(icon_key)}</span><span><span class="doc__name">{name}</span>'
            f'<span class="doc__meta">{meta}</span></span><span class="doc__go" aria-hidden="true">{go}</span></a></li>')


def model_viewer(vid, src, poster, pw, ph, label, hotspots=None, mode="full", fit=None, lead=False, sizes="chapter"):
    """Reusable 3D viewer. The poster shows first (and stays if WebGL is missing); the GLB loads near the screen.
    hotspots: list of (ref, name, x, y, z, text) in the model's own coordinates.
    fit: framing (default 0.78); larger shows more around the model. Render the poster with the same value.
    lead: the viewer is the page's main visual, so its poster is fetched first instead of lazily.
    sizes: a SIZES key for the poster (it gets smaller copies like any other picture)."""
    poster_load = 'fetchpriority="high"' if (lead or mode == "hero") else 'loading="lazy"'
    hs = [{"ref": r, "name": n, "x": x, "y": y, "z": z, "text": t} for r, n, x, y, z, t in (hotspots or [])]
    data = f'<script type="application/json" class="mv__data">{json.dumps(hs, ensure_ascii=False)}</script>' if hs else ""
    keys = "Arrow keys rotate, plus and minus zoom, 0 resets the view."
    if mode == "hero":
        bar = (f'<div class="mv__bar"><button class="mv__btn" type="button" data-mv="pause" aria-pressed="false" aria-label="Stop the slow rotation">'
               f'{icon("pause")}<span class="mv__btn-text">Pause</span></button></div>')
        info = ""
    else:
        bar = f"""<div class="mv__bar" role="toolbar" aria-label="3D view controls">
    <button class="mv__btn" type="button" data-mv="iso" data-mv-view aria-pressed="true">{icon("reset")}Reset view</button>
    <button class="mv__btn" type="button" data-mv="top" data-mv-view aria-pressed="false">{icon("top")}Top</button>
    <button class="mv__btn" type="button" data-mv="bottom" data-mv-view aria-pressed="false">{icon("bottom")}Bottom</button>
    <span class="sep" aria-hidden="true"></span>
    {f'<button class="mv__btn" type="button" data-mv="labels" aria-pressed="true">{icon("pin")}Labels</button>' if hs else ""}
    <button class="mv__btn" type="button" data-mv="wire" aria-pressed="false">{icon("wire")}Wireframe</button>
    <button class="mv__btn" type="button" data-mv="pause" aria-pressed="false" aria-label="Stop the slow rotation">{icon("pause")}<span class="mv__btn-text">Pause</span></button>
    <button class="mv__btn" type="button" data-mv="load" hidden>{icon("cube")}Load the 3D model</button>
    <span class="mv__hint" aria-hidden="true">Drag to rotate · click, then scroll to zoom · double-click to reset</span>
  </div>"""
        opts = "".join(f'<option value="{i}">{i + 1}. {escape(h["name"])} ({escape(h["ref"])})</option>' for i, h in enumerate(hs))
        first = hs[0] if hs else {"ref": "", "name": "", "text": ""}
        info = f"""<div class="mv__info">
    <div class="mv__field"><label for="{vid}-part">Component</label><select class="mv__select" id="{vid}-part">{opts}</select></div>
    <div class="mv__detail" aria-live="polite"><span class="mv__detail-ref">{escape(first["ref"])}</span><span class="mv__detail-name">1. {escape(first["name"])}</span><span class="mv__detail-text">{escape(first["text"])}</span></div>
  </div>""" if hs else ""
    fit_attr = f' data-fit="{fit}"' if fit else ""
    return f"""<div class="mv mv--{mode}" id="{vid}" data-model="{src}" data-mode="{mode}"{fit_attr}>
  <div class="mv__stage" tabindex="0" role="application" aria-roledescription="3D viewer" aria-label="{label}. {keys}">
    <img class="mv__poster" src="{poster}" alt="{label}" width="{pw}" height="{ph}" {poster_load} decoding="async" data-sizes="{SIZES.get(sizes, sizes)}">
    <div class="mv__pins"></div>
    <p class="mv__status" role="status"></p>
  </div>
  {bar}
  {info}
  {data}
</div>"""


def view_links(*links):
    """A row of 'View the ...' buttons that open a drawing (PDF or image) in a new tab."""
    out = "".join(f'<a class="btn btn--sm" href="{href}" target="_blank" rel="noopener">{icon("doc", "i i-doc")}{label}{icon("out", "i i-out")}</a>'
                  for href, label in links)
    return f'<div class="btn-row view-links">{out}</div>'


def figma_screens(items):
    """Phone screens from Figma as one strip: (slug, caption, alt, height at 600 px wide)."""
    out = "".join(f'<figure class="phone">{img(f"../assets/img/securefit-screen-{k}.webp", alt, 600, h, sizes="(max-width: 639px) 50vw, (max-width: 1023px) 33vw, 190px")}'
                  f'<figcaption><span>{i + 1:02d}</span>{cap}</figcaption></figure>' for i, (k, cap, alt, h) in enumerate(items))
    return f'<div class="phones">{out}</div>'



VIEWER_SCRIPT ='<script type="module" src="{P}assets/js/mv/model-viewer.js"></script>\n'


def project_band(p, i, base=""):
    """One project as a full-width band: picture on one side, the whole story on the other. Bands alternate sides."""
    href = f"{base}projects/{p['slug']}.html"
    # The band box is 4:3 and crops to fill: a wider photo is drawn wider than the box, so ask for more pixels.
    k = max(1.0, (p["w"] / p["h"]) / (4 / 3))
    sizes = "half" if k < 1.05 else f"(max-width: 899px) {round(100 * k)}vw, (max-width: 1240px) {round(50 * k)}vw, {round(640 * k)}px"
    media = img(base + p["img"], p["alt"], p["w"], p["h"], p.get("pos"), sizes=sizes)
    mcls = "band__media band__media--render" if p.get("render") else "band__media"
    result = f'<p class="band__result">{icon("trophy")}{p["result"]}</p>' if p["result"] else ""
    return f"""
    <article class="band{' band--flip' if i % 2 else ''}" aria-labelledby="b-{p['slug']}">
      <div class="wrap band__grid">
        <a class="{mcls}" href="{href}" tabindex="-1" aria-hidden="true">{media}</a>
        <div class="band__text">
          <h3 id="b-{p['slug']}">{p['name']}</h3>
          <p class="band__meta">{p['when']} · {p['role'].split(',')[0]}</p>
          <p class="band__about">{p['about']}</p>
          {result}
          <div class="btn-row">{btn(href, "Learn more", "primary")}</div>
        </div>
      </div>
    </article>"""



# ================================================================ pages: home


def experience_rows():
    rows = [(r["when"], r["title"], r["org"], r["line"], f"experience.html#{r['id']}") for r in INTERNSHIPS]
    out = ""
    for when, title, org, line, href in rows:
        out += f"""
        <li><a class="row" href="{href}">
          <span class="row__when">{when}</span>
          <span class="row__main"><span class="row__title">{title}</span><span class="row__org">{org}</span></span>
          <span class="row__line">{line}</span>
        </a></li>"""
    return f'<ul class="rows">{out}\n      </ul>'


def toolkit():
    out = ""
    for title, _code, _text, tools in SKILLS:
        items = "".join(f'<li>{logo(k) if k else ""}{label}</li>' for k, label in tools)
        out += f'<div class="kit__row"><h3>{title}</h3><ul class="kit__tools">{items}</ul></div>'
    return f'<div class="kit">{out}</div>'


def home():
    bands = "".join(project_band(p, i) for i, p in enumerate(PROJECTS))
    body = f"""
  <section class="hero" aria-labelledby="hero-h">
    <div class="wrap hero__inner" data-enter>
      <figure class="hero__portrait">{img("assets/img/portrait.webp", "Portrait of " + NAME, 960, 1200, lazy="high", sizes="(max-width: 479px) 120px, 148px")}</figure>
      <h1 id="hero-h">{NAME}</h1>
      <p class="hero__role">Computer Systems Engineering student · MEDTECH, Tunis</p>
      <p class="hero__bio">I'm a fourth-year engineering student who enjoys turning ideas into working prototypes, from the electronics and the code inside them to the apps people use. Together with my teammates, I've reached the MEDTECH Project Day podium twice. I've also interned in AI, finance software and networking, and I'm heading toward edge computing and IoT.</p>
      <div class="btn-row">
        {btn("#work", "See my projects", "primary")}
        <a class="btn" href="{LINKEDIN}" rel="noopener">{logo("linkedin", "i")}LinkedIn</a>
      </div>
    </div>
  </section>

  <section class="work work--flush" id="work" aria-labelledby="work-h">
    <h2 class="sr-only" id="work-h">Projects</h2>
    {bands}
    <div class="wrap work__more"><a class="arrow-link" href="projects.html">All projects, including open-source and course work {ARROW}</a></div>
  </section>

  <section class="section" id="experience" aria-labelledby="exp-h">
    <div class="wrap">
      {section_head("Experience", "Three summer internships in Tunis, three different stacks.", "exp-h")}
      {experience_rows()}
    </div>
  </section>

  <section class="section section--alt" id="toolkit" aria-labelledby="kit-h">
    <div class="wrap">
      {section_head("Toolkit", "Everything here was used on a project or an internship on this site.", "kit-h")}
      {toolkit()}
    </div>
  </section>
"""
    page("index.html", None, "Portfolio of Yassine El Gares, Computer Systems Engineering student at MEDTECH, Tunis: connected devices, embedded firmware, circuit boards and the software around them.",
         body)


# ================================================================ pages: projects index


def project_card(p):
    """A project on the Projects page: the technical summary, full role, domains and tools (the home page tells the story)."""
    href = f"projects/{p['slug']}.html"
    mcls = "card__media card__media--render" if p.get("render") else "card__media"
    media = img(p["img"], "", p["w"], p["h"], p.get("pos"), sizes="card")
    doms = " · ".join(dict(DOMAINS)[d] for d in p["domains"])
    return f"""
    <a class="card proj" href="{href}">
      <div class="{mcls}">{media}</div>
      <div class="card__body">
        <p class="card__meta">{p['when']} · {p['role']}</p>
        <h3 class="card__title">{p['name']}</h3>
        <p class="card__text">{p['line']}</p>
        <p class="proj__domains">{doms}</p>
        {tags(p['tools'])}
        <div class="card__foot">{result_badge(p['result'])}<span class="arrow-link">Read the case study {ARROW}</span></div>
      </div>
    </a>"""


def projects_index():
    cards = "".join(project_card(p) for p in PROJECTS)
    other = ""
    for n, y, c, d, s, u in OTHER_WORK:
        other += f"""
    <a class="card proj proj--code" href="{u}" rel="noopener">
      <div class="card__body">
        <p class="card__meta">{y} · {c}</p>
        <h3 class="card__title">{n}</h3>
        <p class="card__text">{d}</p>
        {tags(s)}
        <div class="card__foot"><span class="arrow-link">See the code on GitHub {icon("out")}</span></div>
      </div>
    </a>"""
    body = page_head("Projects", "Everything I've built at MEDTECH and on my own: four team projects with full write-ups, then open-source and course projects.") + f"""
<section class="section section--tight" aria-labelledby="h-cases">
  <div class="wrap">
    {section_head("Team projects", "Each one has a write-up with photos, the hardware, and my part in it.", "h-cases")}
    <div class="proj-grid">{cards}
    </div>
  </div>
</section>
<section class="section section--alt" aria-labelledby="h-other">
  <div class="wrap">
    {section_head("Open-source and course projects", "Smaller builds, all public on GitHub.", "h-other")}
    <div class="proj-grid proj-grid--3">{other}
    </div>
  </div>
</section>
"""
    page("projects.html", "Projects", "Embedded, PCB, signal-processing and software projects by Yassine El Gares: a hydroponics controller board, a health monitoring station, a home safety robot, a smart bicycle lock, and open-source and course projects.", body, "projects.html")


# ================================================================ pages: case studies


def case_page(p, spec_rows, lead, chapters, docs, refl_key, crumb=("../projects.html", "Projects"), learned=True):
    badges = result_badge(p["result"])
    badges = f'<div class="case-head__badges">{badges}</div>' if badges else ""
    slugs = [q["slug"] for q in PROJECTS]
    if p["slug"] in slugs:
        n = PROJECTS[(slugs.index(p["slug"]) + 1) % len(PROJECTS)]
        nmedia = img("../" + n["img"], "", n["w"], n["h"], n.get("pos"), sizes="next")
        nxt = f"""<section class="section section--tight" aria-label="Next case study">
  <div class="wrap">
    <a class="card next-case" href="{n['slug']}.html">
      <div class="card__body"><h2 class="card__title next-case__title">{n['name']}</h2><p class="band__meta">Next case study</p><p class="card__text">{n['card']}</p><span class="arrow-link">Read it {ARROW}</span></div>
      <div class="card__media{' card__media--render' if n.get('render') else ''}">{nmedia}</div>
    </a>
  </div>
</section>"""
    else:
        nxt = f"""<section class="section section--tight" aria-label="Back">
  <div class="wrap"><a class="arrow-link" href="{crumb[0]}">Back to {crumb[1].lower()} {ARROW}</a></div>
</section>"""
    body = f"""
<section class="page-head" aria-labelledby="page-h">
  <div class="wrap case-head">
    <div class="case-head__text" data-enter>
      <p class="crumbs"><a href="{crumb[0]}">{crumb[1]}</a><span aria-hidden="true">/</span><span>{p['short']}</span></p>
      <h1 id="page-h">{p['name']}</h1>
      <p class="lede">{p['line']}</p>
      {badges}
    </div>
    {spec_table(spec_rows, "Specifications of " + p['name'])}
  </div>
</section>
<section class="case-lead" aria-label="{p['name']}: main visual">
  <div class="wrap">{lead}</div>
</section>
<div class="wrap">
{''.join(chapters)}
{chapter("", "h-learn", "What I learned", "The lessons I took to the next project.", lessons(REFLECT[refl_key])) if learned else ""}
{chapter("", "h-docs", "Documents and code", None, f'<ul class="docs">{docs}</ul>')}
</div>
{nxt}
"""
    return body


def hydroponics():
    p = PROJECTS[0]
    spec = [
        ("Role", "Firmware lead; PCB and power contributor"),
        ("Period", "Fall 2026 · firmware Rev 3"),
        ("MCU", "ESP32-S3-WROOM-1 · N16R8 in the Rev 5 spec (16 MB flash, 8 MB PSRAM)"),
        ("Board", "2-layer, 165.5 × 90.5 mm, KiCad · 67 footprints, 69 vias"),
        ("Sensors", "BME280, SGP30, DS18B20, DFR0026, SEN0244, pH-4502C, HC-SR04"),
        ("Power", "USB 5 V feed + 3S LiPo (11.1 V, 5200 mAh) backup"),
        ("Firmware", "C on FreeRTOS · 8 tasks on 2 cores"),
        ("Code", f'<a href="{GITHUB}/Hydroponics-Monitoring-System-Firmware" rel="noopener">GitHub repository</a>'),
    ]
    lead = model_viewer("board", "../assets/models/hydroponics-board.glb", "../assets/img/hydro-board-full.webp", 1600, 900,
                        "Interactive 3D model of the hydroponics controller PCB, exported from the team's KiCad project", lead=True, sizes="wrap")
    lead += view_links(("../assets/docs/hydroponics-pin-layout.pdf", "View the pin layout"),
                       ("../assets/docs/hydroponics-power-circuit.pdf", "View the power circuit"))
    # The two 3D-printed cases, meshed straight from the Autodesk Fusion designs (tools/fusion/export_meshes.py,
    # then tools/js/fusion-to-glb.mjs and prepare-model.mjs). Printed parts only: no reference PCB or modules.
    cases = (
        '<div class="case-model"><h3>PCB case</h3><p class="muted">Upper and lower cover around the controller board, '
        'with every connector, button and port labelled in inlaid white.</p>'
        + model_viewer("pcb-case", "../assets/models/hydroponics-pcb-case.glb", "../assets/img/hydro-pcb-case-full.webp", 1600, 900,
                       "Interactive 3D model of the 3D-printed PCB case, upper and lower cover, from the Autodesk Fusion design")
        + '</div><div class="case-model"><h3>Sensor case</h3><p class="muted">Body, lid, cable entry plates and the probe holders '
        'that slide along the rail on its bottom face.</p>'
        + model_viewer("sensor-case", "../assets/models/hydroponics-sensor-case.glb", "../assets/img/hydro-sensor-case-full.webp", 1600, 900,
                       "Interactive 3D model of the 3D-printed sensor case with its lid, plates and probe holders, from the Autodesk Fusion design", fit=1.0)
        + '</div>')
    chapters = [
        chapter("01", "h-problem", "The problem", None, prose(
            "A hydroponic system depends on its water: pH, nutrient strength and temperature drift slowly, and nobody watches them all day. A grow lamp or pump left on by a frozen controller is a hazard.",
            "The team needed a controller that <strong>measures everything continuously</strong>, never reports a missing value as a real one, and <strong>falls back to a safe state on its own</strong> when something fails. I led the firmware and contributed to the power design and the PCB.")),
        chapter("02", "h-cases", "The cases", "Both enclosures were designed in Autodesk Fusion and printed in black and white PLA+. Drag to turn them around.", cases),
        chapter("04", "h-built", "Implementation", None, points([
            ("Seven sensor drivers on FreeRTOS", "<p>One acquisition task owns every bus and runs each driver on an absolute-deadline schedule.</p>"),
            ("A safety task on its own core", "<p>It wakes on every alarm or every 100 ms, latches alarms, and switches the lamp off whenever the light reading is stale or faulty.</p>"),
            ("Power and PCB", "<p>Automatic switchover from USB to the battery, with a current budget of about 23 hours of backup. I contributed to the 2-layer KiCad board through to fabrication-ready files.</p>"),
            ("Bluetooth LE desktop app", "<p>A versioned contract with a Windows and Linux app: live readings, CSV and JSON export, sensor switches and on-device calibration.</p>"),
        ]) + tags(p["tools"]) + '<div class="duo">' +
            app_frame("../assets/img/hydro-metrics.webp", "Metrics page of the desktop app: filters by controller, time range and metric, a trend chart and CSV and JSON export", 2880, 2000, sizes="chapter-duo") +
            app_frame("../assets/img/hydro-sensors.webp", "Sensors page of the desktop app: each sensor with its live health and an on-off switch", 2880, 2000, sizes="chapter-duo") + "</div>"),
        chapter("05", "h-status", "Results and status", "Stated plainly: what runs on the board, and what only passes host tests so far.", f"""<ul class="status">
  <li><span class="badge badge--ok">{icon("check")}Tested on hardware</span><p>Drivers for every sensor, acquisition, safety and supervision, the Bluetooth link and configuration (work packages 1 to 8).</p></li>
  <li><span class="badge badge--plain">Host-tested only</span><p>On-device calibration and low-power mode (work package 9) build and pass host tests; low-power transitions ship switched off until they are tested on the circuit.</p></li>
  <li><span class="badge">Known trade-off</span><p>The Bluetooth LE link is open, with no pairing, so any computer can reconnect at once. The data is not encrypted; this is documented for a later revision.</p></li>
</ul>""" + app_frame("../assets/img/hydro-dashboard.webp", "Dashboard of the desktop app: ten live readings and the controller's CPU, RAM and storage use", 2880, 2000)),
    ]
    docs = (doc_link("../assets/docs/hydroponics-firmware-architecture.pdf", "Firmware architecture, Rev 3", "PDF · 33 pages · layers, pin contract, timing budget, decision log", "pdf2")
            + doc_link("../assets/docs/hydroponics-rtos-architecture.pdf", "FreeRTOS design, Stage 4", "PDF · 35 pages · tasks, scheduling, channels, safety, supervision", "pdf2")
            + doc_link("../assets/docs/hydroponics-pin-layout.pdf", "Pin layout", "PDF · 1 page · every sensor wired to the ESP32-S3, with its front-end parts", "pdf2")
            + doc_link("../assets/docs/hydroponics-power-circuit.pdf", "Power circuit", "PDF · 1 page · charger, battery, buck converters, switchover and decoupling", "pdf2")
            + doc_link(GITHUB + "/Hydroponics-Monitoring-System-Firmware", "Firmware and desktop app source", "GitHub · C firmware, Python app, host tests", "github", True))
    body = case_page(p, spec, lead, chapters, docs, "hydroponics", learned=False)
    page("projects/hydroponics.html", p["name"], "Case study: an ESP32-S3 controller on a custom 2-layer PCB, with FreeRTOS firmware, a safety core, 3S battery backup and a Bluetooth LE app. Interactive 3D board.",
         body, "projects.html", scripts=VIEWER_SCRIPT)


def health():
    p = PROJECTS[1]
    spec = [
        ("Role", "Team leader, team of six"),
        ("Period", "Spring 2026"),
        ("Result", "3rd, MEDTECH Project of the Year 2026"),
        ("Acquisition", "ESP32 · AD8232 ECG, MAX30102 HR/SpO₂, MLX90614 temperature, pill sensor"),
        ("Processing", "Raspberry Pi Zero 2W · JSON over UART"),
        ("Cloud", "Supabase with row-level security · Next.js dashboard"),
        ("Board", "Custom 2-layer PCB in a 3D-printed case"),
        ("Code", f'<a href="{GITHUB}/health-station" rel="noopener">GitHub repository</a>'),
    ]
    lead = f"""<div class="trio">
  {shot("../assets/img/health-team.webp", "The Health Station team at MEDTECH Project Day 2026 behind the red device and a laptop showing the interface", 1800, 1350, "shot--zoom", "50% 55%", lazy="high", sizes="lead-main")}
  {shot("../assets/img/health-device.webp", "The Health Station: a red enclosure with a screen and ECG electrode leads", 1152, 2048, "shot--zoom", "50% 54%", lazy=False, sizes="lead-side")}
</div>"""
    chapters = [
        chapter("01", "h-problem", "The problem", None, prose(
            "Checking heart rate, oxygen, ECG and temperature usually means several devices, and remembering medication is a separate problem again. We built <strong>one portable station</strong> that measures all five and keeps the history for the user and a caregiver.",
            "It was built for learning and is not a certified medical device.")),
        chapter("02", "h-board", "Circuit and board", "A custom two-layer board carries the ESP32 DevKit and a header for each sensor, so nothing on the station is held by loose jumper wires.",
                shot("../assets/img/health-pcb-3d.webp", "3D view of the custom Health Station PCB in KiCad: the ESP32-DevKitC footprint in the middle, the sensor headers around it", 1216, 827, "shot--contain")
                + view_links(("../assets/docs/health-station-schematic.pdf", "View the schematic"), ("../assets/img/health-wiring-diagram.webp", "View the wiring diagram"))),
        chapter("03", "h-design", "Design", "The cut between the two processors was the first decision: time-critical sampling on the ESP32; storage, screen and network on the Raspberry Pi.",
                shot("../assets/img/health-sensors-clean.webp", "The assembled electronics: the ECG, temperature, heartbeat and oxygen and IR sensors on the ESP32 board, wired to the Raspberry Pi Zero 2WH and the screen", 1198, 682, "shot--paper")
                + '<h3 class="figure-title">The 3D-printed enclosure</h3><div class="enclosure">'
                + shot("../assets/img/health-enclosure-closed.webp", "3D model of the closed enclosure, with the window for the screen", 625, 463, "shot--paper enclosure__main")
                + shot("../assets/img/health-enclosure-open.webp", "3D model of the open enclosure, showing the mounts inside", 366, 213, "shot--paper")
                + shot("../assets/img/health-enclosure-tray.webp", "3D model of the enclosure frame with its side openings", 366, 213, "shot--paper")
                + "</div>"),
        chapter("04", "h-how", "Implementation", None, points([
            ("ESP32 for acquisition", "<p>Samples ECG (AD8232), heart rate and SpO<sub>2</sub> (MAX30102), body temperature (MLX90614) and the pill compartment sensor, then streams JSON readings over UART.</p>"),
            ("An IIR chain for the ECG", "<p>High-pass, low-pass, a 50/60 Hz notch and a median filter turn the raw AD8232 output into a usable trace.</p>"),
            ("Raspberry Pi Zero 2W for processing", "<p>Stores readings locally, drives the screen, raises alerts and forwards events to a Supabase database.</p>"),
            ("Web dashboard", "<p>A Next.js dashboard reads each user's device data, protected by row-level security.</p>"),
        ]) + tags(p["tools"]) + prose(
            f'Afterwards I extracted the four sensor drivers into the <a href="{GITHUB}/ESP-Open-Health-Library" rel="noopener">ESP Open Health Library</a>: reusable ESP-IDF components, including an interrupt-driven MAX30102 driver and the ECG filter pipeline.')),
        chapter("05", "h-result", "Results", "Leading the team of six through to a working station on the day.",
                prose("The station placed <strong>3rd for MEDTECH Project of the Year 2026</strong>. With JSON over UART as the fixed contract between the two processors, the firmware, the Pi service and the dashboard were built in parallel and tested on their own before integration.")
                + shot("../assets/img/health-podium.webp", "The Health Station team on stage at the Project Day 2026 award ceremony", 1400, 1867, "shot--zoom", "50% 35%").replace('class="shot', 'style="aspect-ratio:4/3" class="shot')),
    ]
    docs = (doc_link("../assets/docs/health-station-schematic.pdf", "Schematic", "PDF · 1 page · KiCad schematic: the ESP32 DevKit, the ECG module and the sensor headers", "pdf2")
            + doc_link(GITHUB + "/health-station", "Health Station", "GitHub · ESP32 firmware, Raspberry Pi service, Next.js dashboard", "github", True)
            + doc_link(GITHUB + "/ESP-Open-Health-Library", "ESP Open Health Library", "GitHub · MAX30102, AD8232, MLX90614 and FC-51 drivers for ESP-IDF", "github", True))
    body = case_page(p, spec, lead, chapters, docs, "health-station", learned=False)
    page("projects/health-station.html", p["name"], "Case study: a portable ESP32 and Raspberry Pi station measuring heart rate, ECG, SpO2, temperature and pill intake. Team leader, 3rd at MEDTECH Project of the Year 2026.", body, "projects.html")


def homeguard():
    p = PROJECTS[2]
    spec = [
        ("Role", "Team member"),
        ("Period", "Fall 2025 · Real-Time Embedded Systems course"),
        ("Result", "1st place in the course"),
        ("MCU", "STM32"),
        ("Sensors", "Ultrasonic distance, gas, environmental"),
        ("Link", "Wi-Fi module · Tailscale private network"),
        ("Language", "C"),
        ("Drivers", '<a href="https://github.com/YassineM44/STM-Open-Library" rel="noopener">STM-Open-Library</a>'),
    ]
    lead = shot("../assets/img/homeguard-robot.webp", "The Home Guard robot: a black enclosure on four wheels with ultrasonic distance sensors at the front", 1346, 853, "shot--zoom", "50% 55%", lazy="high", sizes="wrap").replace('class="shot', 'style="aspect-ratio:21/10" class="shot')
    chapters = [
        chapter("01", "h-problem", "The problem", None, prose(
            "A gas leak or bad air in a room is easy to miss until it is a problem. Fixed sensors only cover one spot. Home Guard <strong>moves through the room</strong>, measures as it goes, and sends what it finds to a system that can analyse it and raise an alert.")),
        chapter("02", "h-how", "Design", "Three jobs on one STM32: drive without hitting anything, measure as it goes, and report without exposing the robot.",
                points([
                    ("Scans and avoids obstacles", "<p>Ultrasonic distance sensors at the front measure the path ahead; when an obstacle is close, the robot leaves its path and steers around it.</p>"),
                    ("Measures as it drives", "<p>Gas and environmental sensors take readings across the room instead of in one fixed spot.</p>"),
                    ("Reports over a private network", "<p>Readings go over Wi-Fi through Tailscale to a remote system for analysis and alerts, with no public port open on the robot.</p>"),
                ]) + shot("../assets/img/homeguard-avoidance.webp", "Obstacle avoidance: the robot's intended straight path to an obstacle and the curved path around it", 740, 431, "shot--paper")),
        chapter("03", "h-part", "Implementation", "My part: the firmware and the peripheral drivers.", prose(
            "I developed the robot's firmware in C and integrated the STM32 drivers for the <strong>distance, gas, environmental, Wi-Fi and motor-control modules</strong>: each one tested alone on the bench, then combined on the robot.",
            'The team published its peripheral drivers as an open library: <a href="https://github.com/YassineM44/STM-Open-Library" rel="noopener">STM-Open-Library</a> on GitHub.') + tags(p["tools"])),
        chapter("04", "h-result", "Results", None, prose("The robot took <strong>1st place in the Real-Time Embedded Systems course</strong> in Fall 2025.")),
    ]
    docs = doc_link("https://github.com/YassineM44/STM-Open-Library", "STM-Open-Library", "GitHub · the team's STM32 peripheral drivers", "github", True)
    body = case_page(p, spec, lead, chapters, docs, "home-guard")
    page("projects/home-guard.html", p["name"], "Case study: an autonomous STM32 robot in C that scans indoor spaces, measures gas and air conditions, and reports over Tailscale. 1st place in its course.", body, "projects.html")


def securefit():
    p = PROJECTS[3]
    spec = [
        ("Role", "Team member, one of four"),
        ("Period", "Spring 2025"),
        ("Result", "Winner, MEDTECH Project of the Year 2025"),
        ("Controller", "Raspberry Pi"),
        ("Interface", "Web app, designed in Figma first"),
        ("Language", "Python"),
        ("Team", "Mohamed Amine Bacha, Malek Mtimet, Yassine Maazouz, Yassine El Gares"),
    ]
    lead = f"""<div class="trio">
  {shot("../assets/img/securefit-lock.webp", "The Secure Fit lock prototype, a white 3D-printed padlock with a blue bicycle logo, on the Project Day stand", 1600, 1200, "shot--zoom", "50% 62%", lazy="high", sizes="lead-main")}
  {shot("../assets/img/securefit-team-2.webp", "The Secure Fit team holding their certificates and the Project of the Year trophy", 1800, 1350, "shot--zoom", "50% 40%", lazy=False, sizes="lead-side")}
</div>"""
    chapters = [
        chapter("01", "h-problem", "The idea", None, prose(
            "Bike locks are either cheap and easy to break, or heavy and inconvenient. Secure Fit is a <strong>working, app-controlled lock</strong>: the owner locks and unlocks from a web interface, and a Raspberry Pi drives the mechanism.")),
        chapter("02", "h-how", "Design and implementation", None, points([
            ("Interface first", "<p>Every screen and lock state was designed in Figma and agreed by the team before the code was written.</p>"),
            ("Raspberry Pi controller", "<p>The Pi runs the control logic and drives the locking mechanism.</p>"),
            ("Web interface", "<p>The owner's screens for locking, unlocking and checking the lock's state.</p>"),
        ]) + tags(p["tools"])),
        chapter("03", "h-screens", "The app, designed in Figma", "The main screens, in the order the owner meets them: from creating an account to unlocking the bike and checking the ride.",
                figma_screens([
                    ("welcome", "Welcome", "Start screen with the Secure Fit logo and a Get Started button", 1284),
                    ("signup", "Sign up", "Sign-up form with an email and a phone number, flagging an email that is already registered", 1299),
                    ("verify", "Verification", "A four-digit code sent by SMS to confirm the phone number", 1299),
                    ("login", "Log in", "Log-in form with the phone number", 1299),
                    ("home", "Lock and unlock", "Home screen: the lock's status, a Lock button, fingerprint unlock and the ride on a map", 1298),
                    ("analytics", "Ride report", "Daily report: ride duration, calories, distance and carbon saved", 1298),
                ]), wide=True),
        chapter("04", "h-result", "Results", "Shown working at MEDTECH Project Day 2025.", prose("It won <strong>MEDTECH Project of the Year 2025</strong>.")
                + '<div class="duo">' + shot("../assets/img/securefit-team.webp", "The team with their Best Student Project certificates at the stand", 1400, 1867, "shot--zoom", "50% 30%", sizes="chapter-duo").replace('class="shot', 'style="aspect-ratio:4/5" class="shot')
                + shot("../assets/img/securefit-podium.webp", "The team on stage at the Project Day award ceremony", 960, 1280, "shot--zoom", "50% 30%", sizes="chapter-duo").replace('class="shot', 'style="aspect-ratio:4/5" class="shot') + "</div>"),
    ]
    docs = doc_link(GITHUB, "GitHub profile", "github.com/Yassine511 · all public repositories", "github", True)
    body = case_page(p, spec, lead, chapters, docs, "secure-fit")
    page("projects/secure-fit.html", p["name"], "Case study: an app-controlled smart bicycle lock built on a Raspberry Pi with a Figma-designed web interface. Winner of MEDTECH Project of the Year 2025.", body, "projects.html")


def iso42001():
    p = ISO
    r = INTERNSHIPS[0]
    spec = [
        ("Context", "Internship · Teamwill Consulting, Tunis"),
        ("Period", r["when"]),
        ("Standard", "ISO/IEC 42001 · AI management systems"),
        ("Scope", "Policy documents against 65 requirements"),
        ("Retrieval", "Hybrid: BM25 and vector search"),
        ("Stack", "Python, FastAPI, LangGraph, React, PostgreSQL"),
        ("Code", f'<a href="{GITHUB}/ISO-42001-Conformity-Platform" rel="noopener">GitHub repository</a>'),
    ]
    lead = """
<div class="pipeline" role="img" aria-label="Pipeline: policy documents, hybrid retrieval, LLM judge, deterministic citation verifier, then either a finding with a located citation or an abstention.">
  <div class="stage"><span class="stage__n">01 · IN</span><p class="stage__title">Policy documents</p><p>The organisation's own policies, split and indexed.</p></div>
  <div class="stage"><span class="stage__n">02 · RETRIEVE</span><p class="stage__title">Hybrid retrieval</p><p>BM25 and vector search per requirement.</p></div>
  <div class="stage"><span class="stage__n">03 · JUDGE</span><p class="stage__title">LLM judge</p><p>A LangGraph node assesses each of the 65 requirements and quotes its evidence.</p></div>
  <div class="stage stage--key"><span class="stage__n">04 · VERIFY</span><p class="stage__title">Citation verifier</p><p>Deterministic: the quote must be found word for word in the source.</p></div>
  <div class="stage"><span class="stage__n">05 · OUT</span><p class="stage__title">Finding or abstain</p><p>Only located evidence reaches the reviewer.</p></div>
</div>
<div class="pipeline__out">
  <div class="ok"><b>Located</b><p>The finding is shown with its exact passage and source.</p></div>
  <div class="no"><b>Not located</b><p>The finding abstains instead of showing an invented citation.</p></div>
</div>"""
    chapters = [
        chapter("01", "h-problem", "The problem", None, prose(
            "Checking an organisation's policies against ISO/IEC 42001 means reading every document against 65 requirements and pointing to the evidence for each one. LLMs read policies well, but they are <strong>equally good at inventing evidence</strong>, and an invented citation in an audit is worse than none.")),
        chapter("02", "h-how", "Implementation", None, points([(f"Step {i + 1}", f"<p>{t}</p>") for i, t in enumerate(r["points"])], one=True) + tags(r["stack"])),
        chapter("03", "h-result", "Results", None, prose(
            "On the held-out test set, <strong>no unlocatable citation was shown to users</strong>: every quote either matched the source exactly or the finding abstained.",
            "The platform was evaluated on a held-out gold set with confidence intervals, and scores use only human-confirmed findings.")),
    ]
    docs = doc_link(GITHUB + "/ISO-42001-Conformity-Platform", "ISO 42001 Conformity Platform", "GitHub · LangGraph pipeline, FastAPI backend, React interface", "github", True)
    body = case_page(p, spec, lead, chapters, docs, "teamwill", crumb=("../experience.html", "Experience"))
    page("projects/iso-42001.html", p["name"], "Internship project: an ISO/IEC 42001 conformity platform with hybrid retrieval, an LLM judge and a deterministic citation verifier. Teamwill Consulting, 2026.", body, "experience.html")


# ================================================================ pages: experience, reflections, about, CV


def page_head(title, lede):
    return f"""
<section class="page-head" aria-labelledby="page-h">
  <div class="wrap"><div class="page-head__inner" data-enter>

    <h1 id="page-h">{title}</h1>
    <p class="lede">{lede}</p>
  </div></div>
</section>"""


def experience():
    roles = ""
    for r in INTERNSHIPS:
        pts = "".join(f"<li>{x}</li>" for x in r["points"])
        link = ""
        if r["link"]:
            href, label = r["link"]
            ext = href.startswith("http")
            rel = ' rel="noopener"' if ext else ""
            go = icon("out") if ext else ARROW
            link = f'<p style="margin-top:var(--s-2)"><a class="arrow-link" href="{href}"{rel}>{label} {go}</a></p>'
        roles += f"""
      <li class="tl-item" id="{r['id']}"><p class="tl-when">{r['when']}</p>
        <div class="tl-body"><h3>{r['title']}</h3><p class="tl-org">{r['org']}</p><ul>{pts}</ul>{tags(r['stack'])}{link}</div></li>"""
    body = page_head("Internships.", 'Three summers in Tunis, three different stacks. What each one taught me is on the <a class="link" href="reflections.html">reflections page</a>.') + f"""
<section class="section section--tight" aria-label="Internships">
  <div class="wrap"><ol class="timeline">{roles}</ol></div>
</section>
"""
    page("experience.html", "Experience", "Internships at Teamwill Consulting (AI software), GTI Financial Software (credit platform) and 3S GlobalNet (network infrastructure).", body, "experience.html")


def reflections():
    blocks = [
        ("hydroponics", "Hydroponics Monitoring System", "Firmware lead · Fall 2026", "projects/hydroponics.html"),
        ("health-station", "Health Station", "Team leader · Spring 2026", "projects/health-station.html"),
        ("teamwill", "Teamwill Consulting", "AI Software Engineering Intern · Summer 2026", "experience.html#teamwill"),
        ("home-guard", "Home Guard", "Team member · Fall 2025", "projects/home-guard.html"),
        ("gti", "GTI Financial Software", "Software Engineering Intern · Summer 2025", "experience.html#gti"),
        ("secure-fit", "Secure Fit", "Team member · Spring 2025", "projects/secure-fit.html"),
        ("3s", "3S GlobalNet", "Network Infrastructure Intern · Summer 2024", "experience.html#3s-globalnet"),
    ]
    out = ""
    for key, name, ctx, href in blocks:
        label = "Read the case study" if href.startswith("projects/") else "See the role"
        out += f"""
    <article class="refl" id="r-{key}" aria-labelledby="rh-{key}">
      <div class="refl__head"><p class="tl-org">{ctx}</p><h2 id="rh-{key}">{name}</h2><p><a class="arrow-link" href="{href}">{label} {ARROW}</a></p></div>
      {lessons(REFLECT[key])}
    </article>"""
    body = page_head("What each project taught me.", "Newest first: the lessons that changed how I work.") + f"""
<section class="section section--tight" aria-label="Reflections by project and internship">
  <div class="wrap">{out}
  </div>
</section>
<section class="section section--alt" aria-labelledby="h-common">
  <div class="wrap about-strip" style="align-items:start">
    <div>{section_head("Across all of them: decide what fails, then make it provable.", None, "h-common")}</div>
    {prose("Across firmware, robots and LLM pipelines, the same habit keeps paying off: <strong>decide what the system does when something goes wrong, and make it provable</strong>. A relay that defaults to off, a reading that says it is stale, a citation that must be found in the source or the answer abstains.",
           "The second habit is writing things down: architecture documents before code, decision logs, plain status notes. It is what lets a team of students work on one device without stepping on each other, and it is what I want to keep doing on larger systems.")}
  </div>
</section>
"""
    page("reflections.html", "Reflections", "Key learnings from each project and internship: fail-safe firmware, team leadership, signal processing and verifiable AI.", body, "reflections.html")


def about():
    interests = points([
        ("Real-time embedded systems", "<p>Scheduling on FreeRTOS, deadlines, and fail-safe design where the safety logic cannot be delayed.</p>"),
        ("Edge computing and IoT", "<p>Doing the measuring and deciding on the device, and reaching it safely over private networks.</p>"),
        ("Sensors and signal processing", "<p>Turning noisy analog signals, like a raw ECG, into readings you can trust.</p>"),
        ("Boards and power", "<p>PCB design in KiCad, battery backup and current budgets.</p>"),
        ("Trustworthy AI", "<p>LLM systems whose answers can be checked: verified citations, abstention, measured reliability.</p>"),
    ], plain=True)
    edu = spec_table([
        ("MEDTECH, Tunis", "Computer Systems Engineering, fourth year of a five-year integrated programme"),
        ("Coursework", "Signals and Systems, Feedback Control Systems, Electronic Devices and Circuits, Electrical Circuits, Real-Time Embedded Systems, Computer Organization and Design, Electromagnetism, Probability and Statistics"),
        ("This term, Fall 2026", "Digital Signal Processing, Advanced Digital Systems, Computer Networks"),
        ("Bourguiba Pioneer High School of Tunis", "Science Baccalaureate, 2023"),
    ], "Education")
    skills = spec_table([
        ("Programming", "C, Python, Java, TypeScript, SQL"),
        ("Embedded", "ESP32, STM32, Raspberry Pi, FreeRTOS, I²C, 1-Wire, ADC, Bluetooth, PlatformIO, KiCad"),
        ("Software and AI", "LangGraph, RAG, FastAPI, Spring Boot, React, Angular, PostgreSQL, Docker, Git, Linux"),
        ("Languages", "Arabic (native), French and English (professional working proficiency)"),
    ], "Skills and languages")
    contact = f"""<ul class="docs contact-list">
  <li><a class="doc" href="mailto:{EMAIL}"><span class="doc__icon">{icon("mail")}</span><span><span class="doc__name">Email</span><span class="doc__meta">{EMAIL}</span></span><span class="doc__go" aria-hidden="true">{icon("arrow")}</span></a></li>
  {doc_link(LINKEDIN, "LinkedIn", "linkedin.com/in/yassine-el-gares-a9b354291", "linkedin", True)}
  {doc_link(GITHUB, "GitHub", "github.com/Yassine511", "github", True)}
  {doc_link(CV, "CV", "Yassine_El_Gares_CV.pdf · one page", "pdf2")}
</ul>"""
    body = f"""
<section class="page-head" aria-labelledby="page-h">
  <div class="wrap about-strip">
    <figure class="portrait">{img("assets/img/portrait.webp", "Portrait of " + NAME, 960, 1200, lazy="high", sizes="(max-width: 899px) min(90vw, 420px), (max-width: 1240px) 38vw, 470px")}</figure>
    <div class="about-strip__text" data-enter>

      <h1 id="page-h">Hi, I'm Yassine.</h1>
      <div class="prose">
        <p>I'm a fourth-year student in <strong>Computer Systems Engineering at the Mediterranean Institute of Technology (MEDTECH)</strong> in Tunis, a five-year integrated engineering programme. Before that I earned the science baccalaureate at Bourguiba Pioneer High School of Tunis in 2023.</p>
        <p>Most of my work is embedded: real-time firmware on ESP32 and STM32 microcontrollers, sensor drivers, power design, and the safety logic that keeps a device in a known state when something fails. I also work on the other end of the data, from dashboards to LLM pipelines that must show where every answer comes from.</p>
        <p><strong>Where I'm heading:</strong> I want to specialise in edge computing and IoT, building small connected devices that measure, decide and act on their own, reliably and on little power. My next step is a master's degree in electrical and electronic engineering, then work on embedded products that people depend on.</p>
      </div>
      <div class="btn-row">{btn(CV, "Download the CV", "primary", ic="down", download=True)}{btn("resume.html", "CV and video résumé")}</div>
    </div>
  </div>
</section>
<div class="wrap">
{chapter("01", "h-int", "What interests me", None, interests)}
{chapter("02", "h-edu", "Education", None, edu)}
{chapter("03", "h-skills", "Skills and languages", None, skills)}
{chapter("04", "h-contact", "Contact details", "Email is the fastest way to reach me.", contact)}
</div>
"""
    page("about.html", "About", "About Yassine El Gares: Computer Systems Engineering student at MEDTECH, interested in edge computing, IoT and real-time embedded systems. Background, interests, skills and contact details.", body, "about.html")


def resume():
    # VIDEO RÉSUMÉ: when the video is ready, replace the <div class="video-slot"> block below with ONE of:
    #   YouTube:  <div class="video-slot"><iframe src="https://www.youtube-nocookie.com/embed/VIDEO_ID" title="Video résumé of Yassine El Gares" allow="encrypted-media; picture-in-picture" allowfullscreen style="width:100%;height:100%;border:0"></iframe></div>
    #   MP4 file: <div class="video-slot"><video controls preload="metadata" poster="assets/img/portrait.jpg" style="width:100%;height:100%"><source src="assets/video/video-resume.mp4" type="video/mp4"></video></div>
    # then run: python tools/build.py
    body = page_head("Resume and video.", f"The one-page CV to download or read here, updated {UPDATED}, and a short video introduction.") + f"""
<section class="section section--tight" id="cv" aria-labelledby="h-cv">
  <div class="wrap">
    {section_head("CV", f'One page, last updated {UPDATED}. <a class="link" href="{CV}">Open the PDF on its own</a>.', "h-cv")}
    <div class="btn-row" style="margin-bottom:var(--s-5)">{btn(CV, "Download the CV", "primary", ic="down", download=True)}</div>
    <object class="pdf-frame" data="{CV}#view=FitH" type="application/pdf" aria-label="CV of {NAME}">
      <p style="padding:var(--s-5)">Your browser cannot show the PDF here. <a class="link" href="{CV}">Open the CV</a>.</p>
    </object>
  </div>
</section>
<section class="section section--alt" id="video" aria-labelledby="h-video">
  <div class="wrap">
    {section_head("Video résumé", "About 90 seconds in my own words: who I am, the project I am proudest of, and what I want to work on next.", "h-video")}
    <div class="video-slot">
      {img("assets/img/health-team.webp", "", 1800, 1350, "50% 55%", sizes="(max-width: 1240px) 60vw, 800px")}
      <div class="video-slot__text"><p>The video résumé is being recorded.</p><p>It will play here. Until then, the CV above and the case studies tell the same story in more detail.</p></div>
    </div>
  </div>
</section>
"""
    page("resume.html", "CV and video résumé", "Download the one-page CV of Yassine El Gares and watch his video résumé.", body, "resume.html")


def notfound():
    body = page_head("This page does not exist.", "The address may have changed in the redesign. The projects and the CV are one click away.") + f"""
<section class="section section--tight" aria-label="Where to go">
  <div class="wrap"><div class="btn-row">{btn("{P}index.html", "Go to the home page", "primary")}{btn("{P}projects.html", "See the projects")}</div></div>
</section>
"""
    html = head("Page not found", "This page does not exist.", "404.html") + body + footer()
    (ROOT / "404.html").write_text(html.replace("{P}", SITE_URL), encoding="utf-8")
    print("wrote 404.html")


def sitemap():
    urls = "".join(f"<url><loc>{SITE_URL}{'' if p == 'index.html' else p}</loc></url>" for p in PAGES)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    print("wrote sitemap.xml, robots.txt")


if __name__ == "__main__":
    home(); projects_index(); hydroponics(); health(); homeguard(); securefit(); iso42001()
    experience(); reflections(); about(); resume(); notfound(); sitemap()
