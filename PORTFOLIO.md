---
# =============================================================================
# PORTFOLIO.md — AI Resume Tailor
# =============================================================================
portfolio_enabled: true
portfolio_priority: 10
portfolio_featured: false
portfolio_last_reviewed: "2026-12-18"

title: 'AI Resume Tailor'
tagline: 'Compares a resume with a job posting and shows what is missing, in English or Spanish'
slug: 'ai-resume-tailor'

category: 'AI Automation'
target_audience: 'Job seekers who want to see how well their resume matches a specific job'
tags:
  - 'ai'
  - 'saas'
  - 'resume'
  - 'ats'
  - 'job-search'
  - 'bilingual'
  - 'openai'
  - 'stripe'
  - 'clerk'
  - 'flask'

thumbnail: '/images/ai-resume-tailor-thumb.jpg'
hero_images:
  - src: '/images/ai-resume-tailor-01.png'
    alt_en: 'AI Resume Tailor landing page introducing bilingual ATS resume optimization with instant feedback'
    alt_es: 'Página principal de AI Resume Tailor que presenta la optimización bilingüe de currículums para sistemas ATS con retroalimentación instantánea'
  - src: '/images/ai-resume-tailor-02.png'
    alt_en: 'Resume and job description input screen where the user pastes both for analysis'
    alt_es: 'Pantalla de entrada del currículum y la descripción del puesto donde el usuario pega ambos para el análisis'
  - src: '/images/ai-resume-tailor-03.png'
    alt_en: 'ATS match score result with overall compatibility percentage for the pasted resume'
    alt_es: 'Resultado de la puntuación de compatibilidad ATS con el porcentaje general para el currículum pegado'
  - src: '/images/ai-resume-tailor-04.png'
    alt_en: 'Missing keywords panel highlighting terms from the job posting absent in the resume'
    alt_es: 'Panel de palabras clave faltantes que resalta los términos de la oferta de empleo ausentes en el currículum'
  - src: '/images/ai-resume-tailor-05.png'
    alt_en: 'Severity-coded suggestion list using red, amber, and blue to prioritize fixes'
    alt_es: 'Lista de sugerencias codificadas por gravedad que usa rojo, ámbar y azul para priorizar las correcciones'
  - src: '/images/ai-resume-tailor-06.png'
    alt_en: 'Stripe checkout for upgrading from free analyses to a paid plan'
    alt_es: 'Pago con Stripe para pasar de los análisis gratuitos a un plan de pago'
demo_video_url: '/video/ai-resume-tailor-brief.mp4'

live_url: 'https://resume.cushlabs.ai'
demo_url: 'https://resume.cushlabs.ai/analyze'
case_study_url: ''

problem_solved: |
  Employers use Applicant Tracking Systems to sort and search applications, and job seekers rarely
  learn how their resume compared with the posting. Much of the advice they find is generic, not tied
  to the specific job, and written only in English.

solution: |
  The model returns structured JSON with a match score, keyword gaps, and severity-coded
  suggestions, all parsed into type-safe TypeScript interfaces on the frontend. A free
  account includes 3 analyses, with credits reserved on the server and refunded if an
  analysis fails. The interface, the error messages and the analysis itself work in English
  and Spanish, and the resume text is never saved to the database.

key_outcomes:
  - 'A match score, missing keywords and prioritized fixes for one specific job posting'
  - '3 free analyses with a free account, no credit card'
  - 'Resume text is never saved to the database'
  - 'Full EN/ES bilingual coverage across UI and AI-generated analysis'
  - 'Server-side credits: reserved before an analysis, refunded if it fails'

metrics:
  - 'Analysis returned in 5 to 7 seconds when benchmarked on the production server'
  - 'Three models benchmarked on strong-match and mismatch resumes before one was chosen'
  - 'English and Spanish across the interface and the AI analysis'
  - 'Resume text never written to the database'

tech_stack:
  - 'React 19'
  - 'TypeScript'
  - 'Flask / Python 3.11'
  - 'OpenAI API'
  - 'Stripe'
  - 'Clerk'
  - 'Neon PostgreSQL'
  - 'Tailwind CSS'
  - 'shadcn/ui'
  - 'Vercel'
  - 'Render'

complexity: 'Production'

# === REPO HEALTH STATUS ===
# Last audited: 2026-04-06
# Standards defined in: operating-system/delivery/repo-health-baseline.md
health_status:
  sentry: 'Y'
  testing: 'Y'
  ci_cd: 'Y'
  health_endpoint: 'Y'
  security_headers: 'Y'
  rate_limiting: 'Y'
  env_validation: 'Y'
  analytics: 'Y'
  structured_logging: 'Y'
  dependabot: 'Y'
  secret_scanning: 'Y'
  db_backup: 'PITR-6h'
---

## Overview

AI Resume Tailor is a bilingual SaaS application that shows job seekers how their resume compares with a specific job posting and what to fix first. Users paste their resume and a job description, and the system returns a structured analysis with a match score, missing keywords, and severity-coded suggestions.

The application runs a React 19 frontend and a Flask backend, self-hosted on a Hetzner VPS behind Caddy. The AI engine uses OpenAI language models (currently gpt-5.4-mini) with structured JSON output and ATS-focused prompts to keep results consistent from run to run. Authentication is handled by Clerk (Google, LinkedIn, email/password), payments by Stripe embedded checkout (running in test mode, so nobody is charged yet), and user data lives in Neon serverless Postgres.

A free account includes 3 analyses. Privacy is a design decision: resume text is never saved to the database, and each analysis runs in a single request.

## The Challenge

- **ATS Black Box:** Job seekers submit resumes into systems they can't see. Most have no way to know whether their resume will pass keyword filters.
- **Generic Advice:** Existing resume tools provide surface-level feedback rather than job-specific, keyword-level analysis tied to the actual posting.
- **Language Gap:** The Latin American job market is underserved by English-only tools.

## The Solution

**Structured ATS Analysis:** The model returns structured JSON with a match score, keyword gaps, and severity-coded suggestions — all parsed into type-safe TypeScript interfaces on the frontend.

**Credits That Hold Up:** Each account gets 3 free analyses. The server reserves the credit before calling the model and refunds it if the analysis fails.

**Bilingual by Design:** Full i18n coverage across every UI element, error message, and analysis output. English and Spanish are first-class citizens.

**Privacy-First Architecture:** Resume text is not written to the database. Analysis happens in a single request/response cycle.

## Technical Highlights

- **Structured JSON Output:** JSON mode with temperature 0 and a fixed seed where the model supports them, for consistent responses
- **Type-Safe API Contract:** TypeScript interfaces with union types and transformation functions for backward compatibility
- **Modular Analysis Engine:** Separate scoring, keyword extraction, and suggestion modules — each independently testable
- **Severity-Coded UI:** Red/amber/blue visual hierarchy maps directly to AI output severity levels
- **Embedded Stripe Checkout:** Payment flow built into the app, currently in test mode
- **Profiles Created on First Use:** The backend creates the Neon Postgres profile on a user's first signed-in request, so sign-up never depends on a webhook arriving
- **Skeleton Loading States:** Layout-perfect skeletons matching final render dimensions — zero layout shift

## Results

**For the End User:**

- A match score, missing keywords and prioritized fixes in seconds
- 3 free analyses with a free account, no credit card
- English and Spanish across the interface and the analysis
- Resume text never saved to the database

**Technical Demonstration:**

- Full-stack production SaaS with AI, auth, payments, and database
- Clean separation between AI engine, scoring logic, and presentation layer
- Internationalization architecture that scales to additional languages without refactoring
- Privacy-by-design approach that avoids holding personal data it does not need

This project demonstrates end-to-end product engineering: from AI prompt design through payment integration to bilingual UX — a full-stack SaaS built and operated by one person.
