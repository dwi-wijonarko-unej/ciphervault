# CipherVault — Next Phases Execution Plan
# Fase 7, 8, dan 9

> **Dokumen ini adalah panduan eksekusi mandiri (self-contained) untuk model AI berikutnya.**
> Baca seluruh dokumen sebelum mulai mengerjakan apapun.

---

## Konteks Proyek

CipherVault adalah secure cloud storage dengan enkripsi berlapis UHC + AES-256-CBC + RSA-OAEP.

- **Backend:** Python 3.12 / FastAPI / SQLAlchemy 2.0 / Pydantic 2.x
- **Frontend:** Vanilla HTML/CSS/JS + Tailwind CDN (tidak ada framework JS)
- **Database:** PostgreSQL 16 (Docker production) / SQLite (local dev/test)
- **Auth:** JWT (`python-jose`) + API Key (prefix `cv_`, HMAC-SHA256)
- **Docker:** `docker compose up --build -d api` untuk rebuild container

### Root project directory
```
/home/dwijonarko/repo-unej/ChiperVault/
```

### Cara menjalankan test
```bash
.venv/bin/python -m pytest tests/ -q --tb=short
# Hasil sekarang: 162 passed
```

### Cara rebuild container lokal
```bash
docker compose up --build -d api
```

### Push ke remote
```bash
# Selalu fetch dulu sebelum push untuk hindari rejection
git fetch origin && git fetch github
git rebase origin/main   # jika ada divergence
git push origin main && git push github main
```

---

## Status Implementasi Saat Ini

| Fase | Status | Keterangan |
|------|--------|------------|
| Fase 0 — UHC + AES Engine | ✅ Selesai | |
| Fase 1 — Auth & Fondasi | ✅ Selesai | |
| Fase 2 — Upload + Key Manager | ✅ Selesai | |
| Fase 3 — Download + Share | ✅ Selesai | |
| Fase 4 — Fitur Lengkap + Tests | ✅ Selesai | 162 test pass |
| Fase 5 — Production Hardening | ✅ Selesai | Rate limit, CSP, backup, SMTP |
| Fase 6 — Billing & Subscription | ✅ Selesai | Midtrans, quota, invoice PDF |
| Fase 16 — i18n (ID/EN) | ✅ Selesai | lang/en.json, lang/id.json |
| **Fase 7 — SaaS Completeness** | 🔴 **Belum** | Landing, dunning, analytics |
| **Fase 8 — Skala & Enterprise** | 🔴 **Belum** | S3, 2FA, CI lint/test, audit log |
| **Fase 9 — Launch & Compliance** | 🔴 **Belum** | SECURITY.md, runbook, go-live |

---

## File yang SUDAH ADA (jangan dibuat ulang)

```
backend/
  main.py, config.py, database.py
  crypto/: aes_engine.py, uhc_engine.py, rsa_engine.py, logistic_map.py,
           ai_selector.py, key_manager.py, metadata_generator.py,
           integrity.py, security_analyzer.py
  models/: user.py, stored_file.py, file_key.py, share.py, activity_log.py,
           api_key.py, public_link.py, plan.py, subscription.py,
           invoice.py, payment.py
  schemas/: auth.py, file.py, share.py, api_key.py, public_link.py,
            directory.py, admin.py, billing.py, common.py
  routers/: auth.py, upload.py, download.py, files.py, share.py,
            public_link.py, system.py, admin.py, api_key.py,
            billing.py, admin_billing.py, activity.py
  services/: auth_service.py, upload_service.py, download_service.py,
             file_service.py, share_service.py, public_link_service.py,
             admin_service.py, api_key_service.py, billing_service.py,
             invoice_service.py, email_service.py, directory_service.py,
             gateway_midtrans.py
  middleware/: auth_middleware.py, role_guard.py, rate_limit.py,
               security_headers.py, quota_guard.py
  storage/: base.py, local_storage.py
  seeders/: seed.py, billing_seed.py
  utils/: security.py, token.py

frontend/
  index.html, login.html, admin.html, profile.html, billing.html,
  how-it-works.html, privacy.html, terms.html, breach.html, sla.html
  css/: style.css, components.css, animations.css
  js/: api.js, app.js, auth.js, ui.js, upload.js, files.js, download.js,
       share.js, security.js, system.js, admin.js, profile.js, billing.js,
       directory.js, search.js, theme.js, i18n.js, i18n-legal.js
  lang/: en.json, id.json
  assets/

tests/
  conftest.py, test_crypto_*.py, test_ai_selector.py, test_integrity.py,
  test_security_analyzer.py, test_upload_flow.py, test_download_flow.py,
  test_share_flow.py, test_file_management.py, test_directory.py,
  test_api_key.py, test_public_link.py, test_admin.py, test_rbac.py,
  test_security.py, test_auth.py, test_billing.py, test_phase5_hardening.py,
  test_v6_features.py, test_frontend_stage1_integration.py

.github/workflows/deploy.yml   ← sudah ada, build + SSH deploy ke VPS
scripts/backup.sh               ← sudah ada
Caddyfile, docker-compose.yml, Dockerfile, requirements.txt
```

---

## Pola Kode yang WAJIB Diikuti

### Backend — Router baru
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.middleware.auth_middleware import get_current_user
from backend.models import User

router = APIRouter(prefix="/prefix", tags=["tag"])

@router.get("/endpoint")
def my_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    ...
```

### Backend — Register router di main.py
```python
# Di backend/routers/__init__.py — tambah export
from backend.routers.new_router import router as new_router

# Di backend/main.py — tambah include
app.include_router(new_router)
```

### Backend — Service baru
```python
class NewService:
    @staticmethod
    def do_something(db: Session, user: User) -> dict:
        ...
        db.add(ActivityLog(user_id=user.id, action="action", details="..."))
        db.commit()
        return {"message": "..."}
```

### Frontend — Pola HTML halaman baru
Semua halaman baru harus:
1. Menyertakan inline script anti-flash di `<head>` (tema + bahasa)
2. Load Tailwind CDN: `<script src="https://cdn.tailwindcss.com"></script>`
3. Load CSS: `css/style.css`, `css/components.css`, `css/animations.css`
4. Load JS dalam urutan: `api.js` → `i18n.js` → `ui.js` → `theme.js` → `auth.js` → module JS spesifik
5. Gunakan `data-i18n="key"` untuk semua teks yang bisa ditranslasi
6. Init i18n di DOMContentLoaded: `await I18n.init()`

Contoh anti-flash script (copy persis dari index.html):
```html
<script>
  (function () {
    var saved = localStorage.getItem("cv_theme");
    var prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    var isDark = saved !== null ? saved === "dark" : prefersDark;
    document.documentElement.classList.toggle("dark", isDark);
    var savedLang = localStorage.getItem("cv_lang");
    var lang = savedLang || (navigator.language.startsWith("id") ? "id" : "en");
    document.documentElement.lang = lang;
    document.documentElement.setAttribute("data-lang", lang);
  })();
</script>
```

### Frontend — Tailwind config (copy persis, jangan ubah)
```html
<script>
  tailwind.config = {
    darkMode: "class",
    theme: {
      extend: {
        colors: {
          surface: { DEFAULT: "var(--surface)", card: "var(--surface-card)",
                     hover: "var(--surface-hover)", input: "var(--surface-input)" },
          border: { DEFAULT: "var(--border)", focus: "#2d6a4f" },
          muted: "var(--muted)", body: "var(--bg-body)",
          primary: "var(--text-primary)", secondary: "var(--text-secondary)",
        },
        fontFamily: {
          heading: ['"Space Grotesk"', "system-ui", "sans-serif"],
          sans: ["Inter", "system-ui", "sans-serif"],
        },
        boxShadow: {
          sharp: "4px 4px 0px 0px rgba(0,0,0,0.15)",
          "sharp-hover": "6px 6px 0px 0px rgba(0,0,0,0.2)",
        },
        borderRadius: { sharp: "0", pill: "9999px" },
      },
    },
  };
</script>
```

### Test — Pola file test baru
```python
from __future__ import annotations
from uuid import uuid4
from fastapi.testclient import TestClient
from backend.main import app

def _register_and_login(client, prefix):
    username = f"{prefix}_{uuid4().hex[:8]}"
    password = "Passw0rd!"
    email = f"{username}@example.test"
    client.post("/auth/register", json={"username": username, "email": email, "password": password})
    login_res = client.post("/auth/login", json={"username": username, "password": password})
    assert login_res.status_code == 200
    return login_res.json()["access_token"], login_res.json()["user"]["id"]

def _upload(client, token, name, content):
    return client.post(
        "/files/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": (name, content, "text/plain")},
    )

def _elevate_to_admin(user_id):
    from backend.database import SessionLocal
    from backend.models import User
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        user.role = "admin"
        db.commit()
    finally:
        db.close()
```

### i18n — Cara tambah key terjemahan
```json
// frontend/lang/en.json — tambah key baru
{
  "landing.hero_title": "Secure Your Files with Military-Grade Encryption",
  "landing.hero_subtitle": "..."
}

// frontend/lang/id.json — terjemahan yang sesuai
{
  "landing.hero_title": "Amankan File Anda dengan Enkripsi Tingkat Militer",
  "landing.hero_subtitle": "..."
}
```

---

## FASE 7 — SaaS Completeness

**Target:** 75% → 85% kesiapan SaaS

### 7.1 `backend/services/analytics_service.py` — Buat baru

Fungsi: Track event funnel (signup, activation, first_upload, subscription_start, churn).
Event disimpan di tabel `activity_logs` dengan action prefix `analytics_`.

```python
# Kontrak minimal yang harus diimplementasi:
class AnalyticsService:
    @staticmethod
    def track_signup(db, user_id: int) -> None: ...
    
    @staticmethod
    def track_activation(db, user_id: int) -> None:
        # "activation" = first file upload setelah register
        ...
    
    @staticmethod
    def track_subscription_start(db, user_id: int, plan_name: str) -> None: ...
    
    @staticmethod
    def get_funnel_stats(db) -> dict:
        # Returns: {signups_7d, activations_7d, subscriptions_7d,
        #           activation_rate, conversion_rate}
        ...
    
    @staticmethod
    def get_churn_stats(db) -> dict:
        # Returns: {cancelled_30d, downgraded_30d, churn_rate}
        ...
```

**Hook analytics ke layanan yang sudah ada:**
- Di `auth_service.py` method `register_user`: panggil `AnalyticsService.track_signup(db, user.id)`
- Di `upload_service.py` method `upload`: jika ini upload pertama user, panggil `AnalyticsService.track_activation(db, user.id)`

**Endpoint analytics (tambahkan di `backend/routers/admin.py`):**
```python
@router.get("/analytics/funnel")
def admin_funnel(db=Depends(get_db), _=Depends(require_admin)):
    return AnalyticsService.get_funnel_stats(db)

@router.get("/analytics/churn")
def admin_churn(db=Depends(get_db), _=Depends(require_admin)):
    return AnalyticsService.get_churn_stats(db)
```

---

### 7.2 `backend/services/dunning_service.py` — Buat baru

Fungsi: Handle langganan yang gagal bayar — kirim email reminder, lalu downgrade ke free.

```python
# Model state machine dunning:
# past_due → reminder H+1 → reminder H+3 → reminder H+7 → downgrade ke free

class DunningService:
    REMINDER_DAYS = [1, 3, 7]   # hari setelah past_due
    DOWNGRADE_AFTER_DAYS = 10   # downgrade ke free jika tidak bayar
    
    @staticmethod
    def process_past_due_subscriptions(db) -> dict:
        """
        Dipanggil oleh scheduler/cron harian.
        - Cari subscriptions dengan status='past_due'
        - Hitung berapa hari sejak current_period_end
        - Kirim reminder email sesuai REMINDER_DAYS
        - Downgrade ke free jika >= DOWNGRADE_AFTER_DAYS
        Returns: {"processed": N, "reminders_sent": N, "downgraded": N}
        """
        ...
    
    @staticmethod
    def downgrade_to_free(db, subscription_id: int) -> None:
        """Ubah plan user ke Free, catat activity log."""
        ...
```

**Tambahkan endpoint trigger dunning manual (admin only):**
```python
# Di backend/routers/admin.py atau billing.py
@router.post("/admin/dunning/run")
def run_dunning(db=Depends(get_db), _=Depends(require_admin)):
    return DunningService.process_past_due_subscriptions(db)
```

**Catatan implementasi:**
- Import `EmailService` dari `backend.services.email_service` untuk kirim reminder
- Method `EmailService.send_payment_reminder(user_email, days_overdue)` — buat jika belum ada
- Downgrade berarti: ubah `subscription.plan_id` ke plan Free, set `status='cancelled'`

---

### 7.3 `frontend/landing.html` — Buat baru

Halaman publik (tidak perlu auth). Struktur:

```
Navbar: Logo | Features | Pricing | Sign In | Get Started (CTA)
Hero: Headline + subheadline + dua CTA button (Get Started, How It Works)
      + ilustrasi/screenshot dashboard
Features bento grid: 6 card fitur utama
  - Zero-Knowledge Encryption
  - AI-Adaptive Security
  - Secure Sharing
  - Public Links
  - API Access
  - Audit Trail
Pricing section: 3 tier (Free/Pro/Enterprise) dengan link ke /billing/plans
Social proof: "162 test scenarios passed", enkripsi stats
CTA banner: "Start for free — no credit card required"
Footer: Privacy | Terms | SLA | How It Works | Support | Status
```

**Penting:**
- Tidak perlu load `auth.js` (halaman publik)
- Load `i18n.js` untuk language switcher
- Pricing data boleh hardcoded (tidak perlu fetch API) karena ini landing
- CTA "Get Started" → `login.html#register`
- CTA "Sign In" → `login.html`
- SEO meta tags wajib:
```html
<meta name="description" content="...">
<meta property="og:title" content="CipherVault — Secure Cloud Storage">
<meta property="og:description" content="...">
<meta property="og:type" content="website">
```

---

### 7.4 `frontend/js/landing.js` — Buat baru

```javascript
const Landing = (() => {
  function initScrollAnimations() {
    // IntersectionObserver untuk fade-in saat scroll
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(el => {
        if (el.isIntersecting) el.target.classList.add('visible');
      });
    }, { threshold: 0.1 });
    document.querySelectorAll('.animate-on-scroll').forEach(el => observer.observe(el));
  }

  function initFaqAccordion() {
    document.querySelectorAll('.faq-question').forEach(btn => {
      btn.addEventListener('click', () => {
        const answer = btn.nextElementSibling;
        const isOpen = answer.style.maxHeight;
        // close all
        document.querySelectorAll('.faq-answer').forEach(a => { a.style.maxHeight = ''; });
        if (!isOpen) answer.style.maxHeight = answer.scrollHeight + 'px';
      });
    });
  }

  function init() {
    initScrollAnimations();
    initFaqAccordion();
  }

  return { init };
})();

document.addEventListener('DOMContentLoaded', async () => {
  await I18n.init();
  Landing.init();
});
```

---

### 7.5 `frontend/support.html` — Buat baru

Halaman publik. Struktur:
```
Navbar: sama dengan landing.html
Header: "Support Center" + search box (client-side filter)
FAQ accordion: 8-10 pertanyaan umum tentang:
  - Cara enkripsi bekerja
  - Reset password
  - Cara share file
  - API key
  - Billing & subscription
  - Data privacy
Contact form: Nama, Email, Subject, Message → submit ke mailto atau endpoint
Links: Status page (uptime-kuma port 3001), GitHub Issues, Email support
Footer: sama dengan landing.html
```

Contact form submit: POST ke `/support/contact` (buat endpoint sederhana) atau gunakan `mailto:` link sebagai fallback.

**Endpoint support contact (opsional, tambah di backend):**
```python
# backend/routers/ — bisa tambah ke system.py atau buat support.py
@router.post("/support/contact")
def contact_support(payload: ContactRequest, db=Depends(get_db)):
    # EmailService.send_support_ticket(payload.email, payload.subject, payload.message)
    return {"message": "Your message has been received"}
```

---

### 7.6 i18n keys baru untuk Fase 7

Tambahkan ke `frontend/lang/en.json` dan `frontend/lang/id.json`:

```json
// en.json tambahan
{
  "landing.hero_title": "Secure Your Files with Military-Grade Encryption",
  "landing.hero_subtitle": "Zero-knowledge encrypted storage with AI-adaptive security. Share files safely, access anywhere.",
  "landing.cta_start": "Get Started Free",
  "landing.cta_how": "How It Works",
  "landing.feature_encryption": "Zero-Knowledge Encryption",
  "landing.feature_ai": "AI-Adaptive Security",
  "landing.feature_sharing": "Secure Sharing",
  "landing.feature_links": "Public Links",
  "landing.feature_api": "API Access",
  "landing.feature_audit": "Audit Trail",
  "landing.pricing_title": "Simple, Transparent Pricing",
  "landing.faq_title": "Frequently Asked Questions",
  "support.title": "Support Center",
  "support.search": "Search help articles...",
  "support.contact_title": "Contact Us",
  "support.send": "Send Message"
}
```

```json
// id.json tambahan (terjemahan)
{
  "landing.hero_title": "Amankan File Anda dengan Enkripsi Tingkat Militer",
  "landing.hero_subtitle": "Penyimpanan terenkripsi zero-knowledge dengan keamanan adaptif AI. Bagikan file dengan aman, akses dari mana saja.",
  ...
}
```

---

### 7.7 `tests/test_dunning.py` — Buat baru (minimal 5 test)

```python
# Test yang wajib ada:
def test_dunning_downgrade_after_10_days(): ...
# Buat subscription past_due, set period_end 11 hari lalu, jalankan dunning
# Assert: user di-downgrade ke free plan

def test_dunning_sends_reminder_at_day_1(): ...
# Set period_end 1 hari lalu, run dunning → pastikan EmailService.send_payment_reminder dipanggil

def test_dunning_sends_reminder_at_day_7(): ...
def test_dunning_does_not_affect_active_subscriptions(): ...
def test_dunning_run_endpoint_requires_admin(): ...
```

---

### 7.8 Update `frontend/js/admin.js`

Tambahkan section "Analytics" dengan tab baru setelah "Security":

```javascript
// Di AdminPanel.render():
// Tambah tombol tab baru: data-admin-section="analytics"

// Tambah function:
async function renderAnalytics(container) {
  const [funnel, churn] = await Promise.all([
    API.request("GET", "/admin/analytics/funnel"),
    API.request("GET", "/admin/analytics/churn"),
  ]);
  container.innerHTML = `
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
      <!-- Stats cards: signups_7d, activations_7d, subscriptions_7d, churn_rate -->
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <!-- Funnel table, Churn table -->
    </div>
  `;
}
```

---

## FASE 8 — Skala & Enterprise

**Target:** 85% → 93% kesiapan

### 8.1 `.github/workflows/ci.yml` — Buat baru

File CI khusus untuk lint + test (berbeda dari `deploy.yml` yang sudah ada):

```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: "pip"

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run tests
        run: python -m pytest tests/ -q --tb=short
        env:
          DATABASE_URL: "sqlite:///./test.db"
          SECRET_KEY: "test-secret-key-for-ci-only"
          STORAGE_PATH: "./data/storage"
          RSA_PRIVATE_KEY_PATH: "./data/keys/private.pem"
          RSA_PUBLIC_KEY_PATH: "./data/keys/public.pem"
          AI_MATRIX_STRATEGY: "multi_feature_adaptive"
          AI_ADAPTIVE_R: "true"
          UHC_MODULUS: "257"
          UHC_LOGISTIC_R: "3.923"
          RATE_LIMIT_ENABLED: "false"
          SMTP_HOST: ""
          SMTP_FROM: "test@example.com"
          MAX_UPLOAD_BYTES: "10485760"

      - name: Check test count
        run: |
          COUNT=$(python -m pytest tests/ --collect-only -q 2>&1 | tail -1 | grep -oP '\d+')
          echo "Test count: $COUNT"
          # Gagal jika test count turun drastis
          [ "$COUNT" -ge 150 ] || (echo "Too few tests!" && exit 1)
```

**Catatan:** `deploy.yml` sudah ada dan sudah handle build + push ke GHCR + SSH deploy ke VPS. `ci.yml` ini adalah pipeline terpisah untuk validasi kode saja.

---

### 8.2 `backend/storage/s3_backend.py` — Buat baru

Abstraksi storage ke S3-compatible (MinIO atau AWS S3).
Harus mengimplementasikan interface yang sama dengan `LocalStorage`.

```python
# backend/storage/s3_backend.py
import boto3
from botocore.exceptions import ClientError
from backend.storage.base import StorageBackend

class S3Storage(StorageBackend):
    def __init__(self, bucket: str, endpoint_url: str | None = None,
                 aws_access_key_id: str | None = None,
                 aws_secret_access_key: str | None = None,
                 region: str = "us-east-1"):
        self.bucket = bucket
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,           # None = AWS, URL = MinIO
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region,
        )

    def save(self, filename: str, data: bytes) -> None:
        self.client.put_object(Bucket=self.bucket, Key=filename, Body=data)

    def read(self, filename: str) -> bytes:
        resp = self.client.get_object(Bucket=self.bucket, Key=filename)
        return resp["Body"].read()

    def delete(self, filename: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=filename)

    def exists(self, filename: str) -> bool:
        try:
            self.client.head_object(Bucket=self.bucket, Key=filename)
            return True
        except ClientError:
            return False
```

**Update `backend/config.py`** — tambah settings S3:
```python
storage_backend: str = "local"          # "local" atau "s3"
s3_bucket: str = ""
s3_endpoint_url: str | None = None      # None = AWS, URL string = MinIO
s3_access_key: str = ""
s3_secret_key: str = ""
s3_region: str = "us-east-1"
```

**Update `backend/storage/__init__.py`** — pilih backend berdasarkan config:
```python
from backend.config import get_settings
settings = get_settings()

if settings.storage_backend == "s3":
    from backend.storage.s3_backend import S3Storage
    storage = S3Storage(
        bucket=settings.s3_bucket,
        endpoint_url=settings.s3_endpoint_url or None,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region=settings.s3_region,
    )
else:
    from backend.storage.local_storage import LocalStorage
    storage = LocalStorage(settings.storage_path)
```

**Tambahkan ke `requirements.txt`:**
```
boto3>=1.34.0
```

**Tambahkan ke `.env.example`** (buat file ini jika belum ada):
```env
STORAGE_BACKEND=local     # "local" atau "s3"
S3_BUCKET=ciphervault
S3_ENDPOINT_URL=          # kosong = AWS S3; isi untuk MinIO: http://minio:9000
S3_ACCESS_KEY=
S3_SECRET_KEY=
S3_REGION=us-east-1
```

---

### 8.3 `backend/services/two_factor.py` — Buat baru

TOTP 2FA dengan library `pyotp`. Tambahkan ke `requirements.txt`:
```
pyotp>=2.9.0
qrcode>=7.4.2   # untuk generate QR code (opsional, bisa text-only)
```

```python
# backend/services/two_factor.py
import secrets
import pyotp
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from backend.models import User

class TwoFactorService:
    @staticmethod
    def generate_secret() -> str:
        return pyotp.random_base32()

    @staticmethod
    def get_totp_uri(user: User, secret: str) -> str:
        return pyotp.totp.TOTP(secret).provisioning_uri(
            name=user.email, issuer_name="CipherVault"
        )

    @staticmethod
    def verify_code(secret: str, code: str) -> bool:
        totp = pyotp.TOTP(secret)
        return totp.verify(code, valid_window=1)

    @staticmethod
    def generate_backup_codes(count: int = 8) -> list[str]:
        return [secrets.token_hex(4).upper() for _ in range(count)]

    @staticmethod
    def enable_2fa(db: Session, user: User, code: str) -> dict:
        if not user.totp_secret:
            raise HTTPException(400, "2FA not initialized")
        if not TwoFactorService.verify_code(user.totp_secret, code):
            raise HTTPException(400, "Invalid TOTP code")
        user.totp_enabled = True
        db.commit()
        return {"message": "2FA enabled successfully"}

    @staticmethod
    def disable_2fa(db: Session, user: User, code: str) -> dict:
        if not user.totp_enabled:
            raise HTTPException(400, "2FA not enabled")
        if not TwoFactorService.verify_code(user.totp_secret, code):
            raise HTTPException(400, "Invalid TOTP code")
        user.totp_enabled = False
        user.totp_secret = None
        db.commit()
        return {"message": "2FA disabled"}
```

**Update model `User` (backend/models/user.py):**
```python
totp_secret: Mapped[str | None] = mapped_column(String(64), nullable=True)
totp_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
```

**Tambahkan endpoints di `backend/routers/auth.py`:**
```python
@router.post("/2fa/setup")    # Return secret + QR URI
@router.post("/2fa/enable")   # Verify code, aktifkan
@router.post("/2fa/disable")  # Verify code, nonaktifkan
@router.post("/2fa/verify")   # Digunakan saat login jika 2FA aktif
```

**Update login flow di `auth_service.py`:**
```python
# Jika user.totp_enabled, login tidak langsung return token
# Return {"requires_2fa": True, "temp_token": ...} dulu
# Frontend kirim TOTP code ke /auth/2fa/verify → baru dapat full token
```

---

### 8.4 `backend/middleware/audit_log.py` — Buat baru

Append-only audit log dengan chain hash untuk tamper-evidence.

```python
# backend/middleware/audit_log.py
import hashlib
import json
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from backend.models import ActivityLog

class AuditLog:
    @staticmethod
    def _compute_chain_hash(prev_hash: str, entry: dict) -> str:
        payload = prev_hash + json.dumps(entry, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode()).hexdigest()

    @staticmethod
    def append(
        db: Session,
        user_id: int | None,
        action: str,
        details: str,
        file_id: int | None = None,
    ) -> ActivityLog:
        # Ambil hash dari log terakhir
        last = (
            db.query(ActivityLog)
            .order_by(ActivityLog.id.desc())
            .first()
        )
        prev_hash = last.chain_hash if (last and hasattr(last, "chain_hash") and last.chain_hash) else "genesis"

        entry = {
            "user_id": user_id,
            "action": action,
            "details": details,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        chain_hash = AuditLog._compute_chain_hash(prev_hash, entry)

        log = ActivityLog(
            user_id=user_id,
            file_id=file_id,
            action=action,
            details=details,
            chain_hash=chain_hash,
        )
        db.add(log)
        db.flush()
        return log

    @staticmethod
    def verify_chain(db: Session, limit: int = 1000) -> dict:
        """Verifikasi integritas chain hash dari awal."""
        logs = (
            db.query(ActivityLog)
            .order_by(ActivityLog.id.asc())
            .limit(limit)
            .all()
        )
        prev_hash = "genesis"
        for log in logs:
            if not hasattr(log, "chain_hash") or not log.chain_hash:
                continue
            entry = {
                "user_id": log.user_id,
                "action": log.action,
                "details": log.details,
                "timestamp": log.timestamp.isoformat() if log.timestamp else None,
            }
            expected = AuditLog._compute_chain_hash(prev_hash, entry)
            if expected != log.chain_hash:
                return {"valid": False, "tampered_at_log_id": log.id}
            prev_hash = log.chain_hash
        return {"valid": True, "logs_verified": len(logs)}
```

**Update model `ActivityLog` (backend/models/activity_log.py):**
```python
chain_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
```

**Tambahkan endpoint verify chain (admin only):**
```python
@router.get("/admin/audit/verify")
def verify_audit_chain(db=Depends(get_db), _=Depends(require_admin)):
    return AuditLog.verify_chain(db)
```

---

### 8.5 `scripts/multi_region_backup.sh` — Buat baru

```bash
#!/bin/bash
# multi_region_backup.sh — Backup CipherVault ke region/storage sekunder
# Dipanggil setelah backup.sh utama berhasil

set -euo pipefail

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
PRIMARY_BACKUP_DIR="${PRIMARY_BACKUP_DIR:-/opt/ciphervault-backups}"
SECONDARY_TARGET="${SECONDARY_TARGET:-}"   # rsync target, e.g. user@host:/backups/

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }

if [ -z "$SECONDARY_TARGET" ]; then
    log "SECONDARY_TARGET not set. Set env var to rsync destination. Exiting."
    exit 0
fi

LATEST=$(ls -t "$PRIMARY_BACKUP_DIR"/*.sql.gz 2>/dev/null | head -1)
if [ -z "$LATEST" ]; then
    log "No backup files found in $PRIMARY_BACKUP_DIR"
    exit 1
fi

log "Syncing $LATEST to secondary: $SECONDARY_TARGET"
rsync -az --checksum "$LATEST" "$SECONDARY_TARGET"
log "Sync complete. File: $(basename "$LATEST")"

# Retensi secondary: hapus file lama > 14 hari
if ssh "${SECONDARY_TARGET%%:*}" "find ${SECONDARY_TARGET#*:} -name '*.sql.gz' -mtime +14 -delete" 2>/dev/null; then
    log "Old secondary backups cleaned"
fi

log "Multi-region backup done: $TIMESTAMP"
```

---

### 8.6 `docs/DPA.md` — Buat baru

Data Processing Agreement template B2B. Buat di folder `docs/`:

```markdown
# Data Processing Agreement (DPA)
## CipherVault — Data Processor Agreement

**Version:** 1.0  
**Effective Date:** [DATE]  
**Between:** CipherVault ("Data Processor") and Customer ("Data Controller")

### 1. Definitions
...
### 2. Subject Matter and Duration
...
### 3. Nature and Purpose of Processing
Data processed: Encrypted files and associated metadata uploaded by Data Controller's users.
Processing purpose: Secure storage and retrieval of encrypted data.
...
### 4. Technical and Organizational Measures (TOMs)
- AES-256-CBC + UHC double encryption at rest
- PBKDF2 key derivation (100,000 iterations)
- TLS 1.3 in transit
- SHA-256 integrity verification on every download
- Activity logging with tamper-evident chain hashes
- Role-based access control (RBAC)
- Regular automated backups with 7-day retention
...
### 5. Sub-processors
...
### 6. Data Subject Rights
...
### 7. Data Breach Notification
...
### 8. Data Deletion
...
### 9. Governing Law
Hukum Republik Indonesia / UU PDP No. 27 Tahun 2022
...
```

---

### 8.7 `tests/test_load.py` — Buat baru (simulasi, bukan k6)

Karena k6/locust tidak bisa dijalankan dalam pytest, buat test yang mensimulasikan concurrent requests menggunakan `threading`:

```python
# tests/test_load.py
import threading
from uuid import uuid4
from fastapi.testclient import TestClient
from backend.main import app

def test_concurrent_uploads_do_not_crash():
    """10 concurrent uploads should all succeed."""
    results = []
    errors = []

    def do_upload(i):
        try:
            with TestClient(app) as client:
                username = f"load_{uuid4().hex[:8]}"
                client.post("/auth/register", json={
                    "username": username, "email": f"{username}@test.com", "password": "Passw0rd!"
                })
                login = client.post("/auth/login", json={"username": username, "password": "Passw0rd!"})
                token = login.json()["access_token"]
                res = client.post("/files/upload",
                    headers={"Authorization": f"Bearer {token}"},
                    files={"file": (f"load_{i}.txt", f"content {i}".encode(), "text/plain")}
                )
                results.append(res.status_code)
        except Exception as e:
            errors.append(str(e))

    threads = [threading.Thread(target=do_upload, args=(i,)) for i in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()

    assert len(errors) == 0, f"Errors: {errors}"
    assert all(s == 200 for s in results), f"Non-200 results: {results}"

def test_concurrent_downloads_do_not_corrupt():
    """Same file downloaded 5 times concurrently should produce identical bytes."""
    plaintext = b"Concurrent download integrity test"
    results = []

    with TestClient(app) as client:
        username = f"loaddown_{uuid4().hex[:8]}"
        client.post("/auth/register", json={
            "username": username, "email": f"{username}@test.com", "password": "Passw0rd!"
        })
        login = client.post("/auth/login", json={"username": username, "password": "Passw0rd!"})
        token = login.json()["access_token"]
        up = client.post("/files/upload",
            headers={"Authorization": f"Bearer {token}"},
            files={"file": ("test.txt", plaintext, "text/plain")}
        )
        file_id = up.json()["id"]

        def do_download():
            with TestClient(app) as c2:
                res = c2.get(f"/files/{file_id}/download",
                             headers={"Authorization": f"Bearer {token}"})
                results.append(res.content)

        threads = [threading.Thread(target=do_download) for _ in range(5)]
        for t in threads: t.start()
        for t in threads: t.join()

    assert all(r == plaintext for r in results), "Concurrent downloads produced different bytes!"
```

---

## FASE 9 — Launch & Compliance Final

**Target:** 93% → 100%

### 9.1 `docs/SECURITY.md` — Buat baru

```markdown
# Security Policy — CipherVault

## Supported Versions

| Version | Supported |
|---------|-----------|
| Latest (main) | ✅ |

## Reporting a Vulnerability

**DO NOT** open a public GitHub Issue for security vulnerabilities.

Email: security@[domain]  
Response SLA: 48 hours for critical, 7 days for high

Please include:
- Vulnerability description
- Steps to reproduce
- Potential impact
- Suggested fix (optional)

## Encryption Architecture

CipherVault uses defense-in-depth encryption:
1. UHC (Unimodular Hill Cipher mod 257) — inner layer
2. AES-256-CBC — outer layer
3. RSA-OAEP 2048-bit — session key wrapping
4. PBKDF2 (100,000 iterations, SHA-256) — user key derivation
5. SHA-256 integrity verification on every download

## Known Limitations

- Decryption occurs server-side (not true zero-knowledge client-side)
- Session keys are ephemeral but pass through server memory during decrypt
- An independent security audit has not been conducted (planned)

## Disclosure Policy

We follow a 90-day coordinated disclosure process.
```

---

### 9.2 `docs/RUNBOOK.md` — Buat baru

```markdown
# CipherVault Operational Runbook

## 1. Deployment

### Normal deploy (via GitHub Actions)
Push to `main` branch → CI runs tests → build Docker image → SSH deploy to VPS

### Emergency manual deploy
```bash
ssh user@43.156.234.238
cd /opt/ciphervault
git fetch origin main && git reset --hard origin/main
docker compose up -d --build
```

## 2. Rollback
```bash
git log --oneline -10   # temukan commit yang baik
git reset --hard <commit>
docker compose up -d --build
```

## 3. Health Checks
```bash
curl http://localhost:3000/health/ready   # {"status":"ok"}
docker ps --filter "name=ciphervault"
docker logs ciphervault-api --tail 50
```

## 4. Database Backup & Restore
```bash
# Backup manual
bash /opt/ciphervault/scripts/backup.sh

# Restore
docker exec -i ciphervault-db psql -U ciphervault ciphervault < backup.sql
```

## 5. Incident Response
### API Down
1. Check container: `docker ps`
2. Check logs: `docker logs ciphervault-api --tail 100`
3. Restart: `docker compose restart api`
4. If DB issue: `docker compose restart db api`

### Data Integrity Alert
1. Check integrity endpoint: `POST /files/{id}/verify`
2. Check audit chain: `GET /admin/audit/verify`
3. Do NOT delete suspected-corrupted file until investigated

### Security Incident
1. Immediately rotate `SECRET_KEY` in `.env`
2. `docker compose restart api` (invalidates all existing JWTs)
3. Notify users to re-login
4. Investigate `activity_logs` table for suspicious actions
5. Contact security@[domain]
```

---

### 9.3 `docs/GOLIVE_CHECKLIST.md` — Buat baru

```markdown
# Go-Live Checklist — CipherVault

## Infrastructure
- [ ] Domain DNS configured and propagated
- [ ] TLS certificate valid (A+ on SSL Labs)
- [ ] Caddy reverse proxy running (ports 80, 443)
- [ ] Health probe `/health/ready` returns 200
- [ ] PostgreSQL on persistent volume (not ephemeral)
- [ ] Backup script running daily via cron
- [ ] Multi-region backup configured
- [ ] Uptime monitoring active (Kuma on :3001)

## Security
- [ ] `SECRET_KEY` is random 64+ chars (not default)
- [ ] `POSTGRES_PASSWORD` changed from default
- [ ] Admin password not hardcoded (seeder uses random password logged to file)
- [ ] Rate limiting enabled (`RATE_LIMIT_ENABLED=true`)
- [ ] Security headers present (CSP, HSTS, X-Frame-Options)
- [ ] 2FA available for admin accounts
- [ ] Audit log chain hash verified
- [ ] `DEBUG=false` in production `.env`

## Application
- [ ] All 162+ tests passing on production code
- [ ] Seeder creates admin + user accounts (check SEED_CREDENTIALS_FILE)
- [ ] Upload/download roundtrip tested manually
- [ ] Share flow tested manually
- [ ] Billing plans seeded (Free/Pro/Enterprise)
- [ ] Midtrans Sandbox → Production keys switched

## Frontend
- [ ] Landing page accessible at root domain
- [ ] Login page works (register + login + JWT)
- [ ] Dashboard loads correctly
- [ ] Admin panel accessible for admin role
- [ ] Dark/light theme toggle works
- [ ] Language switcher (ID/EN) works
- [ ] No console errors in Chrome DevTools

## Compliance
- [ ] Privacy Policy live at /privacy.html
- [ ] Terms of Service live at /terms.html
- [ ] SLA live at /sla.html
- [ ] Breach notification procedure at /breach.html
- [ ] DPA available for download at /docs/DPA.md
- [ ] SECURITY.md published
- [ ] Support contact reachable

## Performance
- [ ] API response time < 500ms for GET /files
- [ ] Upload 1MB file < 10s (includes double encryption)
- [ ] Concurrent upload test passed (test_load.py)
```

---

### 9.4 Update `frontend/terms.html` dan `frontend/privacy.html`

Tambahkan klausul subscription/billing ke Terms dan Privacy. Cari bagian yang relevan dan tambahkan section:

**Di `terms.html`:**
```html
<!-- Tambahkan section baru sebelum footer -->
<section>
  <h2>Subscription and Billing</h2>
  <p>CipherVault offers Free and paid subscription plans...</p>
  <h3>Payment</h3>
  <p>Payments processed via Midtrans (for Indonesian customers)...</p>
  <h3>Refund Policy</h3>
  <p>Refund requests within 7 days of charge...</p>
  <h3>Auto-Renewal</h3>
  <p>Paid subscriptions auto-renew at the end of each billing period...</p>
  <h3>Cancellation</h3>
  <p>You may cancel your subscription at any time...</p>
</section>
```

**Di `privacy.html`:**
```html
<!-- Tambahkan section payment data -->
<section>
  <h2>Payment Information</h2>
  <p>Payment data is processed by Midtrans and not stored on CipherVault servers...</p>
</section>
```

---

## Urutan Eksekusi yang Disarankan

Kerjakan dalam urutan ini untuk meminimalkan dependency dan konflik:

```
1. Fase 8.1 — .github/workflows/ci.yml          (independen, tidak ada dependency)
2. Fase 8.2 — s3_backend.py + config update      (independen)
3. Fase 8.5 — scripts/multi_region_backup.sh     (independen)
4. Fase 9.1 — docs/SECURITY.md                   (independen, pure docs)
5. Fase 9.3 — docs/GOLIVE_CHECKLIST.md           (independen, pure docs)
6. Fase 8.6 — docs/DPA.md                        (independen, pure docs)
7. Fase 9.2 — docs/RUNBOOK.md                    (independen, pure docs)
8. Fase 7.1 — analytics_service.py               (perlu hook ke auth + upload service)
9. Fase 7.2 — dunning_service.py                 (perlu billing models yang sudah ada)
10. Fase 8.3 — two_factor.py + model update      (perlu update User model)
11. Fase 8.4 — audit_log.py + model update       (perlu update ActivityLog model)
12. Fase 7.7 — tests/test_dunning.py             (perlu dunning_service selesai dulu)
13. Fase 8.7 — tests/test_load.py                (independen)
14. Fase 7.3 — frontend/landing.html             (independen frontend)
15. Fase 7.4 — frontend/js/landing.js            (perlu landing.html)
16. Fase 7.5 — frontend/support.html             (independen frontend)
17. Fase 7.8 — update admin.js analytics tab     (perlu analytics_service endpoint)
18. Fase 7.6 — tambah i18n keys baru             (lakukan setelah semua html selesai)
19. Fase 9.4 — update terms.html + privacy.html  (independen)
```

---

## Setelah Selesai Tiap Kelompok — Verifikasi

```bash
# 1. Jalankan semua test
.venv/bin/python -m pytest tests/ -q --tb=short

# 2. Target test count setelah semua fase selesai: 180+

# 3. Rebuild container dan test manual
docker compose up --build -d api
curl http://localhost:3000/health/ready

# 4. Push ke remote
git add -A
git commit -m "feat(phase-X): description"
git fetch origin && git rebase origin/main
git push origin main && git push github main
```

---

## Environment Variables yang Perlu Ditambahkan ke `.env`

```env
# Fase 8.2 — S3 Storage
STORAGE_BACKEND=local        # ubah ke "s3" jika pakai MinIO/S3
S3_BUCKET=ciphervault
S3_ENDPOINT_URL=             # kosong = AWS; isi untuk MinIO
S3_ACCESS_KEY=
S3_SECRET_KEY=
S3_REGION=us-east-1

# Fase 8.3 — 2FA (tidak ada env baru, 2FA pakai secret per-user di DB)

# GitHub CI — tambahkan sebagai GitHub Secrets/Variables:
# SSH_KEY     = private key untuk deploy ke VPS
# SSH_HOST    = 43.156.234.238
# SSH_USER    = dwijonarko
# PROJECT_PATH = /opt/ciphervault
```

---

## Catatan Penting

1. **Jangan ubah** logika crypto (`backend/crypto/`) — roundtrip enkripsi sudah teruji
2. **Jangan ubah** `backend/database.py` kecuali menambahkan model baru
3. **Selalu jalankan test** setelah setiap perubahan yang menyentuh service/model
4. **Byte strings** di test harus ASCII only — jangan pakai karakter Unicode/em-dash dalam `b"..."` literal
5. **Tailwind CDN**: halaman baru harus load dari `https://cdn.tailwindcss.com` (sudah di-whitelist CSP)
6. **Model update**: setiap update model (tambah kolom) perlu `init_db()` dipanggil — ini sudah dihandle di lifespan `main.py` via `init_db()` yang memakai `create_all(checkfirst=True)`
7. **Admin token di test**: role `admin` dicek dari DB, bukan dari JWT — cukup update `user.role` di DB langsung, tidak perlu re-login
8. **docker-compose.yml**: jangan ubah port mapping yang sudah ada — port 80/443 dipakai service lain di environment ini
