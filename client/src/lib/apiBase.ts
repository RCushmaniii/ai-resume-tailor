/**
 * Base path for every backend call.
 *
 * Always same-origin. In production Caddy routes resume.cushlabs.ai/api/* to
 * the Flask container; in development the Vite dev server proxies /api to
 * localhost:5000 (vite.config.ts). There is deliberately no environment
 * override: a stale VITE_API_URL pointing at the retired Render backend was
 * baked into the production build from 2026-06-19, and the site's CSP
 * (connect-src) blocked every analysis, pricing and checkout call.
 *
 * File: client/src/lib/apiBase.ts
 */
export const API_BASE = '/api';
