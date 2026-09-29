# CipherVault — Execution Plan for Phases 7, 8, 9

## Status (Updated 2026-09-29)

- ✅ Phase 0-6: Complete (162 tests pass)
- ✅ Phase 4 (Fitur Lengkap): Complete — `search_service.py`, `search.js`, CSP fix applied
- 🔴 Phase 7 (SaaS Completeness): Not started
- 🔴 Phase 8 (Scale & Enterprise): Not started
- 🔴 Phase 9 (Launch & Compliance): Not started

---

## Phase 7 — SaaS Completeness (Target: 75% → 85%)

### 7.1 Analytics Service (`backend/services/analytics_service.py`)

**Files to create:**

- `backend/services/analytics_service.py` — `AnalyticsService` class with `track_signup`, `track_activation`, `track_subscription_start`, `get_funnel_stats`, `get_churn_stats`

**Files to update:**

- `backend/services/auth_service.py` — hook `AnalyticsService.track_signup(db, user.id)` after register
- `backend/services/upload_service.py` — hook `AnalyticsService.track_activation(db, user.id)` on first upload
- `backend/routers/admin.py` — add `/analytics/funnel` and `/analytics/churn` endpoints

**Tests:** `tests/test_analytics.py` (optional, 3+ tests)

---

### 7.2 Dunning Service (`backend/services/dunning_service.py`)

**Files to create:**

- `backend/services/dunning_service.py` — `DunningService` with `process_past_due_subscriptions`, `downgrade_to_free`
- `tests/test_dunning.py` — 5 tests (downgrade after 10 days, reminder at day 1/7, no effect on active, admin-only endpoint)

**Files to update:**

- `backend/routers/admin.py` — add `/admin/dunning/run` endpoint
- `backend/services/billing_service.py` — integrate dunning logic

---

### 7.3 Landing Page (`frontend/landing.html`)

**Files to create:**

- `frontend/landing.html` — public landing with hero, features grid, pricing, FAQ, footer
- `frontend/js/landing.js` — scroll animations, FAQ accordion

**Requirements:**

- Load `i18n.js` (not `auth.js`)
- SEO meta tags: `description`, `og:title`, `og:description`, `og:type`
- CTA links: "Get Started" → `login.html#register`, "Sign In" → `login.html`

---

### 7.4 Support Page (`frontend/support.html`)

**Files to create:**

- `frontend/support.html` — public support center with FAQ, search box, contact form
- `frontend/js/support.js` — client-side FAQ filter, contact form handler

**Optional endpoint:**

- `backend/routers/support.py` — POST `/support/contact`

---

### 7.5 i18n Keys (Fase 7)

**Files to update:**

- `frontend/lang/en.json` — add `landing.*`, `support.*` keys
- `frontend/lang/id.json` — add Indonesian translations

---

### 7.6 Admin Analytics Tab (`frontend/js/admin.js`)

**Files to update:**

- `frontend/js/admin.js` — add `renderAnalytics()` function, new tab button `data-admin-section="analytics"`
- Call `/admin/analytics/funnel` and `/admin/analytics/churn`

---

### 7.7 Tests for Dunning (`tests/test_dunning.py`)

**Create 5 tests:**

1. `test_dunning_downgrade_after_10_days`
2. `test_dunning_sends_reminder_at_day_1`
3. `test_dunning_sends_reminder_at_day_7`
4. `test_dunning_does_not_affect_active_subscriptions`
5. `test_dunning_run_endpoint_requires_admin`

---

## Phase 8 — Scale & Enterprise (Target: 85% → 93%)

### 8.1 CI Pipeline (`.github/workflows/ci.yml`)

**Files to create:**

- `.github/workflows/ci.yml` — lint + test pipeline (Python 3.12, pytest, env vars)
- Check test count >= 150

---

### 8.2 S3 Storage (`backend/storage/s3_backend.py`)

**Files to create:**

- `backend/storage/s3_backend.py` — `S3Storage` class implementing `StorageBackend`
- `.env.example` — `STORAGE_BACKEND`, `S3_BUCKET`, `S3_ENDPOINT_URL`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_REGION`

**Files to update:**

- `backend/config.py` — add S3 settings
- `backend/storage/__init__.py` — select backend based on `settings.storage_backend`
- `requirements.txt` — add `boto3>=1.34.0`

---

### 8.3 Two-Factor Auth (`backend/services/two_factor.py`)

**Files to create:**

- `backend/services/two_factor.py` — `TwoFactorService` with `generate_secret`, `get_totp_uri`, `verify_code`, `generate_backup_codes`, `enable_2fa`, `disable_2fa`

**Files to update:**

- `backend/models/user.py` — add `totp_secret` (String 64, nullable) and `totp_enabled` (Boolean, default False)
- `backend/routers/auth.py` — add `/2fa/setup`, `/2fa/enable`, `/2fa/disable`, `/2fa/verify`
- `backend/services/auth_service.py` — update login flow (return `requires_2fa` + `temp_token` when 2FA enabled)
- `requirements.txt` — add `pyotp>=2.9.0`, `qrcode>=7.4.2`

---

### 8.4 Audit Log Middleware (`backend/middleware/audit_log.py`)

**Files to create:**

- `backend/middleware/audit_log.py` — `AuditLog` class with `_compute_chain_hash`, `append`, `verify_chain`

**Files to update:**

- `backend/models/activity_log.py` — add `chain_hash` (String 64, nullable)
- `backend/routers/admin.py` — add `/admin/audit/verify` endpoint

---

### 8.5 Multi-Region Backup (`scripts/multi_region_backup.sh`)

**Files to create:**

- `scripts/multi_region_backup.sh` — rsync backup to secondary target, clean old files (>14 days)

---

### 8.6 Data Processing Agreement (`docs/DPA.md`)

**Files to create:**

- `docs/DPA.md` — DPA template with sections: Definitions, Subject Matter, TOMs, Sub-processors, Data Subject Rights, Breach Notification, Deletion, Governing Law

---

### 8.7 Load Tests (`tests/test_load.py`)

**Files to create:**

- `tests/test_load.py` — concurrent upload (10 threads) and concurrent download (5 threads) tests using `threading`

---

## Phase 9 — Launch & Compliance Final (Target: 93% → 100%)

### 9.1 Security Policy (`docs/SECURITY.md`)

**Files to create:**

- `docs/SECURITY.md` — Security Policy with Supported Versions, Vulnerability Reporting, Encryption Architecture, Known Limitations, Disclosure Policy

---

### 9.2 Operational Runbook (`docs/RUNBOOK.md`)

**Files to create:**

- `docs/RUNBOOK.md` — Deployment (normal + emergency), Rollback, Health Checks, DB Backup/Restore, Incident Response (API Down, Data Integrity, Security Incident)

---

### 9.3 Go-Live Checklist (`docs/GOLIVE_CHECKLIST.md`)

**Files to create:**

- `docs/GOLIVE_CHECKLIST.md` — Infrastructure, Security, Application, Frontend, Compliance, Performance checklists

---

### 9.4 Terms & Privacy Updates (`frontend/terms.html`, `frontend/privacy.html`)

**Files to update:**

- `frontend/terms.html` — add Subscription/Billing section (Payment, Refund Policy, Auto-Renewal, Cancellation)
- `frontend/privacy.html` — add Payment Information section

---

## Verification After Each Phase

```bash
# 1. Run full test suite
.venv/bin/python -m pytest tests/ -q --tb=short

# 2. Check test count (target: 180+ after all phases)
.venv/bin/python -m pytest tests/ --collect-only -q

# 3. Rebuild container and smoke test
docker compose up --build -d api
curl http://localhost:3000/health/ready

# 4. Manual smoke test (upload/download/share/search/delete/verify)
```

---

## Environment Variables to Add

```env
# Phase 8.2 — S3 Storage
STORAGE_BACKEND=local
S3_BUCKET=ciphervault
S3_ENDPOINT_URL=
S3_ACCESS_KEY=
S3_SECRET_KEY=
S3_REGION=us-east-1
```

---

## Important Notes

1. **Crypto code (`backend/crypto/`) must NOT be modified** — roundtrip integrity is sacred
2. **Always run tests after each change** — 162 tests must remain passing
3. **Byte strings must be ASCII only** — no Unicode/em-dash in `b"..."` literals
4. **Tailwind CDN** — new HTML pages must load from `https://cdn.tailwindcss.com`
5. **i18n** — all new HTML must include `data-i18n` attributes and call `await I18n.init()`
6. **Docker ports** — do NOT change port mappings (3000 for API, 3001 for uptime-kuma)
7. **Git workflow** — always `fetch` before `push`; prefer `rebase` over `merge`
8. **CSP fix applied** — `style-src-elem` directive added to allow `https://fonts.googleapis.com`

---

## Execution Order (Recommended)

```
Phase 7:  7.1 → 7.2 → 7.3 → 7.4 → 7.5 → 7.6 → 7.7
Phase 8:  8.1 → 8.2 → 8.3 → 8.4 → 8.5 → 8.6 → 8.7
Phase 9:  9.1 → 9.2 → 9.3 → 9.4
```

After each group: run tests, rebuild container, manual smoke test.

---

## Current Commit

```
4fce762 fix(phase-4): add search_service, search.js, fix CSP style-src-elem
```

Pushed to: `origin/main` and `github/main`
