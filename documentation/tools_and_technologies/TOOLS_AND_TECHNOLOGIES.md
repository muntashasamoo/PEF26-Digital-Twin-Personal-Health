# Tools and Technologies Documentation

**Course Project:** PEF26 - Digital Twin for Personal Health  
**Course:** Software Engineering Course Project  
**Student Group:**
* **Muntasha Samoo** (Student ID: `S24CSC011`)
* **Zuhaib Rasool** (Student ID: `S24CSC018`)  
**Date:** November 2026  

---

## 1. Overview of Technology Stack Architecture

The **Digital Twin for Personal Health** system is architected around an open-source, privacy-preserving, zero-subscription paradigm. The architecture decouples the presentation layer, API gateway, machine learning analytics pipeline, cryptographic persistence layer, and reporting subsystem.

Below is the technology taxonomy across all architectural tiers:

```
+-----------------------------------------------------------------------------------+
|                        1. PRESENTATION LAYER (Web SPA)                            |
|       HTML5  *  Tailwind CSS  *  JavaScript ES6  *  Chart.js  *  FontAwesome       |
+-----------------------------------------------------------------------------------+
                                          | REST API (JSON / HTTP)
+-----------------------------------------------------------------------------------+
|                        2. API GATEWAY & APPLICATION SERVER                        |
|       Python 3.11  *  FastAPI  *  Uvicorn  *  Pydantic  *  Swagger / OpenAPI       |
+-----------------------------------------------------------------------------------+
                                          |
+-----------------------------------------------------------------------------------+
|                   3. MACHINE LEARNING & DATA PROCESSING PIPELINE                   |
|       Scikit-Learn (Ridge)  *  NumPy  *  SciPy  *  Pandas  *  Data Cleaner        |
+-----------------------------------------------------------------------------------+
                                          |
+-----------------------------------------------------------------------------------+
|                    4. STORAGE, CRYPTOGRAPHY & EXPORT ENGINES                      |
|       SQLite3  *  AES-256-GCM (PyCryptodome)  *  PBKDF2-SHA256  *  ReportLab      |
+-----------------------------------------------------------------------------------+
                                          |
+-----------------------------------------------------------------------------------+
|                      5. QUALITY ASSURANCE & AGILE GOVERNANCE                      |
|            Pytest (18 Automated Tests)  *  Trello  *  Git & GitHub                |
+-----------------------------------------------------------------------------------+
```

---

## 2. Tools, Frameworks, and Libraries Catalog

### 2.1 Backend Framework & API Gateway: FastAPI & Uvicorn

![FastAPI Swagger Tool](screenshots/fastapi_swagger_tool.png)
*Figure 1: FastAPI & Swagger OpenAPI Architecture Card.*

* **Official Link:** [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)
* **Version Used:** `FastAPI v0.111.0` / `Uvicorn v0.29.0`
* **Role in Project:**
  - Serves as the high-throughput asynchronous REST API gateway.
  - Implements route controllers across modular domains: `/api/auth`, `/api/consent`, `/api/wearables`, `/api/twin`, `/api/alerts`, `/api/doctor`, `/api/admin`, and `/api/reports`.
  - Automatically generates interactive OpenAPI documentation (`/docs` and `/redoc`) for real-time testing and contract verification.
  - Enforces dependency injection for Role-Based Access Control (RBAC) across Patient, Doctor, and Administrator roles (NFR-04).

---

### 2.2 Machine Learning & Scientific Computing: Scikit-Learn, NumPy & SciPy

![Scikit-Learn ML Tool](screenshots/scikit_learn_ml_tool.png)
*Figure 2: Scikit-Learn, NumPy and Statistical Forecasting Engine.*

* **Official Link:** [https://scikit-learn.org/](https://scikit-learn.org/)
* **Version Used:** `scikit-learn v1.6.1`, `numpy v2.4.6`, `scipy v1.17.1`
* **Role in Project:**
  - **Personal Baseline Engine (FR-06):** Employs statistical distribution modeling (mean, sample variance, standard deviation, and interquartile ranges) across 14-day rolling windows to learn an individual user's biological normal state.
  - **Anomaly Detection (FR-09):** Implements Z-score deviation algorithms and distance thresholds ($Z > 2.0$) to flag acute cardiovascular or sleep disturbances.
  - **7-Day Predictive Forecasting (FR-11):** Trains an autoregressive time-series model (Ridge Regression with lagged physiological features) to project Resting Heart Rate and Sleep Duration for the upcoming 7 days.
  - **Accuracy Verification (NFR-10):** Evaluates Model Mean Absolute Error (MAE) against a naive previous-day baseline on time-ordered test sets, mathematically verifying predictive superior performance.

---

### 2.3 Persistence & Field-Level Encryption: SQLite3 & AES-256-GCM (PyCryptodome)

![AES-256 Encryption & SQLite Tool](screenshots/aes256_sqlite_crypto_tool.png)
*Figure 3: SQLite and AES-256-GCM Field Encryption Engine.*

* **Official Link:** [https://www.sqlite.org/](https://www.sqlite.org/) | [https://www.pycryptodome.org/](https://www.pycryptodome.org/)
* **Version Used:** `SQLite 3` with WAL Mode, `pycryptodomex v3.24.2`
* **Role in Project:**
  - **Data Persistence:** Relational schema managing `users`, `consents`, `wearable_connections`, `health_metrics`, `personal_baselines`, `anomalies`, `alerts`, and `doctor_shares`.
  - **Encryption at Rest (NFR-02):** Employs authenticated AES-256 in Galois/Counter Mode (GCM) with 16-byte cryptographically random nonces to encrypt all raw wearable JSON streams stored in `health_metrics.raw_data_enc`.
  - **Password Security (NFR-03):** Implements PBKDF2-HMAC-SHA256 salted hashes with 32-byte independent salts to eliminate rainbow table vulnerabilities.
  - **Account Protection (NFR-03):** Tracks failed consecutive logins and enforces automatic 15-minute account lockouts upon 5 failures.

---

### 2.4 Presentation Layer & Data Visualization: Tailwind CSS & Chart.js

![Chart.js & Tailwind CSS Tool](screenshots/chartjs_frontend_tool.png)
*Figure 4: Chart.js and Tailwind CSS Interactive Dashboard.*

* **Official Link:** [https://tailwindcss.com/](https://tailwindcss.com/) | [https://www.chartjs.org/](https://www.chartjs.org/)
* **Version Used:** `Tailwind CSS 3`, `Chart.js 4.4`
* **Role in Project:**
  - **Responsive Layout (NFR-09):** Provides a fluid, mobile-friendly interface with glassmorphic cards, responsive metric grids, and visual alert badges.
  - **Interactive Trends (FR-08):** Renders dynamic 7-day and 30-day time-series line charts for Heart Rate, Resting Heart Rate, Sleep Duration, and Daily Steps.
  - **Baseline Boundaries (US-08):** Plots dashed upper and lower personal baseline normal reference lines directly over time-series charts.
  - **Tooltips & Interactions:** Provides date, exact biometric value, and unit tooltips on point touch or hover.

---

### 2.5 PDF Health Report Generation: ReportLab & FPDF2

![ReportLab PDF Tool](screenshots/reportlab_pdf_tool.png)
*Figure 5: ReportLab Clinical Health Summary PDF Generator.*

* **Official Link:** [https://www.reportlab.com/](https://www.reportlab.com/)
* **Version Used:** `reportlab v5.1.2`, `fpdf2 v2.9.0`
* **Role in Project:**
  - **Clinical Report Export (FR-13):** Compiles an appointment-ready multi-page PDF summary document on demand.
  - **Content Composition:** Programmatically formats patient demographics, baseline calibration progress, 30-day trend statistics, detected anomaly logs, 7-day machine learning forecast tables, and health risk scores.
  - **Compliance (FR-15):** Injects a highlighted red medical disclaimer banner across all exported PDF documents.

---

### 2.6 Automated Testing & Quality Assurance: Pytest

![Pytest Automation Tool](screenshots/pytest_automation_tool.png)
*Figure 6: Pytest Automated Verification Framework.*

* **Official Link:** [https://docs.pytest.org/](https://docs.pytest.org/)
* **Version Used:** `pytest v9.0.3`, `httpx v0.28.1`
* **Role in Project:**
  - **Test Suite (NFR-11):** 18 automated unit and integration tests across 7 test suites validating every user story and functional requirement.
  - **Coverage:** Verifies password rules, lockout duration, deduplication, 30-220 bpm HR filtering, 14-day baseline calibration thresholds, Z-score anomaly alerting, NFR-10 MAE accuracy, 3-retry sync resilience, doctor read-only authorization, and PDF export integrity.

---

### 2.7 Agile Sprint Management: Trello

![Trello Agile Board](../trello_board/screenshots/image6.png)
*Figure 7: Trello Sprint Board Execution.*

* **Official Link:** [https://trello.com/](https://trello.com/)
* **Tier Used:** Free Tier ($0.00)
* **Role in Project:**
  - Organized the 16 Functional Requirements into structured User Stories (US-01 through US-16).
  - Applied MoSCoW prioritization tags (Must Have, Should Have, Could Have).
  - Tracked development progress and Definition of Done across 5 sequential Sprints.

---

### 2.8 Version Control & Collaboration: Git & GitHub

* **Official Link:** [https://github.com/](https://github.com/)
* **Role in Project:**
  - Managed source code versioning, commit histories, branching, and team collaboration.
  - Hosts the complete, working project repository accessible to course instructors and evaluators.
  - Enforces secret hygiene via `.gitignore` and `.env.example` to prevent uploading confidential credentials.
