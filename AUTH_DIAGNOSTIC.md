# Dr.Derma AI – Authentication & Login Diagnostic Report

**Diagnostic Date:** 2026-11-28  
**Mode:** READ-ONLY Diagnostic (No code or database modifications applied)  
**Status:** Root Cause Identified  

---

## Executive Summary

The login failure ("Invalid email or password" / "Incorrect username/email or password") after migrating Dr.Derma AI to React + FastAPI is caused by a **Database Disconnection (Database Split)**.

When the FastAPI application initializes, it defaults its SQLite connection to `backend/dermavision.db` instead of the original 13 MB database located at the project root `dermavision.db` (which is also mirrored in `backup_original/dermavision.db`). As a result:
1. The active FastAPI backend is reading from an isolated, newly initialized SQLite file that **does not contain the original registered user accounts**.
2. Any login attempt with an original registered email returns HTTP 401 because that email does not exist in the active database.
3. Password verification logic in `backend/app/services/auth_service.py` **is already backward-compatible** with legacy 64-character SHA-256 salted hashes, but it cannot verify users who are missing from the active database.

---

## Task 1: Database Connection Audit

| Attribute | Original Database (Streamlit) | Active Backend Database (FastAPI) | Original Backup Database |
| :--- | :--- | :--- | :--- |
| **Relative Path** | `dermavision.db` | `backend/dermavision.db` | `backup_original/dermavision.db` |
| **Absolute Path** | `c:\Users\Asus\.gemini\antigravity\scratch\dermavision-ai\dermavision.db` | `c:\Users\Asus\.gemini\antigravity\scratch\dermavision-ai\backend\dermavision.db` | `c:\Users\Asus\.gemini\antigravity\scratch\dermavision-ai\backup_original\dermavision.db` |
| **File Size** | **13,000,704 bytes (~13 MB)** | **114,688 bytes (~114 KB)** | **13,000,704 bytes (~13 MB)** |
| **Total Users** | **6 registered users** | **4 users (seeded admin + test users)** | **6 registered users** |
| **Total Scans / Records**| Contains full scan history | Only test scan records | Contains full scan history |

### Configuration Inspection (`backend/app/config.py`)
Lines 11–13 of `backend/app/config.py` define:
```python
BACKEND_DIR = Path(__file__).resolve().parent.parent  # Resolves to ...\dermavision-ai\backend
DB_PATH = BACKEND_DIR / "dermavision.db"             # Resolves to ...\backend\dermavision.db
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")
```
Because `DATABASE_URL` was not explicitly set as an environment variable pointing to the root database, FastAPI initialized a new SQLite database inside `backend/` and ran `Base.metadata.create_all()`.

---

## Task 2: User Record Verification

### 1. Original Database (`dermavision.db` / `backup_original/dermavision.db`)
- **Table Exists:** Yes (`users`)
- **User Count:** 6 users
- **Schema Format:** `(id, username, email, password, role, patient_id, created_at)`
- **Sanitized User Listing (No Passwords or Hashes Exposed):**
  1. ID 1: Username: `sarthak tambat` | Email: `sarthak.tambat_siot23@comp.sce.edu.in` | Patient ID: `DRM-976F2ABC` | Reg Date: 2026-06-27
  2. ID 2: Username: `rudra pawar` | Email: `rudrapawar1451@gmail.com` | Patient ID: `DRM-A7562BB8` | Reg Date: 2026-06-27
  3. ID 3: Username: `saksham joshi` | Email: `purvirakesh85@gmail.com` | Patient ID: `DRM-1193F1DE` | Reg Date: 2026-06-28
  4. ID 4: Username: `onkar vishwasrao` | Email: `onkarvishwasrao1@gmail.com` | Patient ID: `DRM-B2E3CDA9` | Reg Date: 2026-06-28
  5. ID 5: Username: `ishwari joshi` | Email: `ishwarijoshi2809@gmail.com` | Patient ID: `DRM-4021D93C` | Reg Date: 2026-07-01
  6. ID 6: Username: `sanskar tatkare` | Email: `sanskar73@gmail.com` | Patient ID: `DRM-C00EF26D` | Reg Date: 2026-07-06

*All original accounts possess valid `DRM-XXXXXXXX` patient IDs and valid email addresses.*

### 2. Active FastAPI Database (`backend/dermavision.db`)
- **Table Exists:** Yes (`users`)
- **User Count:** 4 users
- **Sanitized User Listing:**
  1. ID 1: Username: `admin` | Email: `admin@drderma.ai` (seeded by `init_db`)
  2. ID 2: Username: `testuser_42efb7` | Email: `testuser_42efb7@example.com` (integration test artifact)
  3. ID 3: Username: `testuser_a63d5f` | Email: `testuser_a63d5f@example.com` (integration test artifact)
  4. ID 4: Username: `example` | Email: `sarthak.tambat_siot23@comp.sce.edu.in` (test registration artifact created during test suite execution)

**Critical Finding:** The original users (`rudrapawar1451@gmail.com`, `purvirakesh85@gmail.com`, `onkarvishwasrao1@gmail.com`, `ishwarijoshi2809@gmail.com`, `sanskar73@gmail.com`) **do not exist** in `backend/dermavision.db`.

---

## Task 3: Password Compatibility Audit

### Hash Format Comparison
1. **Original Algorithm (Streamlit):**
   - Implemented via: `hashlib.sha256((password + "dermavision_salt_123").encode('utf-8')).hexdigest()`
   - Hash Output: 64-character hexadecimal digest.
   - Status in original database: All 6 original users have 64-character hashes.
2. **New Algorithm (FastAPI):**
   - Implemented via: `passlib.context.CryptContext(schemes=["bcrypt"], deprecated="auto")`
   - Hash Output: 60-character bcrypt hash starting with `$2b$`.

### Verification Logic in `backend/app/services/auth_service.py`
```python
def verify_password(plain_password: str, hashed_password: str) -> bool:
    if len(hashed_password) == 64 and not hashed_password.startswith("$2"):
        salt = "dermavision_salt_123"
        legacy_hash = hashlib.sha256((plain_password + salt).encode('utf-8')).hexdigest()
        return legacy_hash == hashed_password
    return pwd_context.verify(plain_password, hashed_password)
```

### Compatibility Assessment
- **Dual-Verification Support:** The verification function **is fully compatible** with the original Streamlit passwords. It detects 64-char SHA-256 hashes and uses the identical salt (`dermavision_salt_123`).
- **Caveat Regarding `sarthak.tambat_siot23@comp.sce.edu.in` in `backend_db`:** In `backend/dermavision.db`, ID 4 has username `example` and was registered with a newly generated bcrypt hash during automated testing. If attempting to log in to `backend_db` using the original Streamlit password for that email, bcrypt verification fails. In contrast, in the original `dermavision.db`, ID 1 has the original SHA-256 hash intact.

---

## Task 4: Login API & Frontend Inspection

### 1. Frontend Request Flow
- **Component:** `frontend/src/views/AuthView.tsx`
  - Captures `username` (which the UI labels "Username or Email") and `password`.
  - Calls `api.login({ username_or_email: username, password })`.
- **API Client:** `frontend/src/api.ts`
  - `POST /api/auth/login` with body `{ username_or_email: string, password: string }`.

### 2. Backend Handler Flow
- **Router:** `backend/app/routers/auth.py`
  - Accepts schema `UserLogin` with fields `username_or_email: str` and `password: str`.
  - Database lookup:
    ```python
    user = db.query(User).filter(
        (User.username == login_in.username_or_email) | (User.email == login_in.username_or_email)
    ).first()
    ```
  - If user is not found: Raises `HTTPException(status_code=401, detail="Incorrect username/email or password")`.
  - If password does not match: Raises `HTTPException(status_code=401, detail="Incorrect username/email or password")`.

### 3. Conclusion on Payload & API Mapping
- Frontend and backend payload schemas match.
- The endpoint supports logging in with either the exact `username` or the `email`.
- The error message received by the user ("Invalid email or password" / "Incorrect username/email or password") occurs at the user query stage because the user is not found in `backend/dermavision.db`.

---

## Task 5: Root Cause & Recommended Safe Repair

### Exact Root Cause
1. **Database Path Mismatch:** FastAPI's `config.py` computes `DB_PATH = BACKEND_DIR / "dermavision.db"`. The server connects to `c:\Users\Asus\.gemini\antigravity\scratch\dermavision-ai\backend\dermavision.db`.
2. **Missing Original Records:** The original database containing all 6 users, clinical scan history, recommendations, and patient records is located at `c:\Users\Asus\.gemini\antigravity\scratch\dermavision-ai\dermavision.db` (13 MB).
3. **Lookup Failure:** When an original registered user attempts to log in, FastAPI queries the empty/test `backend/dermavision.db`. Since the record does not exist, the API returns HTTP 401.

---

## Recommended Safe Repair Plan

> **Note:** Per instructions, no changes have been applied. The following options are presented for user review and approval.

### Option A (Recommended): Point FastAPI to the Unified Original Database
Update `backend/app/config.py` or set an environment variable `DATABASE_URL` so that FastAPI connects directly to the root `dermavision.db`.
- **Action:**
  Change `backend/app/config.py`:
  ```python
  # Point to project root database where original 13 MB data and users reside
  ROOT_DIR = Path(__file__).resolve().parent.parent.parent
  DB_PATH = ROOT_DIR / "dermavision.db"
  DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")
  ```
- **Benefits:**
  - Preserves all original 6 registered user accounts, historical scans, and patient IDs.
  - Zero data loss.
  - No database migration or record copying needed.
  - Legacy SHA-256 passwords authenticate immediately via the existing backward-compatible `verify_password` function.

### Option B: Synchronize/Copy Original Database to `backend/dermavision.db`
If the architectural goal is to keep all backend assets strictly inside the `backend/` directory:
- Safely back up the current `backend/dermavision.db`.
- Copy the original 13 MB `dermavision.db` (or `backup_original/dermavision.db`) into `backend/dermavision.db`.
- Verify file integrity, schema consistency, and user records.

---

## Approval Request
Please review the diagnostic report above. Once you confirm whether you prefer **Option A** or **Option B**, the repair can proceed safely without risking any user or scan data.
