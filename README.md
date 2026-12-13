# Dr.Derma / DermaVision AI (v2.0)

Dr.Derma AI is an AI-assisted biomonitoring platform for comprehensive facial skin and scalp biomarker analysis, routine generation, clinical reports, and intelligent conversational dermatology support.

The project has been refactored into a decoupled **Frontend (React + TypeScript + Vite + Tailwind CSS)** and **Backend (Python + FastAPI + SQLite + SQLAlchemy)** architecture while preserving 100% of existing functionality, OpenCV & MediaPipe algorithms, recommendation logic, offline chatbot knowledge base, and styling identity.

---

## 🎨 Visual Identity & Theme
- **Soft Mint Background**: `#d8f3f6`
- **Soft Lavender Background**: `#e2e5fc`
- **Primary Accent Gradient**: `#0294a5` to `#7d7bf2`
- **Typography & UI**: Glassmorphic frosted cards, compact rounded pills, and Outfit typography.

---

## 🏗️ Architecture Overview

```
dermavision-ai/
├── backend/                    # Decoupled Python FastAPI Backend
│   ├── app/
│   │   ├── main.py             # FastAPI App, CORS, static uploads mount & router imports
│   │   ├── config.py           # Database URL, JWT secrets, Groq configuration
│   │   ├── database.py         # SQLAlchemy engine with SQLite foreign key enforcement
│   │   ├── models/             # User, Scan, SkinAnalysis, HairAnalysis, Recommendation, Feedback
│   │   ├── ml/                 # Pluggable ML integration layer (labels, preprocessing, loader, predictors)
│   │   ├── schemas/            # Pydantic v2 validation models
│   │   ├── services/
│   │   │   ├── ai_service.py   # OpenCV + MediaPipe face mesh, heatmaps & biomarker detection
│   │   │   ├── auth_service.py # Bcrypt password hashing & JWT authentication
│   │   │   ├── storage_service.py # Disk image storage (uploads/scans/, uploads/heatmaps/)
│   │   │   ├── recommendation_service.py # Rule-based personalized care & routines
│   │   │   ├── chatbot_service.py # Groq Cloud LLM + DuckDuckGo search + Offline KB
│   │   │   └── report_service.py # Printable HTML clinical report & CSV export
│   │   └── routers/            # /auth, /users, /scans, /recommendations, /chatbot, /reports, /admin
│   ├── uploads/                # Static image storage for uploads and overlays
│   ├── test_suite.py           # Automated 11-test end-to-end integration test
│   └── run.py                  # Standalone backend launcher
├── frontend/                   # Modern React + TypeScript + Vite Frontend
│   ├── src/
│   │   ├── api.ts              # Centralized typed REST client
│   │   ├── types.ts            # Frontend TypeScript definitions
│   │   ├── i18n.ts             # 11-language internationalization
│   │   ├── context/AuthContext.tsx # User session, active scan & tab state
│   │   ├── components/         # Navbar, Sidebar, ChatbotDrawer
│   │   └── views/              # Auth, Dashboard, NewScan (5-angle camera), Analysis,
│   │                           # Recommendations, Routine, Progress (Before/After), Reports, Admin
│   ├── dist/                   # Production build output
│   └── package.json            # Vite, React 18, Tailwind CSS, Lucide icons
├── backup_original/            # Full pre-migration backup of the original implementation
├── run_backend.bat             # 1-click backend start script
├── run_frontend.bat            # 1-click frontend start script
├── run_all.bat                 # 1-click concurrent launcher
└── MIGRATION_CHECKLIST.md      # Feature inventory and migration verification status
```

---

## 🚀 Fresh Machine Setup & Running the Application

> **Database Initialization Note:** No pre-populated database or private patient data is packaged in release archives. On first backend startup, SQLAlchemy automatically creates a fresh `dermavision.db` schema in the project root (`Base.metadata.create_all(bind=engine)`), and `backend/uploads/` directories are created automatically. New users can register directly via the Sign Up screen or `POST /api/auth/register`.

### 1. Install Dependencies & Environment (First-Time Setup)
```powershell
# Python virtual environment & mandatory backend packages (Python 3.11+ recommended)
python -m venv venv
.\venv\Scripts\activate
pip install -r backend\requirements.txt

# Optional ML/CV runtimes (only if using trained .onnx weights or MediaPipe 468-pt mesh):
# pip install onnxruntime>=1.17.0 mediapipe>=0.10.8

# Copy environment template and set a persistent JWT_SECRET_KEY
copy .env.example .env
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(48))"

# Frontend packages (Requires Node.js 18+ LTS)
cd frontend
npm install
cd ..
```

> **Environment Variables (`.env`):**
> - `JWT_SECRET_KEY`: Set a random 32+ character secret so user sessions persist across backend restarts. (If omitted, an ephemeral runtime key is generated per start.)
> - `CORS_ORIGINS`: Comma-separated allowed origins (defaults to `http://localhost:5173,http://127.0.0.1:5173`).
> - `GROQ_API_KEY` / `GROQ_MODEL`: Optional cloud LLM credentials (`llama-3.3-70b-versatile`). If unset or unreachable, the chatbot seamlessly uses the built-in offline dermatology knowledge base.

### 2. Start Services

### Option A: One-Click Launch (Recommended)
Double-click `run_all.bat` (or run it in PowerShell):
```powershell
.\run_all.bat
```
This automatically starts the FastAPI backend, starts the Vite development server, and opens `http://localhost:5173` in your default browser.

---

### Option B: Running Services Separately

#### 1. Start Backend (FastAPI)
```powershell
.\run_backend.bat
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive Swagger Documentation: `http://127.0.0.1:8000/docs`

#### 2. Start Frontend (React + Vite)
```powershell
.\run_frontend.bat
```
- Web Application: `http://localhost:5173`

---

## 🧪 Running the Test Suite
The backend includes a comprehensive 11-step end-to-end integration test suite verifying health checks, user registration, JWT authentication, profile updates, mock scans, actual OpenCV image processing with heatmap generation, recommendations, routine scheduling, chatbot fallback, clinical HTML reports, CSV export, and admin telemetry:

```powershell
Push-Location backend
$env:PYTHONPATH = "."
..\venv\Scripts\python.exe test_suite.py
Pop-Location
```

---

## 🔒 Security & Architecture Enhancements
1. **Separation of Concerns**: UI rendering is completely separated from machine learning inference, computer vision processing, and database persistence.
2. **Eliminated Database Bloating & Upload Guardrails**: Uploaded images are validated (JPEG/PNG/WEBP, 64–6000 px, max 10 MB) before disk storage in `backend/uploads/`, with automatic cleanup on analysis failures.
3. **Cryptographic Security & RBAC**: Passwords are hashed with `bcrypt` (backward compatible with legacy hashes). API endpoints enforce JWT Bearer auth and server-side RBAC (`get_current_admin` on `/api/admin/*`). Public registration never grants admin privileges, and password reset tokens expire in 30 minutes without being returned in public responses.
4. **Resilient AI Chatbot & Honest ML Provenance**: The chatbot queries Groq Cloud LLMs (`llama-3.3-70b-versatile`) with automatic offline fallback. Scan details and clinical reports explicitly distinguish trained ONNX/PyTorch weights from the heuristic OpenCV baseline.
5. **Original Code Preserved**: The original Streamlit implementation is preserved untouched in `backup_original/`.

---

## 🛠️ Troubleshooting (Windows)
- **`'npm' is not recognized`:** Install Node.js LTS from https://nodejs.org/ and reopen your terminal, or launch via `run_frontend.bat` (which auto-detects Node.js installations).
- **`MediaPipe FaceMesh not available; using geometric fallback.`:** Expected when `mediapipe` is omitted or incompatible with a local wheel; skin analysis continues cleanly using geometric OpenCV zone segmentation.
- **`JWT_SECRET_KEY not configured` warning:** Generate and paste a persistent `JWT_SECRET_KEY` into `.env` so tokens remain valid across server restarts.
- **No trained `.onnx` weights loaded:** By default `backend/app/ml/models/` contains no weights and runs the non-diagnostic heuristic OpenCV baseline. See `ML_MODEL_INTEGRATION_GUIDE.md` to add trained models.
