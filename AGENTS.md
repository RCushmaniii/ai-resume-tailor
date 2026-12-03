# AI Resume Tailor — agent instructions

This file provides context for Claude Code to work effectively on this project.

## Project Overview

**AI Resume Tailor** is a bilingual (EN/ES) SaaS application that helps job seekers optimize their resumes for Applicant Tracking Systems (ATS). It provides AI-powered analysis with structured feedback, privacy-first design (no data storage), and zero-friction UX.

**Live:** https://resume.cushlabs.ai
**Status:** Production MVP (v2.0.0) - working toward full SaaS with monetization

---

> ## **IMPORTANT: Proactive Product Advisor**
>
> **You are not just an engineer - you are a product advisor.** Proactively challenge complexity and advocate for simplicity. Apply these principles without being asked:
>
> 1. **Simplify UX** - If a feature adds complexity users don't need, suggest removing it
> 2. **"It Just Works"** - Modern apps don't ask users to configure things that should be automatic
> 3. **Fewer Choices = Better** - Don't expose settings users shouldn't need to think about
> 4. **Challenge Requirements** - If something seems over-engineered, say so and propose simpler alternatives
> 5. **Think Like a User** - Would your mom understand this UI? If not, simplify it
>
> **Example phrases to use:**
>
> - _"Do users really need a Start/Stop button, or should the service just always run?"_
> - _"This setting adds complexity - can we just pick a sensible default?"_
> - _"Instead of 3 options, what if we just did the right thing automatically?"_
>
> **When implementing features, always ask:** Is there a way to deliver the same value with less UI, fewer options, or zero configuration?

---

## Quick Start Commands

```bash
# Frontend development (port 5173)
cd client && pnpm dev

# Backend development (port 5000)
cd server && venv\Scripts\activate && python app.py

# Full verify (typecheck + lint + build)
pnpm verify

# Health check
cd client && pnpm health-check
```

## Architecture

```
client/               # React 19 + Vite + TypeScript frontend
  src/
    components/       # UI components (shadcn/ui based)
      analyze/        # Analysis-specific (AnalysisReport, ValidatedTextArea, etc.)
      auth/           # Auth dialogs and modals
      subscription/   # Payment/upgrade components
      ui/             # Base shadcn components
    contexts/         # React Context (SubscriptionContext, SignInPromptContext)
    hooks/            # Custom hooks (useAnalysisLimit)
    i18n/             # Translations (en.ts, es.ts)
    lib/              # Utilities (api.ts, useAuth.ts, fetchWithAuth.ts, store.ts)
    pages/            # Route pages (Analyze, Landing, Login, etc.)
    types/            # TypeScript interfaces (analysis.ts)

server/               # Flask + Python 3.11 backend
  app.py              # Main Flask app with CORS, validation, Clerk auth
  ai_engine.py        # OpenAI integration (model set by OPENAI_MODEL)
  scoring_engine.py   # ATS scoring algorithm
  database.py         # Neon Postgres database helpers
  clerk_webhooks.py   # Clerk webhook handlers (user.created, etc.)
  stripe_integration.py  # Stripe payment handling
  schema.sql          # Database schema (run against Neon)
  analyzers/          # Modular analysis modules
    resume_quality.py
    interview_prep.py
    cover_letter.py
    role_fit.py

docs/                 # Comprehensive documentation
  AI_STARTUP.md       # Read this first - project index
  AI_ENGINEERING_RULES.md
  DESIGN.md           # Design system, colors, typography
  LESSONS_LEARNED.md  # Solutions to past bugs
  WORLD_CLASS_SAAS_ROADMAP.md  # Feature roadmap
```

## Tech Stack

| Layer    | Technology                                                                                                       |
| -------- | ---------------------------------------------------------------------------------------------------------------- |
| Frontend | React 19, Vite, TypeScript, Tailwind CSS, shadcn/ui                                                              |
| State    | Zustand, React Context, @tanstack/react-query                                                                    |
| i18n     | react-i18next (EN/ES)                                                                                            |
| Backend  | Flask 3.0, Python 3.11, Gunicorn                                                                                 |
| AI       | OpenAI gpt-5.4-mini (OPENAI_MODEL), JSON output                                                                  |
| Auth     | Clerk (email/password, Google, LinkedIn OAuth)                                                                   |
| Database | Neon Serverless Postgres                                                                                         |
| Payments | Stripe (test mode; live migration pending)                                                                       |
| Hosting  | Hetzner VPS: Caddy serves the static frontend and proxies `/api/*` to the Flask container (see Deployment below) |

## Key Files to Know

| File                                               | Purpose                              |
| -------------------------------------------------- | ------------------------------------ |
| `client/src/pages/Analyze.tsx`                     | Main analysis page                   |
| `client/src/components/analyze/AnalysisReport.tsx` | Results visualization                |
| `client/src/types/analysis.ts`                     | TypeScript interfaces + transformers |
| `client/src/lib/api.ts`                            | API client functions                 |
| `client/src/i18n/en.ts`                            | English translations                 |
| `server/app.py`                                    | Flask API endpoints                  |
| `server/ai_engine.py`                              | OpenAI integration                   |
| `server/scoring_engine.py`                         | Scoring algorithm                    |

## API Endpoints

| Endpoint       | Method | Purpose                        |
| -------------- | ------ | ------------------------------ |
| `/api/analyze` | POST   | Resume analysis (main feature) |
| `/api/health`  | GET    | Backend health check           |

## Code Patterns

### Adding a New Translation

1. Add key to `client/src/i18n/en.ts`
2. Add corresponding key to `client/src/i18n/es.ts`
3. Use with `const { t } = useTranslation(); t('key.path')`

### Adding a New UI Component

1. Use shadcn/ui as base: `npx shadcn@latest add [component]`
2. Extend in `client/src/components/ui/`
3. Follow existing patterns in `components/analyze/`

### API Response Types

- Always define in `client/src/types/analysis.ts`
- Use `transformAnalysisResult()` for backward compatibility
- Backend returns enterprise format, frontend transforms to display format

### State Management

- **Auth/Credits:** Zustand store (`lib/store.ts`)
- **Subscriptions:** SubscriptionContext
- **API Data:** @tanstack/react-query

## Environment Variables

**Frontend (.env):**

```
VITE_CLERK_PUBLISHABLE_KEY=pk_...
```

There is no API URL setting. Every call goes to same-origin `/api` (`client/src/lib/apiBase.ts`): Caddy routes it in production, the Vite dev server proxies it to `localhost:5000` in development. A stale `VITE_API_URL` pointing at the retired Render backend took the analyzer down from 2026-06-19 to 2026-12-02, so the setting was removed rather than corrected. A test fails if it comes back.

**Backend (.env):**

```
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-5.4-mini
FRONTEND_URL=https://resume.cushlabs.ai
CLERK_SECRET_KEY=sk_...
CLERK_WEBHOOK_SECRET=whsec_...
DATABASE_URL=postgres://user:pass@ep-xxx.region.aws.neon.tech/neondb
```

**Model choice (2026-12-03):** `gpt-5.4-mini`, picked over gpt-4o and the gpt-6 family by running the production prompt on each. It scored a strong match 100 twice, a clear mismatch 24, in 5-7 s, and it accepts `temperature=0`, which the "same input, same score" design relies on. It is about a third cheaper per analysis than gpt-4o. Reasoning models (gpt-5.5, gpt-6.x) also work, because `_create_extraction_completion` in `server/ai_engine.py` falls back to `reasoning_effort` when a model rejects temperature, but they were slower and the gpt-6 family had no published pricing. To change models, edit `OPENAI_MODEL` in `~/apps/cushlabs-prod-server/.env.resume-tailor` and run `docker compose up -d resume-tailor` there.

## Common Tasks

### Run Type Check

```bash
cd client && pnpm typecheck
```

### Fix Lint Issues

```bash
cd client && pnpm lint:fix
```

### Build for Production

```bash
cd client && pnpm build
```

### Test Backend Locally

```bash
cd server && python app.py
curl http://localhost:5000/api/health
```

## Current Priorities (from Roadmap)

1. **Stripe and Clerk live instances** - Production runs on test instances.
2. **Analysis History** - Needs a product decision first: the FAQ promises "We do not store your data", and `/api/analyze` stores nothing the user submitted. History means either storing only derived results (score, job title) or an explicit opt-in plus new FAQ copy.

**Signed-in credits (done 2026-12-03):** `/api/analyze` requires a Clerk token (401 `AUTH_REQUIRED` otherwise). The first request creates the profile (`get_or_create_profile` in `server/app.py`); nothing depends on the Clerk `user.created` webhook, which never delivered. A credit is reserved atomically before the OpenAI call and refunded if the analysis fails. Free = 3 total, Pro = 50 per period (`server/database.py`).

Sentry is done for the backend (`server/app.py`) and the frontend (`client/src/lib/sentry.ts`).

## Infrastructure

### Authentication (Clerk)

- **Google OAuth** - Primary social login (configured in Clerk Dashboard)
- **LinkedIn OAuth** - Perfect for job seekers context
- **Email/Password** - Built-in with Clerk

Configure in Clerk Dashboard > User & Authentication > Social Connections

### Database (Neon Postgres)

Tables:

- `profiles` - User profiles with credits tracking (auto-created via Clerk webhook)
- `analyses` - Saved analysis history

Schema: `server/schema.sql`

### Clerk Webhooks

- Endpoint: `/api/webhooks/clerk`
- Events: `user.created`, `user.updated`, `user.deleted`
- Auto-creates profiles in Neon when users sign up

## Design Tokens

See `docs/DESIGN.md` for full design system. Key colors:

- Primary: Blue-600 (`#2563eb`)
- Success: Green-500 (`#22c55e`)
- Warning: Amber-500 (`#f59e0b`)
- Critical: Red-500 (`#ef4444`)

## Things to Avoid

- **No hardcoded strings** - Use i18n translation keys
- **No hardcoded URLs** - Use environment variables
- **No storing sensitive data** - Privacy-first design
- **No breaking changes to API** - Transform for backward compatibility
- **No direct DOM manipulation** - Use React patterns

## Testing Guidelines

When tests exist:

```bash
cd client && pnpm test        # Unit tests (Vitest)
cd client && pnpm test:e2e    # E2E tests (Playwright)
cd server && pytest           # Backend tests
```

## Deployment — Hetzner VPS

- **Host:** 178.156.192.117
- **SSH:** `ssh deploy@178.156.192.117`
- **VPS path:** `~/apps/static/resume-tailor/` (frontend static files only). The box holds no checkout of this repo (removed 2026-10-26); the backend runs the GHCR image
- **Orchestration:** `~/apps/cushlabs-prod-server/docker-compose.yml`
- **Domain:** resume.cushlabs.ai (HTTPS via Caddy/Let's Encrypt)
- **Internal port:** 5000 (bound to 127.0.0.1, not exposed publicly)
- **Caddy config:** `Caddyfile` in the `cushlabs-prod-server` repo (source of truth), installed with `scripts/sync-caddy.sh` — needs update if routes change
- **Resource limits:** 4GB RAM total on VPS (~350MB used)

### Deploy backend change

The box never builds. Merging to `main` runs `build-image.yml`, which pushes `ghcr.io/rcushmaniii/ai-resume-tailor:latest`; wait for that run to finish, then:

```bash
ssh deploy@178.156.192.117 'cd ~/apps/cushlabs-prod-server && bash scripts/deploy-service.sh resume-tailor'
```

- `deploy-service.sh` records the running image, pulls, recreates, waits up to 90 s for healthy and rolls back on failure. Never pass `--build`
- Config-only changes (env vars in `~/apps/cushlabs-prod-server/.env.resume-tailor`) just need `docker compose up -d resume-tailor` in that directory
- Logs: `ssh deploy@178.156.192.117 'docker logs -f resume-tailor'`

### Deploy frontend change

From the repo root on an up-to-date, clean `main`:

```bash
bash scripts/deploy-frontend.sh
```

It builds, uploads to `~/apps/static/resume-tailor.new`, swaps that folder into place, keeps the previous build as `resume-tailor.prev`, checks the site returns 200, and prints the one-line rollback. Never copy over the live folder: visitors get a half-uploaded mix and there is nothing to roll back to.

The build needs `VITE_CLERK_PUBLISHABLE_KEY` (and optionally `VITE_SENTRY_DSN`, `VITE_STRIPE_PUBLISHABLE_KEY`) in `client/.env`.

### Health check

```bash
curl https://resume.cushlabs.ai/api/health
```

### Database backup

- Neon free tier provides 6-hour point-in-time recovery (PITR) automatically
- Project: `lingering-feather-33068134` in org `org-snowy-poetry-98147419`
- No manual backup configuration needed; upgrade to paid plan for 7-30 day retention

### Always run before deploying

```bash
pnpm verify
```

## Documentation Index

- `docs/AI_STARTUP.md` - Start here for orientation
- `docs/product/PRD.md` - Product requirements
- `docs/DESIGN.md` - Design system
- `docs/AI_ENGINEERING_RULES.md` - Coding standards
- `docs/LESSONS_LEARNED.md` - Bug solutions
- `docs/WORLD_CLASS_SAAS_ROADMAP.md` - Feature roadmap
- `docs/IMPLEMENTATION_PLAN.md` - Detailed implementation guide
- `docs/product/MONETIZATION_AND_ABUSE_CONTROLS.md` - Quota strategy

## Contact

**Owner:** Robert Cushman
**Email:** robert@cushlabs.ai
**GitHub:** RCushmaniii
