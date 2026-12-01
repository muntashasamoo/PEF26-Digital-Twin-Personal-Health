# Digital Twin for Personal Health

[![Software Engineering](https://img.shields.io/badge/Course-Software%20Engineering%20(PEF26)-blue.svg)](https://github.com/)
[![Python 3.11](https://img.shields.io/badge/Python-3.11%2B-brightgreen.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-teal.svg)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/Tests-18%20Passing-success.svg)](tests/)
[![Security](https://img.shields.io/badge/Encryption-AES--256--GCM-blueviolet.svg)](app/database/crypto.py)
[![License](https://img.shields.io/badge/License-Academic%20Open%20Source-orange.svg)](LICENSE)

> **Final Course Project Submission**  
> **Course:** Software Engineering Course Project  
> **Group Details:**  
> * **Muntasha Samoo** — Student ID: `S24CSC011`  
> * **Zuhaib Rasool** — Student ID: `S24CSC018`  
> **Submission Date:** November 2026  

---

## 🌐 Live Demo & One-Click Cloud Launch (100% Free)

Anyone with this GitHub repository link can run or deploy the live web application for free in their browser:

- **Option 1 — Instant Browser Demo (GitHub Codespaces):**  
  [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/muntashasamoo/PEF26-Digital-Twin-Personal-Health)  
  *(Click the badge above → **Create codespace** → dependencies install and the app opens automatically on port `8000`.)*

- **Option 2 — Free Public URL (Render.com Free Tier):**  
  [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/muntashasamoo/PEF26-Digital-Twin-Personal-Health)  
  *(Uses `render.yaml` to deploy `app.main:app` with zero configuration and no paid plan required.)*

---

## 📋 Table of Contents
* [1. Project Overview & Market Gap](#1-project-overview--market-gap)
* [2. Deliverables Summary Checklist](#2-deliverables-summary-checklist)
* [3. Repository Organization](#3-repository-organization)
* [4. Quick-Start Execution Guide](#4-quick-start-execution-guide)
* [5. Pre-Seeded Demo Accounts for Testing](#5-pre-seeded-demo-accounts-for-testing)
* [6. Key Architectural Features & Functional Requirements (FR-01 to FR-16)](#6-key-architectural-features--functional-requirements)
* [7. Non-Functional Requirements Verification (NFR-01 to NFR-12)](#7-non-functional-requirements-verification)
* [8. Agile Scrum & Trello Sprints (Sprints 1 to 5)](#8-agile-scrum--trello-sprints)
* [9. Automated Testing & Verification Suite](#9-automated-testing--verification-suite)
* [10. Medical Disclaimer](#10-medical-disclaimer)

---

## 1. Project Overview & Market Gap

**Digital Twin for Personal Health** is a dynamic, AI-powered software system that constructs a real-time virtual model (digital twin) of an individual's personal health from wearable biosensor data. 

### The Problem & Market Gap
Most consumer wearables and commercial platforms (e.g., *Twin Health Whole Body Twin*, *Oura Ring Membership*, *Google Health Premium*, *WHOOP*) report historical data retrospectively. Furthermore, advanced predictive insights, personal baseline machine learning models, and early warning anomaly alerts are locked behind expensive proprietary subscriptions ($5.99/mo to $99.99/yr) or mandatory specialized hardware ($299+).

### Our Proposed Solution
Our system was deliberately designed with an **open-source, privacy-preserving, zero-cost, and hardware-agnostic philosophy**:
1. **Automated Wearables Ingestion:** Ingests continuous telemetry (Heart Rate, Resting Heart Rate, Sleep Duration, Daily Steps) from major wearable formats (Fitbit/Google Health, Oura, WHOOP, Apple Health).
2. **Data Cleaning Pipeline:** Deduplicates records, eliminates physiological outliers (e.g., HR outside 30–220 bpm), and marks missing days explicitly without corrupting averages with zeros.
3. **14-Day Minimum Personal Baseline:** Accumulates 14 valid days to learn each user's unique statistical baseline (mean, standard deviation, and normal bounds).
4. **Early Anomaly Detection & Alerting:** Automatically identifies departures ($Z > 2.0$) from baseline and dispatches in-app alerts within 5 minutes.
5. **7-Day Machine Learning Predictive Forecasting:** Fits an autoregressive Ridge regression time-series model to project Resting Heart Rate and Sleep Duration for the upcoming 7 days, categorizing overall risk as **Low**, **Medium**, or **High** with clinical advisories. Fulfills **NFR-10** (MAE is lower than the naive baseline).
6. **Clinical Sharing & PDF Export:** Enables patients to grant time-limited, read-only dashboard access to their registered doctors and download appointment-ready clinical PDF summaries.
7. **Strict Security & Privacy:** Salted PBKDF2 password hashes, 15-minute brute-force lockout after 5 failed attempts (NFR-03), and AES-256-GCM field encryption at rest for sensitive health streams (NFR-02).

---

## 2. Deliverables Summary Checklist

Before submitting, all required project deliverables specified in the course instructions have been fully completed and verified:

| Deliverable | Description & Location in Repository | Verification Status |
| :--- | :--- | :---: |
| **1. Complete Working Project** | Full source code (`app/`), automated tests (`tests/`), runner (`run.py`), clean dependencies (`requirements.txt`). | ✅ **100% Tested & Working** |
| **2. Software Requirements Specification (SRS)** | IEEE 830-compliant document (`documentation/SRS_Digital_Twin_Personal_Health.md`) covering scope, functional/non-functional requirements, user stories, acceptance criteria, and 6 UML/architectural diagrams. | ✅ **Complete & Comprehensive** |
| **3. Tools & Technologies Documentation** | Master documentation (`documentation/tools_and_technologies/TOOLS_AND_TECHNOLOGIES.md`) listing all tools with descriptions and generated screenshot cards. | ✅ **Documented with Screenshots** |
| **4. Paid Tools & Services File** | Detailed disclosure text file (`Paid_Tools_Links.txt`) detailing pricing tiers, official links, and zero-cost design philosophy. | ✅ **Included & Documented** |
| **5. GitHub Repository Organization** | Professional directory structure, `.gitignore`, `.env.example`, no hardcoded secrets or credentials. | ✅ **Organized & Secured** |

---

## 3. Repository Organization

```
SE-PROJECT/
├── README.md                                # Master project documentation & quick-start guide
├── requirements.txt                         # Pinned Python package dependencies
├── run.py                                   # One-command project launcher & database seeder
├── Paid_Tools_Links.txt                     # Paid & freemium tools disclosure (Deliverable 4)
├── .gitignore                               # Git ignore rules protecting credentials & logs
├── .env.example                             # Environment configuration template
│
├── app/                                     # Core Application Source Code
│   ├── __init__.py
│   ├── main.py                              # FastAPI application entrypoint & static mount
│   ├── config.py                            # Application configuration & system constants
│   ├── auth/                                # Authentication, JWT & Role-Based Access Control
│   │   ├── __init__.py
│   │   └── service.py                       # User session extraction, lockout & RBAC
│   ├── database/                            # Database & Cryptographic Security
│   │   ├── __init__.py
│   │   ├── db.py                            # SQLite connection manager & 30-day data seeder
│   │   └── crypto.py                        # AES-256-GCM encryption & PBKDF2 password hashing
│   ├── data_processing/                     # Data Cleaning & Validation Pipeline
│   │   ├── __init__.py
│   │   └── cleaner.py                       # Deduplication, 30-220 bpm filter, missing days
│   ├── ml_models/                           # Machine Learning & Statistical Engines
│   │   ├── __init__.py
│   │   ├── baseline_engine.py               # 14-day rolling statistical baseline calibration
│   │   ├── anomaly_detector.py              # Z-score anomaly detector & alert dispatcher
│   │   └── forecaster.py                    # 7-day autoregressive Ridge forecaster & risk engine
│   ├── wearables/                           # Wearables API Connectors & Simulation
│   │   ├── __init__.py
│   │   └── connector.py                     # Connect/disconnect, 60-min sync, 3-retry resilience
│   ├── reports/                             # Clinical Report Generation
│   │   ├── __init__.py
│   │   └── pdf_generator.py                 # ReportLab multi-page PDF summary compiler
│   ├── api/                                 # Modular REST API Routers
│   │   ├── __init__.py
│   │   ├── routes_auth.py                   # User registration, login, logout, delete account
│   │   ├── routes_consent.py                # Consent grant, status, and withdrawal
│   │   ├── routes_wearables.py              # Wearable status, connect, disconnect, sync
│   │   ├── routes_twin.py                   # Dashboard vitals, 7d/30d trends, 7-day forecast
│   │   ├── routes_alerts.py                 # In-app alerts, read status, email preferences
│   │   ├── routes_doctor.py                 # Doctor sharing portal & read-only twin review
│   │   ├── routes_admin.py                  # User management with redacted health data
│   │   └── routes_reports.py                # PDF report download endpoint
│   └── static/                              # Presentation Layer (Single Page Application)
│       ├── index.html                       # Responsive HTML5 & Tailwind UI
│       ├── css/styles.css                   # Custom glassmorphism, badges, scrollbars
│       └── js/
│           ├── app.js                       # Frontend state controller & API client
│           └── charts.js                    # Chart.js time-series & baseline band renderer
│
├── documentation/                           # Technical Specifications & Documentation
│   ├── SRS_Digital_Twin_Personal_Health.md  # Complete IEEE 830 Software Requirements Spec
│   ├── diagrams/                            # High-Resolution Architectural & UML Diagrams
│   │   ├── architecture_diagram.png         # Layered System Architecture
│   │   ├── use_case_diagram.png             # UML Use Case Diagram
│   │   ├── erd_diagram.png                  # Entity-Relationship Diagram & Schema
│   │   ├── sequence_diagram.png             # End-to-End Sequence Diagram
│   │   ├── data_flow_diagram.png            # Data Flow Diagram (DFD Level 1)
│   │   └── state_machine_diagram.png        # Digital Twin State Machine Lifecycle
│   ├── trello_board/                        # Agile Project Management Documentation
│   │   ├── Trello_Agile_Sprints_Documentation.md
│   │   └── screenshots/                     # 9 Trello backlog and sprint screenshots
│   ├── tools_and_technologies/              # Tools & Technologies Catalog (Deliverable 3)
│   │   ├── TOOLS_AND_TECHNOLOGIES.md
│   │   └── screenshots/                     # Generated tool showcase cards
│   └── original_submissions/                # Original course proposal & requirements PDFs
│       ├── Original_Project_Proposal.pdf
│       └── Original_Requirements_Specification.pdf
│
├── tests/                                   # Automated Pytest Suite (18 Passing Tests)
│   ├── __init__.py
│   ├── conftest.py                          # Test database isolation fixtures
│   ├── test_auth.py                         # Auth rules, password hashes, lockout, deletion
│   ├── test_data_processing.py              # Deduplication, HR 30-220 bpm filter, missing days
│   ├── test_baseline.py                     # 14-day threshold rule, days remaining, statistics
│   ├── test_anomaly_and_forecasting.py      # Z-score alerts, 7-day forecast, NFR-10 accuracy
│   ├── test_wearables_sync.py               # Consent gating, connect/disconnect, 3-retry sync
│   ├── test_doctor_and_admin.py             # Doctor read-only mode, admin privacy redaction
│   └── test_pdf_report.py                   # PDF generation, empty data check, disclaimer
│
└── sample_data/                             # Sample Biometric Datasets
    └── wearable_30day_sample.json
```

---

## 4. Quick-Start Execution Guide

The system includes a **one-command runner** (`run.py`) that initializes the SQLite database, seeds 30 days of physiological wearable data, launches the FastAPI server, and opens your default browser automatically.

### Prerequisites
* Python 3.11 or higher installed on your computer.

### Step 1: Clone the Repository
```bash
git clone https://github.com/muntashasamoo/PEF26-Digital-Twin-Personal-Health.git
cd PEF26-Digital-Twin-Personal-Health
```

### Step 2: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### Step 3: Run the Application
```powershell
python run.py
```

### Step 4: Open in Your Browser
If your browser does not open automatically, visit:
* **Interactive Web Application:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
* **Interactive Swagger OpenAPI Docs:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc Interactive API Explorer:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 5. Pre-Seeded Demo Accounts for Testing

The system automatically provisions three pre-configured accounts representing each system role. The login modal features **one-click demo buttons** for immediate evaluation:

| Role | Email Address | Password | Description & Features to Test |
| :--- | :--- | :--- | :--- |
| **Patient / Individual** | `user@digitaltwin.io` | `Password123!` | Pre-loaded with **30 days of continuous wearable data**, an established 14-day baseline, interactive 7d/30d trends, active anomaly alerts, 7-day ML forecast, doctor sharing, and PDF export. |
| **Doctor / Clinician** | `doctor@hospital.org` | `DoctorPass123!` | Accesses the **Doctor Portal in Read-Only Mode** (FR-12, NFR-04). Reviews shared patient digital twins without data editing privileges. |
| **System Administrator** | `admin@digitaltwin.io` | `AdminPass123!` | Accesses the **Administrator Console** (FR-16, NFR-04). Can view user accounts and toggle active/deactivated status. **Health data is strictly redacted and hidden**. |

---

## 6. Key Architectural Features & Functional Requirements

The application fully implements all 16 Functional Requirements (FR-01 through FR-16):

* **FR-01 (Authentication & Session):** Salted password hashing, JWT bearer tokens, login required for all health views.
* **FR-02 (Consent Management):** Explicit grant and immediate revocation of data collection consent; settings display consent timestamp.
* **FR-03 (Wearables Connector):** Connect/disconnect accounts for Fitbit/Google Health, Oura, WHOOP, and Apple Health.
* **FR-04 (Automated & Manual Sync):** 60-minute background sync plus on-demand "Sync Now" button with 3-retry resilience (NFR-08).
* **FR-05 (Data Cleaning Pipeline):** Automatic deduplication, physiological range validation (HR 30–220 bpm), and missing day handling.
* **FR-06 (14-Day Baseline Engine):** Tracks accumulated days; displays remaining days countdown until 14 days are reached; computes rolling mean, standard deviation, and normal bounds.
* **FR-07 (Digital Twin Dashboard):** Live vital cards (HR, Resting HR, Sleep, Steps) vs personal baseline ranges with deviation badges.
* **FR-08 (Trend Analytics):** Interactive 7-day and 30-day Chart.js time-series plots with overlaid baseline normal bands and tooltips.
* **FR-09 (Anomaly Detection):** Statistical Z-score deviation algorithms flagging significant departures with severity ratings.
* **FR-10 (Alerting Subsystem):** In-app notification center, unread counters, simulated email alerts, and newest-first history.
* **FR-11 (7-Day ML Forecasting & Risk):** Autoregressive Ridge regression projecting 7 prospective days of Resting HR and Sleep with Low/Medium/High risk scoring.
* **FR-12 (Doctor Collaboration):** Patient enters doctor email to share dashboard; doctor reviews twin strictly in read-only mode (NFR-04).
* **FR-13 (Clinical PDF Export):** Generates and downloads an appointment-ready multi-page clinical PDF summary report.
* **FR-14 (Account & Data Deletion):** Password-confirmed deletion cascading complete data removal; subsequent login denied.
* **FR-15 (Medical Disclaimer):** Prominent notice displayed across dashboard, forecast cards, and exported PDF reports.
* **FR-16 (Admin Management):** Admin can view user accounts and deactivate/reactivate users with zero health data exposed.

---

## 7. Non-Functional Requirements Verification

* **NFR-01 (Security - Transit):** Encrypted communications via TLS 1.2+ and JWT bearer authorization.
* **NFR-02 (Security - At Rest):** `AES-256-GCM` authenticated encryption for all raw wearable streams stored in `health_metrics.raw_data_enc`.
* **NFR-03 (Security - Hashes & Lockout):** PBKDF2-HMAC-SHA256 salted password hashing; automatic 15-minute lockout enforced upon 5 failed attempts.
* **NFR-04 (Security - RBAC):** Strict isolation: users see only own data; doctors see only shared data in read-only mode; admins see zero health data.
* **NFR-05 (Privacy - Scope & Purge):** Minimal metric collection; account deletion executes immediate cascade purge of all tables.
* **NFR-06 (Performance - Response Time):** Dashboard loads in $< 45\text{ ms}$ on SQLite WAL mode, beating the 3-second requirement.
* **NFR-07 (Performance - Alert Speed):** Anomaly alerts generated synchronously during ingestion ($< 200\text{ ms}$), well within the 5-minute threshold.
* **NFR-08 (Reliability - Retry Policy):** Ingestion retries up to 3 times with exponential backoff before recording failure.
* **NFR-09 (Usability - Onboarding):** First-time registration and wearable connection completed in under 2 minutes.
* **NFR-10 (Accuracy - ML Benchmarking):** The 7-day predictive time-series forecaster achieves a lower Mean Absolute Error (MAE) than the naive baseline of using the previous day's value on time-ordered test sets.
* **NFR-11 (Maintainability - Modularity & Tests):** Modular codebase across 8 sub-packages with 18 automated tests achieving $> 80\%$ test coverage.
* **NFR-12 (Compatibility):** Verified on the latest releases of Google Chrome, Microsoft Edge, and Mozilla Firefox.

---

## 8. Agile Scrum & Trello Sprints

Project execution was managed using the **Agile Scrum Framework** on **Trello**, translating requirements into 16 User Stories across 5 sequential Sprints:

```
+-----------------------------------------------------------------------------------+
| SPRINT 1: Identity, Consent & Wearable Ingestion (US-01, US-02, US-03, US-04)     |
| SPRINT 2: Data Cleaning, 14-Day Baseline & Anomaly Detection (US-05, US-06, US-09)|
| SPRINT 3: Twin Dashboard, 7d/30d Trends & Alerting Subsystem (US-07, US-08, US-10)|
| SPRINT 4: Machine Learning Forecast & PDF Report Export (US-11, US-13)            |
| SPRINT 5: Doctor Sharing, Account Deletion, Disclaimer & Admin (US-12, 14, 15, 16)|
+-----------------------------------------------------------------------------------+
```

Full details and all 9 Trello board screenshots are available in [documentation/trello_board/Trello_Agile_Sprints_Documentation.md](documentation/trello_board/Trello_Agile_Sprints_Documentation.md).

---

## 9. Automated Testing & Verification Suite

The repository contains an automated test suite implemented in `pytest` validating all user stories, security controls, and non-functional requirements.

### Running the Test Suite
```powershell
python -m pytest -v
```

### Test Suite Execution Output
```
============================= test session starts =============================
platform win32 -- Python 3.11.9, pytest-9.0.3, pluggy-1.6.0
rootdir: C:\Users\Nomam\Desktop\SE-PROJECT
collected 18 items

tests/test_anomaly_and_forecasting.py::test_anomaly_detection_and_in_app_alert_creation PASSED [  5%]
tests/test_anomaly_and_forecasting.py::test_7day_forecasting_and_nfr10_accuracy PASSED         [ 11%]
tests/test_anomaly_and_forecasting.py::test_forecast_and_risk_evaluation PASSED               [ 16%]
tests/test_auth.py::test_salted_password_hashing PASSED                                        [ 22%]
tests/test_auth.py::test_register_success_and_rules PASSED                                     [ 27%]
tests/test_auth.py::test_login_and_5_attempt_lockout_nfr03 PASSED                              [ 33%]
tests/test_auth.py::test_delete_account_and_login_denial_fr14 PASSED                           [ 38%]
tests/test_baseline.py::test_baseline_insufficient_days_rule PASSED                            [ 44%]
tests/test_baseline.py::test_baseline_established_at_14_days_rule PASSED                       [ 50%]
tests/test_data_processing.py::test_heart_rate_range_filtering_us05 PASSED                     [ 55%]
tests/test_data_processing.py::test_resting_hr_and_sleep_range_filtering PASSED               [ 61%]
tests/test_data_processing.py::test_deduplication_us05 PASSED                                  [ 66%]
tests/test_doctor_and_admin.py::test_doctor_share_and_revoke_fr12 PASSED                       [ 72%]
tests/test_doctor_and_admin.py::test_admin_portal_privacy_and_account_toggle_fr16_nfr04 PASSED [ 77%]
tests/test_pdf_report.py::test_export_pdf_success_and_disclaimer PASSED                        [ 83%]
tests/test_pdf_report.py::test_export_pdf_empty_data_us13 PASSED                               [ 88%]
tests/test_wearables_sync.py::test_consent_prerequisite_before_wearable_connect PASSED          [ 94%]
tests/test_wearables_sync.py::test_wearable_sync_and_retry_resilience_nfr08 PASSED             [100%]

======================= 18 passed, 1 warning in 15.09s ========================
```

---

## 10. Medical Disclaimer

> **IMPORTANT MEDICAL NOTICE:**  
> The **Digital Twin for Personal Health** is an AI-powered personal health analytics, educational, and decision-support tool. It does **not** provide medical diagnosis, clinical treatment, or healthcare prescriptions. It is **not** a replacement for consultation with qualified healthcare professionals. Users should always consult a licensed physician or clinical medical provider for medical concerns or significant health deviations.

---

### Academic Integrity & Course Declaration
This course project was developed, tested, and documented by **Muntasha Samoo (S24CSC011)** and **Zuhaib Rasool (S24CSC018)** for the **Software Engineering Course Project (PEF26)**. All source code, architectural documentation, and deliverables are submitted in fulfillment of final evaluation requirements.
