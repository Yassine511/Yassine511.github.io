# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML, CSS and a little vanilla JS, no build step, hosted on GitHub Pages (user's answer). Relative paths only, so it works from a user site or a project repo.

## Users

- Admissions committees, internship recruiters and engineering managers checking an embedded/IoT student. They usually open it from a CV or LinkedIn link, read for two to five minutes, and decide whether to shortlist or open the CV.
- MEDTECH course assessors who grade the e-portfolio against a checklist: About page, CV, video résumé, at least one academic project with media, co-curricular activities, reflections, cohesive design, clear navigation.

## Product Purpose

The personal e-portfolio of Yassine El Gares, a fourth-year Computer Systems Engineering student at MEDTECH (Mediterranean Institute of Technology), Tunis. It shows the engineering work behind the CV (firmware, hardware, PCB, software, AI evaluation) with real artefacts, and makes it easy to get the CV and get in touch. Success: a reader understands in one screen what he builds, then finds proof in the project pages.

## Positioning

He works across the stack of a small connected device: real-time firmware on ESP32/STM32, sensors, power and a 2-layer PCB, plus the software and LLM side (internship building an ISO/IEC 42001 conformity platform). His projects are documented like engineering work: architecture PDFs, pin maps, decision logs, fail-safe rules. The portfolio stays general; it does not target one programme or school.

## Operating Context

- Read on a laptop in an office or at home, often next to the CV PDF; sometimes on a phone from LinkedIn.
- Assessed against the MEDTECH e-portfolio checklist.

## Capabilities and Constraints

- Contact (from the CV, real, must be printed): yassine.elgares@medtech.tn, linkedin.com/in/yassine-el-gares-a9b354291, github.com/Yassine511. Phone stays in the downloadable CV only (user chose to keep it in the CV).
- Video résumé: recorded and embedded on resume.html (assets/video/video-resume.mp4, about 51 s, 1080x1920).
- Co-curricular content: only what the CV supports (MEDTECH Project Day 2025 and 2026, internships). No invented clubs or hobbies.
- Interests: professional ones from the CV (edge computing, IoT, real-time embedded systems, LLM applications and evaluation).

## Brand Commitments

- Visual direction (28 November 2026 redesign, at the user's request): dark-first technical look, graphite
  surfaces, one PCB-copper accent, Geist and Geist Mono, a live 3D model of the real hydroponics board. The red
  and white look (and the earlier green notebook look) were dropped: the user found them unprofessional and
  "not for engineers". Stack stays a static Python generator. See DESIGN.md and docs/redesign-audit.md.
- Name as written: Yassine El Gares.

## Evidence on Hand

- CV: `master/EPFL/Yassine_El_Gares_CV.pdf` (to be rebuilt with a general profile line for the web).
- Photographs and figures from the team portfolio (Medicore Health Station, Home Guard, Secure Fit): team photos, podiums, poster, product shots, block diagrams, PCB render, 3D enclosure.
- Hydroponics: GitHub repo Yassine511/Hydroponics-Monitoring-System-Firmware with Firmware Architecture PDF (Rev 3) and RTOS Architecture PDF, and a desktop app with a demo mode (screenshots captured from it). No photos of the hydroponics hardware.
- Other repos: ISO-42001-Conformity-Platform, ESP-Open-Health-Library, health-station, smart-learning-system, multiplayer-game-arena, E-credit.
- Hydroponics KiCad project (board, BOM, Rev 5 redesign specification, power diagram): `D:\Downloads\Hydroponics-Monitoring-System-main`. The site's 3D board is exported from it.
- Absent, must not be fabricated: testimonials, grades/GPA, clubs, hobbies, hardware photos of the hydroponics build, claims that calibration or low-power mode were tested on hardware (README says not flashed yet), an encrypted Bluetooth link (README says the link is open).

## Product Principles

1. Every claim traces to the CV or a repo; reflections are written from documented decisions and reviewed by Yassine.
2. Show the artefact (diagram, app, PCB, photo) before describing it.
3. Facts in his own plain engineering voice: short sentences, numbers with units, no hype.
4. Assessors must find each checklist item within seconds from the navigation.

## Accessibility & Inclusion

WCAG 2.1 AA contrast, keyboard navigation with visible focus, alt text on every image, reduced-motion respected.
