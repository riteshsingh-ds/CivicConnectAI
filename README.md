# CivicConnect AI

### Smart Civic Intelligence & Issue Resolution Platform
**Hackathon:** MLH HACKDAYS 3.0 — VERSION BETA  
**Problem Statement:** 04 — CivicConnect, Smart Civic Issue Reporting System  

CivicConnect AI is a production-oriented civic technology platform built with Python, Streamlit, SQLAlchemy, Pandas, Plotly, and the official Google Gemini API (`google-genai`). It bridges citizens and municipal authorities through intelligent complaint reporting, AI-assisted classification and executive briefings, transparent status tracking, and data-driven analytics.

---

## 1. Real-World Problem

Citizens and municipal authorities face recurring operational bottlenecks when managing civic infrastructure issues:
- **Fragmented Reporting:** Citizens lack a unified, transparent portal to report potholes, garbage overflow, water leaks, streetlight failures, and drainage hazards.
- **Manual Triage Overhead:** Municipal staff manually read, categorize, and route incoming complaints, delaying urgent public-safety responses.
- **Zero Transparency:** Citizens rarely receive tracking IDs, official updates, or downloadable complaint records.
- **Lack of Operational Intelligence:** Authorities lack real-time hotspot detection, resolution-time tracking, and executive summaries.

## 2. Proposed Solution

CivicConnect AI provides a role-based, dual-portal SaaS platform:
1. **Citizen Portal:** Citizens register/log in securely, submit complaints with location, optional coordinates, and photo evidence, receive a unique tracking ID (`CC-XXXXXXXXXX`), inspect AI classification & status history, and download PDF/CSV reports.
2. **Gemini AI Intelligence:** Each complaint is analyzed in real time via `google-genai` to suggest category, priority, summary, responsible department, reasoning, and safety indicators—while strictly keeping human administrators as final decision-makers.
3. **Administrator Operations Center:** Authorized admins search/filter complaints, inspect uploaded photo evidence, approve or modify AI-suggested priorities, assign departments, update statuses with audit logging, manage issue categories, generate Gemini AI executive briefings from live database records, and export CSV/Excel/PDF reports.
4. **Data Science & Analytics Dashboard:** Pandas + Plotly visualizations of status, priority, category, daily/monthly trends, location volume, recurring hotspots, and administrative resolution metrics.

## 3. Architecture Diagram

```text
+-------------------------------------------------------------------+
|                     Streamlit UI Layer (ui/)                      |
|   styles.py (Dark Navy/Neon Glass) | components.py | charts.py    |
+---------------------------------+---------------------------------+
                                  |
+---------------------------------v---------------------------------+
|                      Modular Pages (pages/)                       |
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
|   SQLAlchemy ORM (SQLite local / PostgreSQL prod) | bcrypt RBAC   |
+-------------------------------------------------------------------+
```

## 4. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | Multi-page SaaS web application |
| AI Engine | Google Gemini API (`google-genai`) | Issue classification & executive briefings |
| Backend / ORM | Python 3.11+, SQLAlchemy 2.0 | Business logic & database abstraction |
| Database | SQLite (local) / PostgreSQL (hosted) | Persistent relational storage |
| Data Science | Pandas, Plotly | Measured civic analytics & interactive charts |
| Security | bcrypt, python-dotenv | Password hashing, RBAC, secret isolation |
| Exports | ReportLab, OpenPyXL, Pillow | PDF receipts/reports, Excel workbooks, image validation |
| Testing | Pytest | Automated unit & RBAC integration tests |

## 5. Database Design

- `users`: `id`, `name`, `email`, `password_hash`, `role` (`citizen` / `admin`), `is_active`, `created_at`
- `issue_categories`: `id`, `name`, `is_active`, `created_at`
- `issues`: `id`, `tracking_id`, `reporter_id`, `title`, `description`, `category`, `location`, `latitude`, `longitude`, `image_path`, `status`, `priority`, `ai_summary`, `ai_analysis`, `ai_suggested_department`, `ai_confidence`, `assigned_department`, `admin_note`, `created_at`, `updated_at`, `resolved_at`
- `audit_logs`: `id`, `issue_id`, `actor_id`, `action`, `old_value`, `new_value`, `note`, `created_at`
- `notifications`: `id`, `user_id`, `issue_id`, `title`, `message`, `notification_type`, `is_read`, `created_at`

## 6. Gemini API Integration

- Uses Google's official `google-genai` SDK (`from google import genai`).
- Reads `GEMINI_API_KEY` and `GEMINI_MODEL` (default `gemini-2.5-flash`) from environment variables or Streamlit secrets.
- Enforces strict JSON output validation, prompt-injection safeguards, and graceful fallback (`AIServiceError`) if the API key is missing, rate-limited, or returns malformed JSON.
- Powers both **Complaint Triage** (`analyze_issue`) and **Executive Operational Briefings** (`generate_admin_briefing`).

## 7. Local Installation (Windows PowerShell)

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
# Edit .env and add your GEMINI_API_KEY, ADMIN_EMAIL, and ADMIN_PASSWORD

# 5. Run the application
streamlit run app.py
```

## 8. Hosted Deployment (Streamlit Community Cloud + PostgreSQL)

1. Push the repository to GitHub (`.gitignore` prevents `.env`, `*.db`, and `uploads/` from being committed).
2. Provision a managed PostgreSQL database (e.g., Neon, Supabase, or Railway).
3. In Streamlit Community Cloud **App Settings → Secrets**, add:
   ```toml
   GEMINI_API_KEY = "your_actual_gemini_api_key"
   GEMINI_MODEL = "gemini-2.5-flash"
   DATABASE_URL = "postgresql://user:password@host:5432/dbname"
   ADMIN_NAME = "CivicConnect Administrator"
   ADMIN_EMAIL = "admin@yourdomain.com"
   ADMIN_PASSWORD = "YourStrongAdminPassword123"
   ```
4. Set main file path to `app.py` and deploy.

## 9. Running Tests

```bash
python -m pytest -v
```

Test suites cover:
- `tests/test_security.py`: Password hashing, email/password validation, tracking ID format, filename sanitization.
- `tests/test_auth.py`: Registration, duplicate email rejection, login, profile updates, password changes.
- `tests/test_ai.py`: Gemini JSON parsing, fenced JSON, malformed/empty response handling, executive briefings.
- `tests/test_issues.py`: Complaint creation, tracking lookup, admin status/priority updates, audit logs, analytics, CSV/Excel/PDF exports.
- `tests/test_permissions.py`: Server-side RBAC enforcement preventing citizens from modifying issues or categories.

## 10. Future Improvements

- Cloud object storage (S3/GCS) for persistent photo evidence across container restarts.
- Automated duplicate complaint clustering via vector embeddings.
- Multilingual citizen complaint intake and translation.

## 11. Resume-Ready Project Description

**CivicConnect AI — Smart Civic Intelligence & Issue Resolution Platform** *(Python, Streamlit, SQLAlchemy, PostgreSQL, Google Gemini API, Pandas, Plotly)*
- Architected a modular, role-based civic issue reporting and operations platform with bcrypt authentication, server-side RBAC, audit logging, and real-time notifications.
- Integrated Google's `google-genai` SDK with strict JSON schema validation, prompt-injection safeguards, and graceful fallbacks to classify citizen complaints and generate executive briefings from live database records.
- Built a Pandas and Plotly analytics engine to measure resolution times, recurring location hotspots, and departmental workloads, alongside CSV, Excel, and ReportLab PDF exports.
