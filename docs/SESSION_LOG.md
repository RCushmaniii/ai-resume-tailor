# Session Log — ai-resume-tailor

Entries are newest-first. Each entry documents one Claude Code working session.

---

## Open Items

> Standing register. Not a dated entry — it is the CURRENT state of what is unfinished.
> **An item leaves this list only when it has been verified end to end.**

### Production runs on Clerk and Stripe test instances

**High** · opened before 2026-10 · blocks: taking real money

Sign-in is a Clerk development instance (the sign-in card says "Development mode") and Stripe is in
test mode, so no visitor can pay. Deferred by Robert on 2026-12-02 ("we'll fix 2 later").

**Next:** create the Clerk production instance and Stripe live keys, then swap
`VITE_CLERK_PUBLISHABLE_KEY` (frontend build) and the backend keys in
`~/apps/cushlabs-prod-server/.env.resume-tailor` on the box.

### Analysis history conflicts with the "We do not store your data" promise

**Medium** · opened 2026-12-02 · blocks: the Pro history feature

`/api/analyze` now stores nothing the user submitted. History needs a product decision first:
store only derived results (score, job title), or an explicit opt-in plus new FAQ copy.

**Next:** Robert picks one; then build the endpoints.

### Pro usage resets on every request once the reset date passes without a renewal webhook

**Low** · opened 2026-12-02 · blocks: nothing unless the Stripe webhook fails

`reset_usage(user_id)` in `/api/analyze` zeroes usage but leaves `analyses_reset_date` in the past,
so if `invoice.paid` never arrives, a Pro user is reset on every call (unlimited).

**Next:** have that path move `analyses_reset_date` forward one period.

---

<!-- New entries go above this line -->

## Session: 2026-12-02 (signed-in credits wired end to end; gpt-5.4-mini; GitHub issue 48)

### Accomplished

- **Issue 48 + tech debt (#49–#53):** malformed JSON returns 400 instead of 500. Added ProxyFix so
  the limiter sees real IPs, a 5/min + 30/day cap on analyze, one gunicorn worker (an in-memory
  limiter was doubled across workers), security dependency bumps, and CI that fails on lint and
  runs the backend tests. Same-origin `/api` replaces `VITE_API_URL`; a stale value had broken the
  analyzer from June to December. New `scripts/deploy-frontend.sh` (swap + `.prev` rollback).
- **Clerk Google icon broken:** CSP `img-src` lacked `img.clerk.com` (cushlabs-prod-server #36).
  The live Caddyfile's scraper containment was committed back to the repo (#37).
- **Model:** gpt-5.4-mini after benchmarking (#54, #55). `_create_extraction_completion` falls back
  to `reasoning_effort` for models that reject temperature. Public copy no longer names GPT-4 (#56).
- **Signed-in credits (#57, #58):** the page required sign-in but never sent the token, and the
  Clerk webhook never delivered (0 profiles). The backend now creates the profile on first
  request, reserves the credit atomically and refunds it on failure, stores no resume text, and
  returns 401 without a token. The guest path is removed.
- Verified live: a real browser sign-in with a throwaway Clerk user (deleted) gave a 200, the
  badge showed 2 left, and the analyses table had 0 rows. No auth and forged auth both get 401.

### Decisions Made

- Free = 3, Pro = 50 everywhere (live column default altered 5→3; zero rows existed).
- OpenAI key not rotated: only resume-tailor uses it.

### Immediate Next Steps

- [ ] Clerk + Stripe live instances (Open Items; top because it blocks revenue).

### Technical Debt

- See Open Items. The Clerk `user.created` webhook is now unnecessary; it is left registered in code.

### Open Questions / Blockers

- Analysis history design (Open Items).

---

## Session: 2026-10-26 (backend container runs as non-root; Sentry finally reports)

**Outcome:** two PRs merged and deployed to the Hetzner box. The Flask container runs as uid 1000
instead of root, and the backend reports errors to Sentry for the first time since the project was
created in April.

### Accomplished

- **Non-root container (#44).** `server/Dockerfile` creates an `app` user (uid 1000, with a home
  directory) and switches to it. No chown layer: the app writes nothing to disk. Proved before
  editing by running the production image on the box with `--user 1000:1000` against the real env
  file (`/api/health` 200, both gunicorn workers booted). That run logged
  `Permission denied: '/.gunicorn'`, which is why the user has a real home directory. New
  `server/.dockerignore` keeps `venv`, tests and env files out of the build context.
- **Sentry (#45).** `sentry-sdk[flask]` initializes only when `SENTRY_DSN` is set. Unhandled
  exceptions (real 5xx) are reported; rejected uploads, auth failures and 429s never become alerts.
  Tracing 10%, no default PII. The DSN of the existing project `cushlabs-resume-tailor` went into
  the box's env file (mode 600). Verified end to end: an info-level probe sent from the live
  container arrived as `CUSHLABS-RESUME-TAILOR-1` and was resolved with a note.
- **Deployed** both via `cushlabs-prod-server/scripts/deploy-service.sh resume-tailor` (auto-rollback
  on failed healthcheck). Live: `uid=1000`, healthy, https://resume.cushlabs.ai/api/health 200. The
  compose service also carries `no-new-privileges` and `cap_drop: ALL` since prod-server PR #30.

### Decisions Made

- No `ignore_errors` list yet: the project has never received a real event. Filters get added when a
  genuinely noisy issue appears, not speculatively.

### Immediate Next Steps

- [ ] `CLAUDE.md` still shows the retired `docker compose up -d --build` deploy line and a Render
      hosting row; the real flow is merge → CI image → `deploy-service.sh resume-tailor`.
- [ ] Sentry project platform is `javascript-nextjs`; set to `python-flask` (cosmetic).
