<div align="center"> <img src="assets/logo.png" alt="CivicConnect AI Logo" width="96" /> <h1>CivicConnect AI</h1> <p><strong>Smart Civic Intelligence & Issue Resolution Platform</strong></p> <p> <strong>Hackathon:</strong> MLH HACKDAYS 3.0 — VERSION BETA &nbsp;|&nbsp; <strong>Problem Statement:</strong> 04 — CivicConnect </p> </div>

---

## 1. Project Introduction

**CivicConnect AI** is a production-oriented civic technology platform built with **Python, Streamlit, SQLAlchemy, Pandas, Plotly, and the official Google Gemini API (`google-genai`)**. It connects citizens and municipal authorities through structured complaint intake, real-time Gemini AI triage, transparent status tracking, audit logging, and data-driven operational analytics.

---

## 2. Judge & Evaluator Testing Guide

> **Security Note:** Real API keys are stored privately in **Streamlit Cloud Secrets** / local `.env` and are never committed to GitHub.

### A. Testing the Live Deployed App (Recommended)

1. **Citizen Portal Workflow:**
   * Open the deployed Streamlit app URL.
   * Go to the **Create Account** tab and register a new citizen account (password requires 8+ characters with uppercase, lowercase, and a number).
   * Sign in → navigate to **📝 Report an Issue**.
   * Submit a sample complaint (e.g., *"Broken streetlight near MG Road intersection causing night safety hazard"*, Location: *"MG Road, Indore"*, optional Lat/Long: `22.7196`, `75.8577`, optional photo).
   * Verify the generated **`CC-XXXXXXXXXX` Tracking ID** and live **Gemini AI Triage** (Suggested Category, Priority, Summary, Department, Reasoning, and Safety Flag).
   * Open **📋 My Reports** to view status history and download the individual **PDF Complaint Report**, and **🗺️ Civic Map** to view plotted coordinates.
2. **Administrator Portal Workflow:**
   * Sign in using the configured **Admin Email** (`riteshh.107@gmail.com` or the `ADMIN_EMAIL` configured in Secrets) and the **Admin Password** set in Streamlit Secrets / `.env`.
   * Open **⚙️ Operations Center**:
     * Filter complaints by status, category, priority, or tracking ID.
     * Inspect uploaded photo evidence and Gemini AI recommendations.
     * Approve or modify **Priority**, assign a **Department**, update **Status**, and add an official note (automatically logged in `audit_logs` and sent to the citizen's **🔔 Notifications**).
     * Click **Generate AI Briefing** to test Gemini's executive summary generated strictly from live database records.
     * Manage dynamic issue categories and export **CSV, Excel (`.xlsx`), and PDF** reports.
   * Open **📊 Analytics** to inspect measured Pandas/Plotly trends, recurring location hotspots, and resolution-time KPIs.

### B. Secrets Configuration (`.env` / Streamlit Cloud Secrets)

To run locally or on your own Streamlit Cloud instance, add these secrets (never commit real keys to GitHub):

```toml
GEMINI_API_KEY = "AQ.Ab8RN6LmsUByK0AIfhQUs8eY65e23Ll3uiAbvMAe0C1FmkqnPQ"
GEMINI_MODEL = "gemini-2.5-flash"

ADMIN_NAME = "Ritesh Kumar Singh"
ADMIN_EMAIL = "riteshh.107@gmail.com"
ADMIN_PASSWORD = "YourStrongAdminPassword123"

# Optional: omit to use built-in Python SQLite (civicconnect.db) automatically
# DATABASE_URL = "postgresql://user:password@host:5432/dbname"
```

---

## 3. Real-World Problem

Citizens and municipal departments face four recurring bottlenecks:

* **Fragmented Reporting:** No unified portal for potholes, garbage overflow, water leaks, streetlight failures, or drainage issues.
* **Manual Triage Overhead:** Staff manually read free-text complaints to guess category, urgency, and routing.
* **Zero Visibility:** Citizens lack tracking IDs, status timelines, and official administrative responses.
* **Blind Spots:** Authorities lack measured resolution-time metrics and recurring hotspot detection.

## 4. Proposed Solution

CivicConnect AI establishes a dual-portal, human-in-the-loop workflow:

1. **Structured Citizen Intake:** Validates text, coordinates, and photo evidence (`Pillow`, 5 MB max, metadata stripped) and assigns a unique `CC-XXXXXXXXXX` tracking ID.
2. **Real Gemini AI Triage:** Uses `google-genai` (`gemini-2.5-flash`) with strict JSON schema validation to suggest category, priority, summary, department, reasoning, and safety flags.
3. **Human-in-the-Loop Operations:** Administrators retain final authority to approve/modify priorities, update statuses, log audit trails, and trigger citizen notifications.
4. **Measured Civic Intelligence:** Pandas + Plotly analytics separate verified database statistics from advisory Gemini executive briefings.

---

## 5. Key Features

* **Citizen Portal:** Bcrypt registration/login, profile & password management, complaint submission with photo upload & GPS coordinates, `CC-XXXXXXXXXX` tracking, status history, notifications, and individual PDF/CSV downloads.
* **Gemini AI Engine:** Structured 8-field JSON classification, prompt-injection defense, fenced-JSON/rate-limit fallback, and live-DB executive briefings.
* **Administrator Operations Center:** Server-side RBAC, search & multi-filter explorer, photo evidence viewer, priority/status/department updates, audit history, dynamic category management, and CSV/Excel/PDF exports.
* **Data Science & Analytics:** Status, priority, and category distributions, daily & monthly trends, top complaint locations, recurring hotspot identification, and mean/median resolution hours.

---

## 6. Architecture Diagram

```text
+-------------------------------------------------------------------+
|                     Streamlit UI Layer (ui/)                      |
|   styles.py (Dark Navy/Neon Glass) | components.py | charts.py    |
+---------------------------------+---------------------------------+
                                  |
+---------------------------------v---------------------------------+
|                      Modular Views (views/)                       |
|  dashboard | report_issue | my_reports | map_view | profile       |
|  operations (Admin) | analytics (Admin) | about                   |
+---------------------------------+---------------------------------+
                                  |
+---------------------------------v---------------------------------+
|                    Service Layer (services/)                      |
|  ai_service (google-genai) | issue_service | analytics_service    |
|  notification_service      | export_service (CSV/XLSX/PDF)        |
+---------------------------------+---------------------------------+
                                  |
+---------------------------------v---------------------------------+
|               Data & Security Layer (database.py)                 |
|   SQLAlchemy ORM (SQLite built-in / PostgreSQL) | bcrypt RBAC     |
+-------------------------------------------------------------------+
```

---

## 7. Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Frontend | Streamlit | Multi-view SaaS web interface with custom glassmorphism CSS |
| AI Engine | Google Gemini API (`google-genai`) | Complaint classification & executive briefings |
| Backend / ORM | Python 3.11+, SQLAlchemy 2.0 | Business logic, transactions, and ORM models |
| Database | SQLite (built-in) / PostgreSQL | Persistent storage with automatic SQLite fallback |
| Data Science | Pandas, Plotly | Measured civic analytics & interactive visualizations |
| Security | bcrypt (12 rounds), python-dotenv | Password hashing, session timeout, server-side RBAC |
| Exports & Media | ReportLab, OpenPyXL, Pillow | PDF receipts/reports, styled Excel workbooks, image validation |
| Testing | Pytest | Automated unit, AI, and RBAC permission tests |

---

## 8. Database Design

* **`users`**: `id`, `name`, `email`, `password_hash`, `role` (`citizen` / `admin`), `is_active`, `created_at`
* **`issue_categories`**: `id`, `name`, `is_active`, `created_at`
* **`issues`**: `id`, `tracking_id`, `reporter_id`, `title`, `description`, `category`, `location`, `latitude`, `longitude`, `image_path`, `status`, `priority`, `ai_summary`, `ai_analysis`, `ai_suggested_department`, `ai_confidence`, `assigned_department`, `admin_note`, `created_at`, `updated_at`, `resolved_at`
* **`audit_logs`**: `id`, `issue_id`, `actor_id`, `action`, `old_value`, `new_value`, `note`, `created_at`
* **`notifications`**: `id`, `user_id`, `issue_id`, `title`, `message`, `notification_type`, `is_read`, `created_at`

---

## 9. Gemini API Integration

* Uses Google's official `google-genai` SDK (`from google import genai`).
* Model is configurable via `GEMINI_MODEL` (default: `gemini-2.5-flash`).
* Treats citizen descriptions as untrusted data with explicit prompt-injection safeguards.
* Validates every JSON field (`category`, `priority`, `summary`, `suggested_department`, `confidence`, `reasoning`, `safety_flag`, `safety_reason`) and gracefully handles missing keys, rate limits, empty responses, or malformed JSON via `AIServiceError`.

---

## 10. Local Installation (Windows PowerShell)

```powershell
# 1. Clone the repository
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd CivicConnectAI

# 2. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
Copy-Item .env.example .env
# Edit .env with your GEMINI_API_KEY, ADMIN_EMAIL, and ADMIN_PASSWORD

# 5. Run the application
streamlit run app.py
```

---

## 11. Running Automated Tests

```bash
python -m pytest -v
```

**Verified Test Suite (22/22 Passing):**

* `tests/test_security.py`: Bcrypt hashing, email/password validation, `CC-` tracking ID format, filename sanitization.
* `tests/test_auth.py`: Citizen registration, duplicate email rejection, login, profile updates, password changes.
* `tests/test_ai.py`: Structured JSON parsing, fenced JSON handling, invalid/empty response rejection, executive briefings.
* `tests/test_issues.py`: Complaint creation, tracking lookup, admin status/priority updates, audit logs, Pandas analytics, CSV/Excel/PDF exports.
* `tests/test_permissions.py`: Server-side RBAC blocking citizens from modifying issue status, priority, or categories.

---

## 12. Future Improvements

* Cloud object storage (AWS S3 / Google Cloud Storage) for multi-container photo persistence.
* Vector-based duplicate complaint clustering for same-street reports.
* Multilingual citizen intake and automated regional language translation.

---

## 13. Resume-Ready Project Description

**CivicConnect AI — Smart Civic Intelligence & Issue Resolution Platform** *(Python, Streamlit, SQLAlchemy, Google Gemini API, Pandas, Plotly)*

* Architected a modular civic issue reporting and municipal operations platform featuring 12-round bcrypt authentication, server-side RBAC, audit logging, and real-time notifications.
* Integrated Google's `google-genai` SDK (`gemini-2.5-flash`) with strict 8-field JSON validation, prompt-injection safeguards, and fault-tolerant fallbacks to triage complaints and synthesize live-database executive briefings.
* Engineered a Pandas and Plotly analytics pipeline tracking resolution times, departmental workloads, and recurring hotspots, paired with CSV, styled Excel, and ReportLab PDF exports (verified by 22 Pytest tests).