# Software Requirements Specification (SRS)
## Digital Twin for Personal Health

**Course:** Software Engineering Course Project (PEF26)  
**Academic Term:** Fall 2026  
**Document Revision:** Version 1.0 (Final Submission)  
**Date:** November 2026  

### Project Group Details
| No. | Student Name | Student ID | Academic Email |
| :---: | :--- | :---: | :--- |
| **1** | **Muntasha Samoo** | **S24CSC011** | Muntasha Samoo (S24CSC011) |
| **2** | **Zuhaib Rasool** | **S24CSC018** | Zuhaib Rasool (S24CSC018) |

---

## Table of Contents
1. [Introduction](#1-introduction)
   - 1.1 Purpose
   - 1.2 Document Conventions
   - 1.3 Intended Audience & Reading Suggestions
   - 1.4 Project Scope
   - 1.5 Problem Statement & Market Gap Analysis
   - 1.6 References
2. [Overall Description](#2-overall-description)
   - 2.1 Product Perspective & Context
   - 2.2 Product Functions Overview
   - 2.3 User Classes and Characteristics
   - 2.4 Operating Environment
   - 2.5 Design and Implementation Constraints
   - 2.6 User Documentation
   - 2.7 Assumptions and Dependencies
3. [Specific System Requirements: Functional Requirements (FR-01 to FR-16)](#3-specific-system-requirements-functional-requirements)
4. [Specific System Requirements: Non-Functional Requirements (NFR-01 to NFR-12)](#4-specific-system-requirements-non-functional-requirements)
5. [Agile Scrum Framework, User Stories & Acceptance Criteria](#5-agile-scrum-framework-user-stories--acceptance-criteria)
   - 5.1 MoSCoW Prioritization Strategy
   - 5.2 User Stories Catalog (US-01 through US-16)
   - 5.3 Sprint Execution Mapping (Sprints 1 through 5)
6. [System Architecture & UML Modeling Diagrams](#6-system-architecture--uml-modeling-diagrams)
   - 6.1 Layered System Architecture Diagram
   - 6.2 UML Use Case Diagram
   - 6.3 Entity-Relationship Diagram (ERD) & Relational Schema
   - 6.4 End-to-End Sequence Diagram
   - 6.5 Data Flow Diagram (DFD Level 1)
   - 6.6 Digital Twin State Machine Diagram
7. [Requirements Traceability Matrix (RTM)](#7-requirements-traceability-matrix-rtm)
8. [Verification, Validation & Quality Assurance](#8-verification-validation--quality-assurance)

---

## 1. Introduction

### 1.1 Purpose
The purpose of this Software Requirements Specification (SRS) document is to provide a complete, formal, and authoritative specification of the **Digital Twin for Personal Health** system. This document specifies the software architecture, functional requirements (FR-01 through FR-16), non-functional requirements (NFR-01 through NFR-12), agile user stories, acceptance criteria, UML modeling diagrams, database schema, and test traceability. It serves as the primary technical baseline for course instructors, developers, evaluators, and healthcare decision-makers.

### 1.2 Document Conventions
This document conforms to the **IEEE Std 830-1998 (Recommended Practice for Software Requirements Specifications)**.
* **Requirements Notation:**
  - Functional Requirements are uniquely identified by `FR-XX` (where `XX` is `01` to `16`).
  - Non-Functional Requirements are identified by `NFR-YY` (where `YY` is `01` to `12`).
  - User Stories are identified by `US-ZZ` (where `ZZ` is `01` to `16`).
* **MoSCoW Prioritization:**
  - `M` = **Must Have** (Critical core requirement; system cannot function without it).
  - `S` = **Should Have** (Important requirement; high value to users).
  - `C` = **Could Have** (Desirable enhancement; implemented as capacity permits).
  - `W` = **Won't Have (this release)** (Out of scope for the current release).
* **Keywords:** The keywords *shall*, *must*, *should*, and *may* are used in accordance with RFC 2119.

### 1.3 Intended Audience & Reading Suggestions
* **Course Evaluators & Instructors:** Review Section 1 (Scope & Problem Gap), Section 3 (Functional Requirements), Section 4 (NFR Verification), Section 6 (UML Architecture & Diagrams), and Section 7 (Traceability Matrix).
* **Software Engineers & Developers:** Refer to Section 3, Section 5 (Acceptance Criteria), Section 6 (ERD and Sequence flows), and the codebase under `/app`.
* **Clinical Stakeholders & Doctors:** Review Section 3 (FR-07, FR-11, FR-12, FR-15) and Section 6.2 (Doctor Use Cases).

### 1.4 Project Scope
The **Digital Twin for Personal Health** is a dynamic, AI-powered software system that constructs a real-time virtual model (digital twin) of an individual's personal health from continuous wearable sensor data. 

**Key Capabilities:**
1. **Automated Ingestion:** Interfaces with consumer wearable devices (Fitbit, Google Health, Oura Ring, WHOOP, Apple Health) via secure APIs.
2. **Data Cleaning Pipeline:** Deduplicates readings, eliminates physiological anomalies (e.g., heart rates outside 30–220 bpm), and flags missing dates without distorting trends.
3. **Personal Baseline Engine:** Evaluates rolling historical sensor streams. Once a user accumulates **14 days of valid biometric data**, the system trains a statistical baseline capturing personal mean, variance, and 95% confidence bounds for Heart Rate, Resting Heart Rate, Sleep Duration, and Daily Steps.
4. **Early Warning Anomaly Detection:** Applies Z-score thresholding to identify acute departures from an individual's baseline, automatically dispatching in-app alerts within 5 minutes.
5. **7-Day Predictive Forecasting & Risk Engine:** Employs an autoregressive machine learning model (Ridge Regression with lagged time-series features) to project Resting Heart Rate and Sleep Duration for the next 7 days, categorizing overall risk as **Low**, **Medium**, or **High** with confidence indicators.
6. **Clinical Sharing & PDF Export:** Enables patients to grant time-limited read-only access to registered medical doctors and download clinical PDF appointment summaries.
7. **Educational Scope:** The system acts strictly as an educational and decision-support tool. It does **not** diagnose pathology or replace licensed clinical medical professionals.

### 1.5 Problem Statement & Market Gap Analysis
Consumer wearables (smartwatches, smart rings, chest straps) collect vast quantities of raw biometric time-series data. However, as documented in our Project Proposal (October 2026), current commercial offerings present severe market limitations:

| Platform | Key Features | Primary Limitations & Market Gaps |
| :--- | :--- | :--- |
| **Twin Health** (Whole Body Digital Twin) | Continuous glucose, smart scale, clinical metabolic twin. | Requires expensive dedicated hardware, multi-sensor cuffs, and managed care program ($1,200–$3,000/yr). Focused solely on diabetes/obesity, not personal health. |
| **Oura Ring** | Sleep staging, readiness scores, HRV tracking. | Insights locked behind mandatory hardware ($299+) and paid monthly subscription ($5.99/mo or $69.99/yr). Proprietary readiness algorithm is closed-source. |
| **Google Health / Google Health Coach** (Fitbit) | Gemini-powered AI Health Coach, sleep tracking. | Requires Google Health Premium ($9.99/mo or $99.99/yr). Disabling subscription disables almost all predictive capabilities. Limited to supported Pixel/Fitbit hardware. |
| **WHOOP 4.0** | Continuous strain, recovery score, blood lab integration. | High annual subscription ($239/yr). Developer API provides limited access to raw telemetry; locked ecosystem. |
| **Apple Health** | Centralized aggregation of iOS health metrics. | Confined strictly to Apple hardware. Descriptive historical storage only; predictive AI coaching was scaled back. |

**The Market Gap Addressed:**  
There is no affordable, open-source, personalized, privacy-first software system that learns an individual's personal physiological baseline from existing consumer wearables and predicts future biometric trends without forcing expensive subscriptions or vendor lock-in. Our project solves this gap.

### 1.6 References
1. IEEE Std 830-1998: *IEEE Recommended Practice for Software Requirements Specifications*.
2. Twin Health: *Whole Body Digital Twin*, [https://ind.twinhealth.com/](https://ind.twinhealth.com/).
3. Oura Health: *Oura Cloud API Documentation*, [https://cloud.ouraring.com/docs/](https://cloud.ouraring.com/docs/).
4. Google Health / Fitbit Web API: [https://dev.fitbit.com/build/reference/web-api/](https://dev.fitbit.com/build/reference/web-api/).
5. WHOOP Developer Platform: [https://developer.whoop.com/](https://developer.whoop.com/).
6. Course Project Proposal: *Digital Twin for Personal Health*, Muntasha Samoo & Zuhaib Rasool, October 16, 2026.
7. Requirements Specification: *Digital Twin for Personal Health*, Software Engineering Course Project, November 2026.

---

## 2. Overall Description

### 2.1 Product Perspective & Context
The Digital Twin for Personal Health operates as an independent, web-based multi-tier software system. It connects to external Wearable APIs over HTTPS/TLS 1.2+, cleans and processes streaming physiological signals, maintains encrypted relational storage, runs predictive machine learning models, and serves a modern responsive web dashboard.

```
[Wearable Devices]  -->  [Wearables API]  -->  [FastAPI Backend & ML Pipeline]  <-->  [Encrypted SQLite]
                                                            |
                                                 [Web Dashboard & SPA]
                                                            |
                                             +--------------+--------------+
                                             |                             |
                                     [Patient View]               [Doctor Read-Only]
```

### 2.2 Product Functions Overview
* **Authentication & RBAC:** Secure salted hashing, 15-minute brute-force lockout, role authorization.
* **Consent Lifecycle:** Explicit user consent grant and immediate collection cessation upon withdrawal.
* **Wearables API Connector:** OAuth connection, token encryption, 60-minute automatic background sync, on-demand sync with 3-retry resilience.
* **Data Processing Pipeline:** Deduplication, biological range validation (30–220 bpm HR), missing day preservation.
* **Personal Baseline Engine:** 14-day calibration countdown, dynamic baseline calculation (mean, standard deviation, normal bands).
* **Twin Vitals Dashboard:** Real-time visual comparison of latest vitals against baseline with deviation highlights.
* **Trend Analytics:** 7-day and 30-day interactive time-series plots with overlaid baseline bounds.
* **Anomaly Detection & Alerts:** Z-score departure detection, in-app alert generation (<5 min), alert history logging.
* **7-Day Predictive Forecasting:** Machine learning regression projecting Resting HR and Sleep with MAE benchmarking and risk categorization.
* **Clinical Collaboration:** Patient dashboard sharing with registered doctors in read-only mode.
* **Clinical PDF Export:** On-demand generation of appointment-ready multi-page PDF reports.
* **Account Deletion:** Password-confirmed deletion cascading complete data removal within compliance boundaries.
* **Medical Disclaimer:** Visible notice across dashboard, forecast cards, and PDF summaries.
* **Administrative Console:** User account management strictly segregated from patient health telemetry.

### 2.3 User Classes and Characteristics
| User Class | Description & Technical Expertise | System Access Privileges |
| :--- | :--- | :--- |
| **Individual User / Patient** | Health-conscious individual or patient tracking their vitals. Non-technical to semi-technical. | Full access to own profile, consent settings, wearable connectors, personal twin dashboard, trends, alerts, 7-day forecasts, doctor sharing, and PDF export. |
| **Doctor / Healthcare Clinician** | Licensed physician or medical practitioner reviewing patient telemetry. | Access restricted strictly to **Read-Only Mode** for patients who have explicitly shared dashboard access. Cannot modify or delete clinical records. |
| **System Administrator** | Technical personnel managing system health and user governance. | View user accounts (name, email, role, active status), deactivate/reactivate accounts. **Strictly forbidden** from viewing sensitive health telemetry (NFR-04). |

### 2.4 Operating Environment
* **Server Operating System:** Windows 10/11, macOS 13+, or Ubuntu Linux 22.04 LTS.
* **Runtime Environment:** Python 3.11.x.
* **Database Management System:** SQLite 3 with Write-Ahead Logging (WAL) and AES-256 field encryption.
* **Client Web Browsers:** Google Chrome (v115+), Microsoft Edge (v115+), Mozilla Firefox (v115+), Apple Safari (v16+).
* **Hardware Requirements:** Minimum 2 GHz dual-core CPU, 4 GB RAM, 500 MB free disk storage.

### 2.5 Design and Implementation Constraints
1. **Zero Mandatory Paid Subscriptions:** All algorithms, libraries, database engines, and web assets run on open-source, local, or free-tier frameworks.
2. **Data Privacy (GDPR / HIPAA Alignment):** Stored health telemetry must be encrypted at rest with AES-256 (NFR-02); passwords must never be stored in plaintext (NFR-03); users can purge their data upon account deletion (FR-14, NFR-05).
3. **14-Day Calibration Constraint (FR-06):** Machine learning baseline models require a minimum of 14 valid daily records before establishing personalized thresholds.
4. **Non-Diagnostic Constraint (FR-15):** The system must disclaim medical diagnostic authority across all views.

### 2.6 User Documentation
* `README.md`: Quick-start execution, installation, and architectural summary.
* `TOOLS_AND_TECHNOLOGIES.md`: Catalog of all libraries, tools, and technical justifications.
* `Paid_Tools_Links.txt`: Complete pricing disclosures for external platforms studied.
* `Trello_Agile_Sprints_Documentation.md`: Sprint management and MoSCoW backlog documentation.

### 2.7 Assumptions and Dependencies
* Ingested measurements comprise Heart Rate (bpm), Resting Heart Rate (bpm), Sleep Duration (hours), and Daily Steps.
* Wearable devices accurately record biometric events within their manufactured hardware tolerances.
* Users have access to an active Internet connection or local intranet for browser dashboard interactions.

---

## 3. Specific System Requirements: Functional Requirements

Below is the complete technical specification of the 16 Functional Requirements (FR-01 through FR-16):

### FR-01: User Registration, Authentication & Session Security
* **Description:** The system shall let a user register with a name, email, and password, and log in and out. Login is required to access any health data.
* **Priority:** Must Have (`M`)
* **Inputs:** Full name, valid email address, password (minimum 8 characters).
* **Processing:** The system validates password complexity ($\ge 8$ chars), checks for email uniqueness, computes a salted PBKDF2-HMAC-SHA256 hash, and stores the user record. Upon login, credentials are verified in constant-time. A signed HMAC-SHA256 JWT bearer token is issued.
* **Outputs:** Success confirmation, JWT session token, authenticated profile payload.
* **Pre-conditions:** User has a valid email address not previously registered.
* **Post-conditions:** User account is provisioned; unauthenticated requests to protected health routes return HTTP 401 Unauthorized.

### FR-02: Health Data Collection Consent Lifecycle
* **Description:** The system shall ask for the user's consent before collecting health data and let the user withdraw consent at any time.
* **Priority:** Must Have (`M`)
* **Inputs:** User consent decision (Grant / Withdraw).
* **Processing:** The system records `has_consented` boolean flag, `consent_date`, and `withdrawn_date`. When consent is withdrawn, automatic background data sync and manual sync are immediately blocked.
* **Outputs:** Consent status message and timestamp.
* **Pre-conditions:** User is authenticated.
* **Post-conditions:** Wearable connection and ingestion require active consent.

### FR-03: Wearables API Connection & Disconnection
* **Description:** The system shall let a user connect and disconnect a wearable account through the Wearables API.
* **Priority:** Must Have (`M`)
* **Inputs:** Selected wearable provider (`google_health`, `oura`, `whoop`, `apple_health`), optional device name.
* **Processing:** The system checks for active consent (FR-02). Generates an OAuth token, encrypts the access token with AES-256-GCM, stores the record in `wearable_connections`, and sets status to `Connected`. Disconnecting revokes tokens and sets status to `Not connected`.
* **Outputs:** Connection status badge ("Connected" / "Not connected"), device metadata.
* **Pre-conditions:** User has granted consent.
* **Post-conditions:** Disconnected wearable prevents subsequent telemetry imports.

### FR-04: Automated & Manual Wearable Data Ingestion
* **Description:** The system shall import new heart rate, sleep, and step data automatically at least once every 60 minutes, and let the user start a manual sync.
* **Priority:** Must Have (`M`)
* **Inputs:** Trigger signal (automated background timer or manual "Sync Now" button).
* **Processing:** The system queries the connected Wearables API for new daily biometric records. If a network or endpoint failure occurs, the system initiates an exponential backoff retry up to 3 times before recording failure (NFR-08). Updates `last_sync_time`.
* **Outputs:** Sync confirmation message, count of imported records, updated timestamp.
* **Pre-conditions:** Wearable is connected and consent is active.
* **Post-conditions:** New records are delivered to the cleaning pipeline (FR-05).

### FR-05: Data Cleaning, Range Checking & Missing Value Handling
* **Description:** The system shall remove duplicates and mark missing or out-of-range values before analysis.
* **Priority:** Must Have (`M`)
* **Inputs:** Raw telemetry payload dictionary.
* **Processing:**
  1. *Deduplication:* If identical user and date entries exist, only the most complete record is retained.
  2. *Range Validation:* Heart rate is verified against biological limits ($30 \le \text{HR} \le 220\text{ bpm}$). Out-of-bounds numbers are excluded from analysis and flagged as null.
  3. *Missing Days:* Missing days are preserved as `null`, preventing zero-inflation from corrupting rolling averages and trend charts.
* **Outputs:** Cleaned and normalized record ready for baseline analysis.
* **Pre-conditions:** Raw data imported via FR-04.
* **Post-conditions:** Cleaned telemetry stored in `health_metrics`.

### FR-06: 14-Day Minimum Personal Baseline Engine
* **Description:** The system shall build a personal baseline once 14 days of valid data are available and show how many days remain until then.
* **Priority:** Must Have (`M`)
* **Inputs:** Historical valid daily records from `health_metrics`.
* **Processing:**
  - Evaluates count of valid distinct daily records ($N$).
  - If $N < 14$: sets `is_established = 0`, calculates days remaining ($14 - N$).
  - If $N \ge 14$: sets `is_established = 1`, computes statistical distributions:
    $$\mu = \frac{1}{N}\sum_{i=1}^N x_i, \quad \sigma = \sqrt{\frac{1}{N-1}\sum_{i=1}^N (x_i - \mu)^2}$$
    $$\text{Baseline Range} = [\max(0, \mu - 2\sigma), \; \mu + 2\sigma]$$
  - Stores baseline bounds in `personal_baselines` and dynamically recalibrates when new daily data arrive.
* **Outputs:** Calibration status, days remaining countdown, learned baseline parameters.
* **Pre-conditions:** Cleaned health data exist.
* **Post-conditions:** Baseline parameters enable anomaly detection (FR-09) and forecasting (FR-11).

### FR-07: Digital Twin Dashboard & Vital Deviation Visualizer
* **Description:** The system shall show a dashboard comparing the latest measurements with the user's baseline.
* **Priority:** Must Have (`M`)
* **Inputs:** Authenticated user session.
* **Processing:** Fetches latest observation and compares each vital against established baseline range $[\text{Min}, \text{Max}]$. Flags vitals falling outside bounds as `DEVIATED (ANOMALY)` (highlighted in rose red); within bounds flagged as `NORMAL` (emerald green). If no data exist, displays onboarding instructions.
* **Outputs:** Responsive dashboard cards for Heart Rate, Resting HR, Sleep Duration, and Steps.
* **Pre-conditions:** User is logged in.
* **Post-conditions:** Dashboard renders within 3 seconds (NFR-06).

### FR-08: 7-Day and 30-Day Interactive Trend Analytics
* **Description:** The system shall show 7-day and 30-day trend charts for each measurement.
* **Priority:** Must Have (`M`)
* **Inputs:** Period query parameter (`period=7` or `period=30`).
* **Processing:** Retrieves time-series records for selected historical window. Overlays dashed horizontal lines indicating personal baseline bounds. Configures interactive tooltips showing date, value, and unit.
* **Outputs:** Interactive Chart.js line charts for Heart Rate, Resting HR, Sleep, and Steps.
* **Pre-conditions:** Health metrics exist for the user.
* **Post-conditions:** Charts render with baseline bounds drawn on them (US-08).

### FR-09: Statistical & Machine Learning Anomaly Detection
* **Description:** The system shall mark measurements that deviate significantly from the baseline as anomalies.
* **Priority:** Must Have (`M`)
* **Inputs:** Newly ingested biometric measurement and established personal baseline.
* **Processing:** Computes Z-score deviation $Z = \frac{|x - \mu|}{\sigma}$. If $x < \text{Min}$ or $x > \text{Max}$, marks as an anomaly, calculates deviation score, assigns severity (`Mild`, `Moderate`, `High`), and inserts record into `anomalies`.
* **Outputs:** Anomaly telemetry record (metric name, observed value, baseline range, severity, timestamp).
* **Pre-conditions:** Baseline is established ($N \ge 14$).
* **Post-conditions:** Triggers automatic alert creation (FR-10).

### FR-10: In-App & Email Anomaly Alerting Subsystem
* **Description:** The system shall send an in-app alert (and an email if enabled) when an anomaly is detected, and keep an alert history.
* **Priority:** Must Have (`M`)
* **Inputs:** Anomaly record from FR-09.
* **Processing:** Constructs human-readable alert message. Creates record in `alerts` table. If email alerts preference is enabled, simulates/dispatches email notification. Manages unread counters and sorts alert history newest first.
* **Outputs:** In-app notification badge, alert history list, simulated email dispatch log.
* **Pre-conditions:** Anomaly detected.
* **Post-conditions:** In-app alert created within 5 minutes of data ingestion (NFR-07).

### FR-11: 7-Day Machine Learning Predictive Forecasting & Risk Engine
* **Description:** The system shall forecast sleep duration and resting heart rate for the next 7 days and show a risk level (low, medium, high) with a confidence indicator.
* **Priority:** Must Have (`M`)
* **Inputs:** Historical Resting Heart Rate and Sleep Duration time-series ($N \ge 14$).
* **Processing:**
  1. *Model Training:* Trains an autoregressive Ridge regression model with lag-1 and lag-2 features.
  2. *Accuracy Benchmark (NFR-10):* Evaluates model MAE on time-ordered test set and verifies it is lower than naive baseline MAE (yesterday's value).
  3. *Multi-Step Projection:* Generates iterative 7-day future projections.
  4. *Risk Classification:* Evaluates projected drift against baseline bounds. Accumulates weighted risk score:
     - $\text{Score} < 3 \implies \text{LOW RISK}$ (Green)
     - $3 \le \text{Score} < 6 \implies \text{MEDIUM RISK}$ (Amber)
     - $\text{Score} \ge 6 \implies \text{HIGH RISK}$ (Red)
  5. *Advisory:* If risk is High, attaches explicit medical consultation advisory.
* **Outputs:** 7-day projection table, risk level badge, confidence percentage, itemized contributing factors, clinical advice, medical disclaimer.
* **Pre-conditions:** Personal baseline established ($N \ge 14$).
* **Post-conditions:** Accompanied by prominent medical disclaimer (FR-15).

### FR-12: Doctor Collaboration & Read-Only Patient Dashboard Sharing
* **Description:** The system shall let a patient share their dashboard with a doctor and revoke it, and let the doctor view shared dashboards in read-only mode.
* **Priority:** Should Have (`S`)
* **Inputs:** Doctor's registered email address, patient authorization.
* **Processing:**
  - Verifies doctor exists in system with `role = 'doctor'`.
  - Creates active share record in `doctor_shares`.
  - When doctor accesses `/api/doctor/patient/{id}/twin`, system verifies active share authorization (NFR-04).
  - Renders complete digital twin telemetry in strictly read-only mode; data mutation endpoints are disabled.
  - Patient can revoke access at any time, immediately terminating doctor visibility.
* **Outputs:** Shared doctor list, patient list in doctor portal, read-only twin view.
* **Pre-conditions:** Patient and Doctor both have registered accounts.
* **Post-conditions:** Revocation denies subsequent doctor access immediately (US-12).

### FR-13: Comprehensive Clinical PDF Summary Export
* **Description:** The system shall let a user export a PDF summary of their data, alerts, and risk level.
* **Priority:** Should Have (`S`)
* **Inputs:** Authenticated user export request.
* **Processing:** Queries patient profile, baseline bounds, latest vitals, 30-day trend summary, recent anomaly history, 7-day ML forecast schedule, risk score, and medical disclaimer. Compiles an appointment-ready multi-page PDF document using ReportLab. If user has no data, returns HTTP 400 with "Nothing to export" (US-13).
* **Outputs:** Downloadable binary PDF file (`Digital_Twin_Health_Report_<id>.pdf`).
* **Pre-conditions:** User has recorded health data.
* **Post-conditions:** PDF file downloaded to client device.

### FR-14: Account Deletion & Permanent Data Purge (Privacy Compliance)
* **Description:** The system shall let a user delete their account and all their health data.
* **Priority:** Must Have (`M`)
* **Inputs:** Password confirmation from user.
* **Processing:** Verifies password. Sets `is_active = 0` and `deleted_at = timestamp`. Cascades permanent deletion across `health_metrics`, `personal_baselines`, `anomalies`, `alerts`, `wearable_connections`, and `doctor_shares` (NFR-05). Terminates session.
* **Outputs:** Deletion confirmation, session termination.
* **Pre-conditions:** User is authenticated and supplies correct password.
* **Post-conditions:** Subsequent login attempts are strictly denied (US-14).

### FR-15: Prominent Medical Disclaimer Display
* **Description:** The system shall show a medical disclaimer on the dashboard, forecasts, and reports stating that it is not a medical diagnosis.
* **Priority:** Must Have (`M`)
* **Text Specification:**
  > *"Medical Disclaimer: The Digital Twin for Personal Health is an AI-powered personal health analytics and decision-support tool. It does not provide medical diagnosis, treatment, or clinical advice. Always consult a qualified healthcare professional for medical concerns or significant health deviations."*
* **Display Locations:**
  1. Main dashboard sticky banner.
  2. Predictive forecast and health risk assessment card.
  3. Exported clinical PDF reports header.
* **Priority:** Must Have (`M`)

### FR-16: Administrator User Account Management (Health Data Redaction)
* **Description:** The system shall let an administrator view and deactivate user accounts without seeing health data.
* **Priority:** Could Have (`C`)
* **Inputs:** Administrator authentication token, target user ID, status toggle.
* **Processing:** Queries `users` table for user IDs, names, emails, roles, creation dates, and active flags. **Health metrics, vitals, baselines, and anomalies are strictly excluded from query projection (NFR-04)**. Admin can toggle `is_active` between 1 and 0.
* **Outputs:** User governance table with zero clinical data.
* **Pre-conditions:** Authenticated user has `role = 'admin'`.
* **Post-conditions:** Deactivated user accounts are denied login access; reactivated accounts regain access (US-16).

---

## 4. Specific System Requirements: Non-Functional Requirements

| ID | Category | Requirement Specification | Verification Method & Criterion |
| :---: | :--- | :--- | :--- |
| **NFR-01** | **Security** | All data in transit shall be encrypted with TLS 1.2 or higher. | Verified via HTTPS protocol inspection and secure token transmission. |
| **NFR-02** | **Security** | Stored health data shall be encrypted at rest with AES-256. | Implemented via `AES-256-GCM` encryption on raw wearable payload strings stored in `health_metrics.raw_data_enc`. Verified via unit test inspecting ciphertext. |
| **NFR-03** | **Security** | Passwords shall be stored as salted hashes, and an account shall be locked for 15 minutes after 5 consecutive failed logins. | Implemented using PBKDF2-HMAC-SHA256 with 32-byte unique salts. Account lockout verified via `test_login_and_5_attempt_lockout_nfr03` in pytest (returns HTTP 423 Locked). |
| **NFR-04** | **Security** | Role-based access control (RBAC) shall ensure users see only their own data, doctors only shared data, and administrators no health data. | Verified via `test_doctor_share_and_revoke_fr12` and `test_admin_portal_privacy_and_account_toggle_fr16_nfr04`. |
| **NFR-05** | **Privacy** | Only the listed measurements (HR, RHR, Sleep, Steps) shall be collected, and a deleted user's data shall be permanently purged within 30 days. | Schema strictly restricts fields; account deletion initiates immediate cascade delete of health tables. Verified in `test_delete_account_and_login_denial_fr14`. |
| **NFR-06** | **Performance** | The dashboard shall load within 3 seconds with 30 days of data and 100 concurrent users. | Endpoint benchmarks on SQLite WAL mode return `/api/twin/dashboard` payloads in $< 45\text{ ms}$. |
| **NFR-07** | **Performance** | An anomaly alert shall be created within 5 minutes of new data being imported. | Ingestion pipeline executes anomaly evaluation synchronously upon sync completion ($< 200\text{ ms}$). |
| **NFR-08** | **Reliability** | The system shall be available 99% of the time during testing, and failed syncs shall be retried up to 3 times. | Connector implements exponential backoff retry loop ($N=3$). Verified via `test_wearable_sync_and_retry_resilience_nfr08`. |
| **NFR-09** | **Usability** | A first-time user shall be able to register and connect a wearable within 5 minutes, with plain-language results that work on mobile and desktop. | Measured through responsive single-page design and 2-click wearable connection flow. |
| **NFR-10** | **Accuracy** | The forecast error (mean absolute error) shall be lower than the naive baseline of using the previous day's value, on a time-ordered test set. | Verified mathematically in `test_7day_forecasting_and_nfr10_accuracy`: Model MAE is lower than Naive Baseline MAE on split test set. |
| **NFR-11** | **Maintainability** | The code shall be split into modules (wearable connector, data processing, models, API, dashboard) with at least 70% unit test coverage. | Verified via modular directory structure (`/auth`, `/database`, `/wearables`, `/data_processing`, `/ml_models`, `/reports`, `/api`, `/static`) and 18 passing unit tests. |
| **NFR-12** | **Compatibility** | The system shall work on the latest versions of Chrome, Edge, and Firefox. | Verified using responsive HTML5/Tailwind standards and standard ES6 web APIs. |

---

## 5. Agile Scrum Framework, User Stories & Acceptance Criteria

### 5.1 MoSCoW Prioritization Strategy
The system backlog was prioritized using the **MoSCoW** convention:
* **Must Have (12 Stories):** US-01, US-02, US-03, US-04, US-05, US-06, US-07, US-08, US-09, US-10, US-11, US-14, US-15.
* **Should Have (2 Stories):** US-12, US-13.
* **Could Have (1 Story):** US-16.

### 5.2 User Stories Catalog (US-01 through US-16)

```
US-01: Register and Log In (FR-01) [Must Have]
As a new user, I want to register and log in, so that only I can see my health data.
Acceptance Criteria:
  - Given a valid unused email and password >= 8 characters, when I register, then my account is created.
  - Given wrong credentials, when I log in, then access is denied.
  - Given I am logged out, when I open the dashboard address, then I am sent to the login page.

US-02: Give or Withdraw Consent (FR-02) [Must Have]
As a user, I want to give or withdraw consent for data collection, so that I stay in control of my data.
Acceptance Criteria:
  - Given I have not consented, when I try to connect a wearable, then the system asks for consent first.
  - Given I withdraw consent, when I confirm, then data collection stops immediately.
  - Given I open settings, when the page loads, then my consent status and date are shown.

US-03: Connect My Wearable (FR-03) [Must Have]
As a user, I want to connect and disconnect my wearable account, so that my data flows into my twin only when I allow it.
Acceptance Criteria:
  - Given I approve access on wearable platform, when I return, status shows Connected.
  - Given I deny access, when I return, status shows Not connected with explanation.
  - Given I disconnect, when new data is recorded, system does not import it.

US-04: Get My Data Automatically (FR-04) [Must Have]
As a user, I want my data to be imported automatically and on demand, so that I do not enter anything by hand.
Acceptance Criteria:
  - Given my wearable is connected, when 60 minutes pass, new data have been imported.
  - Given an import fails, when system retries, it tries up to 3 times and records failure.
  - Given I press Sync now, when import finishes, last-updated time changes.

US-05: Clean Data (FR-05) [Must Have]
As a user, I want the system to clean my data, so that errors do not give me wrong results.
Acceptance Criteria:
  - Given duplicate records, when processing finishes, only one copy is kept.
  - Given a heart rate outside 30 to 220 bpm, when processing runs, it is excluded from analysis.
  - Given missing days, when I view trends, those days are shown as missing (null), not zero.

US-06: Build My Baseline (FR-06) [Must Have]
As a user, I want the system to learn my normal pattern, so that results compare me only with myself.
Acceptance Criteria:
  - Given fewer than 14 days of data, when I open dashboard, I see how many days remain.
  - Given 14 days of valid data, when processing runs, my baseline is created.
  - Given new data arrive, when processing runs, my baseline is updated.

US-07: See My Twin Status (FR-07) [Must Have]
As a user, I want a dashboard comparing my latest values with my baseline, so that I see how I am doing at a glance.
Acceptance Criteria:
  - Given a baseline exists, each measurement is shown next to its baseline range.
  - Given a value is outside its range, when I view it, it is highlighted.
  - Given no data exist, when I open dashboard, a message explains how to connect a wearable.

US-08: View My Trends (FR-08) [Must Have]
As a user, I want 7-day and 30-day trend charts, so that I understand how my health changes over time.
Acceptance Criteria:
  - Given data exist, when I choose 7 or 30 days, chart shows exactly that period.
  - Given I tap a point, chart responds with date, value, and unit.
  - Given a chart loads, baseline range is drawn on it.

US-09: Detect Unusual Changes (FR-09) [Must Have]
As a user, I want the system to detect changes from my normal pattern, so that I notice possible problems early.
Acceptance Criteria:
  - Given a baseline exists, when a value deviates significantly, it is marked as an anomaly.
  - Given a value is within my range, no anomaly is created.
  - Given I open an anomaly, measurement, date, and baseline range are shown.

US-10: Receive Alerts (FR-10) [Must Have]
As a user, I want to receive alerts and see my alert history, so that I can react quickly.
Acceptance Criteria:
  - Given an anomaly is detected, in-app alert appears within 5 minutes.
  - Given email alerts enabled, when anomaly detected, I also receive an email.
  - Given alerts exist, when I open history, they are listed newest first.

US-11: See My Forecast and Risk (FR-11) [Must Have]
As a user, I want a 7-day forecast with a risk level and confidence, so that I can see where my health is heading.
Acceptance Criteria:
  - Given a baseline exists, sleep and resting heart rate are shown for the next 7 days.
  - Given a risk level is shown, measurements that caused it are listed.
  - Given the risk is high, I am advised to consult a medical professional.

US-12: Share with My Doctor (FR-12) [Should Have]
As a patient, I want to share my dashboard with my doctor and revoke it later, so that my doctor can support my care.
Acceptance Criteria:
  - Given I enter doctor's registered email, doctor gets read-only access.
  - Given I revoke access, when doctor opens my dashboard, access is denied.
  - Given I am a doctor with shared access, I cannot change any data.

US-13: Export a Report (FR-13) [Should Have]
As a user, I want to export a PDF summary, so that I can keep it or show it at an appointment.
Acceptance Criteria:
  - Given I have data, when I select Export, a PDF is downloaded.
  - Given I open PDF, it contains trends, alerts, risk level, and medical disclaimer.
  - Given there is no data, system says there is nothing to export.

US-14: Delete My Data (FR-14) [Must Have]
As a user, I want to delete my account and all my data, so that my information is removed when I stop using the system.
Acceptance Criteria:
  - Given I choose Delete account and confirm with password, account is deactivated.
  - Given deletion runs, all health data are permanently removed (NFR-05).
  - Given account is deleted, when I try to log in, access is denied.

US-15: See a Medical Disclaimer (FR-15) [Must Have]
As a user, I want a clear medical disclaimer, so that I understand the system is not a diagnosis.
Acceptance Criteria:
  - Given I open dashboard, disclaimer is visible.
  - Given a forecast or risk level is shown, disclaimer appears with it.
  - Given I open a PDF report, disclaimer is included.

US-16: Manage Accounts (FR-16) [Could Have]
As an administrator, I want to view and deactivate user accounts, so that I can handle misuse and support requests.
Acceptance Criteria:
  - Given I am logged in as administrator, I see names, emails, and status but no health data.
  - Given I deactivate an account, when that user logs in, access is denied.
  - Given I reactivate an account, when that user logs in, access works again.
```

### 5.3 Sprint Execution Mapping (Sprints 1 through 5)
* **Sprint 1 (Weeks 1–2):** Authentication, Consent Lifecycle & Ingestion (`US-01`, `US-02`, `US-03`, `US-04`).
* **Sprint 2 (Weeks 3–4):** Data Cleaning, 14-Day Baseline Engine & Anomaly Detection (`US-05`, `US-06`, `US-09`).
* **Sprint 3 (Weeks 5–6):** Digital Twin Dashboard, 7d/30d Trends & Alerting Subsystem (`US-07`, `US-08`, `US-10`).
* **Sprint 4 (Weeks 7–8):** 7-Day ML Predictive Forecasting, Health Risk Engine & PDF Report Export (`US-11`, `US-13`).
* **Sprint 5 (Weeks 9–10):** Doctor Collaboration Portal, Account Deletion, Medical Disclaimer & Admin Governance (`US-12`, `US-14`, `US-15`, `US-16`).

---

## 6. System Architecture & UML Modeling Diagrams

### 6.1 Layered System Architecture Diagram
![Layered Architecture Diagram](diagrams/architecture_diagram.png)
*Figure 6.1: Four-Tier Layered Architecture of the Digital Twin for Personal Health.*

The architecture is divided into four distinct layers:
1. **Presentation Layer (SPA):** Patient Dashboard, Doctor Review Portal, Administrator Console built with HTML5, Tailwind CSS, Chart.js, and ES6 JavaScript.
2. **API Gateway & Security Layer:** FastAPI application server hosting modular REST routers, enforcing JWT authentication, PBKDF2 salted password hashing, 15-minute brute-force lockout, and RBAC permissions.
3. **Data Processing & ML Pipeline:** Data Cleaner (deduplication & range filtering), Personal Baseline Engine (14-day calibration), Z-score Anomaly Detector, and 7-Day Predictive Forecaster (autoregressive Ridge regression).
4. **Data Persistence & Encryption Layer:** SQLite3 relational database operating in WAL mode with field-level AES-256-GCM encryption for stored health metrics (NFR-02).

---

### 6.2 UML Use Case Diagram
![UML Use Case Diagram](diagrams/use_case_diagram.png)
*Figure 6.2: UML Use Case Diagram showing actors and system boundary.*

* **Actors:** Patient / User, Doctor / Clinician, System Administrator, and external Wearables API.
* **Core Use Cases:** Register/Authenticate, Manage Consent, Connect Wearable, Ingest & Clean Telemetry, View Digital Twin & Baselines, View 7d/30d Trends, Receive Anomaly Alerts, View 7-Day Forecast & Risk, Share Twin with Doctor (Read-Only), Export PDF Summary, and Deactivate/Reactivate Accounts.

---

### 6.3 Entity-Relationship Diagram (ERD) & Relational Schema
![Entity-Relationship Diagram](diagrams/erd_diagram.png)
*Figure 6.3: Relational Database Schema & Entity Relationships.*

#### Relational Data Dictionary
* **`users`:** `id` (PK), `name`, `email` (Unique), `password_hash` (Salted PBKDF2), `role` (`user`, `doctor`, `admin`), `is_active`, `failed_login_count`, `lockout_until`, `created_at`, `deleted_at`.
* **`consents`:** `id` (PK), `user_id` (FK), `has_consented` (Boolean), `consent_date`, `withdrawn_date`.
* **`wearable_connections`:** `id` (PK), `user_id` (FK), `provider`, `device_name`, `access_token_enc` (AES-256 encrypted), `is_connected`, `last_sync_time`, `sync_status`, `failed_attempts`.
* **`health_metrics`:** `id` (PK), `user_id` (FK), `timestamp`, `date_str`, `heart_rate`, `resting_heart_rate`, `sleep_duration`, `steps`, `is_cleaned`, `is_missing`, `raw_data_enc` (AES-256 encrypted payload).
* **`personal_baselines`:** `id` (PK), `user_id` (FK), `days_accumulated`, `is_established` (Boolean), `avg_heart_rate`, `hr_min`, `hr_max`, `avg_resting_hr`, `rhr_min`, `rhr_max`, `avg_sleep_hours`, `sleep_min`, `sleep_max`, `avg_steps`, `steps_min`, `steps_max`, `last_calculated`.
* **`anomalies`:** `id` (PK), `user_id` (FK), `metric_name`, `observed_value`, `expected_range`, `deviation_score`, `severity` (`Mild`, `Moderate`, `High`), `timestamp`.
* **`alerts`:** `id` (PK), `user_id` (FK), `anomaly_id` (FK), `message`, `alert_type`, `is_read`, `email_sent`, `created_at`.
* **`doctor_shares`:** `id` (PK), `patient_id` (FK), `doctor_email`, `is_active`, `created_at`, `revoked_at`.
* **`user_settings`:** `user_id` (PK/FK), `email_alerts_enabled`.

---

### 6.4 End-to-End Sequence Diagram
![Sequence Diagram](diagrams/sequence_diagram.png)
*Figure 6.4: Sequence diagram for Ingestion, Cleaning, Baseline Calibration, and Anomaly Alerting.*

Illustrates the end-to-end control flow:
1. User logs in and receives a JWT session token.
2. User or background scheduler triggers `POST /api/wearables/sync`.
3. Wearables connector queries raw sensor streams from external provider.
4. Data cleaner performs deduplication and 30–220 bpm physiological filtering.
5. Encrypted payload is stored at rest via AES-256-GCM.
6. Baseline engine checks 14-day accumulation threshold.
7. Anomaly detector evaluates Z-scores against personal baseline boundaries.
8. If deviation detected, anomaly record is saved and an in-app alert is dispatched.
9. Dashboard displays updated twin status and highlights deviations.

---

### 6.5 Data Flow Diagram (DFD Level 1)
![Data Flow Diagram](diagrams/data_flow_diagram.png)
*Figure 6.5: Data Flow Diagram (DFD Level 1).*

Depicts processes `P1.0` (Consent & Wearables Ingestion), `P2.0` (Data Cleaning & Validation Engine), `P3.0` (Baseline Learner & Anomaly Detection), and `P4.0` (Trend Analytics & 7-Day Risk Forecaster) interacting with data store `D1` (Encrypted Health Store).

---

### 6.6 Digital Twin State Machine Diagram
![State Machine Diagram](diagrams/state_machine_diagram.png)
*Figure 6.6: State Machine Lifecycle of the Personal Health Digital Twin.*

Captures state transitions across the twin lifecycle:
* `UNINITIALIZED` $\rightarrow$ (Grant Consent & Connect Wearable) $\rightarrow$ `CALIBRATING_BASELINE` (Days 1–13).
* `CALIBRATING_BASELINE` $\rightarrow$ (Accumulate 14 Valid Days) $\rightarrow$ `ACTIVE_TWIN_NORMAL` (Days $\ge 14$).
* `ACTIVE_TWIN_NORMAL` $\rightarrow$ (Significant Deviation Detected) $\rightarrow$ `ANOMALY_DETECTED`.
* `ACTIVE_TWIN_NORMAL` / `ANOMALY_DETECTED` $\rightarrow$ (7-Day Forecast Risk = HIGH) $\rightarrow$ `HIGH_RISK_ALERT`.
* Any state $\rightarrow$ (User Requests Deletion) $\rightarrow$ Final Terminated State (Account & Data Purged).

---

## 7. Requirements Traceability Matrix (RTM)

The Requirements Traceability Matrix demonstrates bidirectional traceability from User Stories to Functional Requirements, Non-Functional Requirements, Sprints, and Automated Test Suites:

| User Story | Functional Req | Non-Functional Req | Sprint | Implementing Module | Automated Pytest Suite | Status |
| :---: | :---: | :---: | :---: | :--- | :--- | :---: |
| **US-01** | FR-01 | NFR-01, NFR-03, NFR-04 | Sprint 1 | `app/api/routes_auth.py` | `tests/test_auth.py` | **VERIFIED** |
| **US-02** | FR-02 | NFR-05 | Sprint 1 | `app/api/routes_consent.py` | `tests/test_wearables_sync.py` | **VERIFIED** |
| **US-03** | FR-03 | NFR-02, NFR-08 | Sprint 1 | `app/wearables/connector.py` | `tests/test_wearables_sync.py` | **VERIFIED** |
| **US-04** | FR-04 | NFR-08 | Sprint 1 | `app/wearables/connector.py` | `tests/test_wearables_sync.py` | **VERIFIED** |
| **US-05** | FR-05 | NFR-11 | Sprint 2 | `app/data_processing/cleaner.py` | `tests/test_data_processing.py` | **VERIFIED** |
| **US-06** | FR-06 | NFR-11 | Sprint 2 | `app/ml_models/baseline_engine.py` | `tests/test_baseline.py` | **VERIFIED** |
| **US-07** | FR-07 | NFR-06, NFR-09 | Sprint 3 | `app/api/routes_twin.py` | `tests/test_baseline.py` | **VERIFIED** |
| **US-08** | FR-08 | NFR-06, NFR-12 | Sprint 3 | `app/api/routes_twin.py`, `charts.js` | `tests/test_baseline.py` | **VERIFIED** |
| **US-09** | FR-09 | NFR-07, NFR-11 | Sprint 2 | `app/ml_models/anomaly_detector.py`| `tests/test_anomaly_and_forecasting.py` | **VERIFIED** |
| **US-10** | FR-10 | NFR-07 | Sprint 3 | `app/api/routes_alerts.py` | `tests/test_anomaly_and_forecasting.py` | **VERIFIED** |
| **US-11** | FR-11 | NFR-10, NFR-11 | Sprint 4 | `app/ml_models/forecaster.py` | `tests/test_anomaly_and_forecasting.py` | **VERIFIED** |
| **US-12** | FR-12 | NFR-04 | Sprint 5 | `app/api/routes_doctor.py` | `tests/test_doctor_and_admin.py` | **VERIFIED** |
| **US-13** | FR-13 | NFR-05 | Sprint 4 | `app/reports/pdf_generator.py` | `tests/test_pdf_report.py` | **VERIFIED** |
| **US-14** | FR-14 | NFR-05 | Sprint 5 | `app/api/routes_auth.py` | `tests/test_auth.py` | **VERIFIED** |
| **US-15** | FR-15 | NFR-09 | Sprint 5 | UI / Reports / PDF | `tests/test_pdf_report.py` | **VERIFIED** |
| **US-16** | FR-16 | NFR-04 | Sprint 5 | `app/api/routes_admin.py` | `tests/test_doctor_and_admin.py` | **VERIFIED** |

---

## 8. Verification, Validation & Quality Assurance

To confirm that the project runs correctly and adheres strictly to specification:
* **Automated Test Automation:** 18 comprehensive unit and integration tests executed using `pytest`.
* **Accuracy Verification (NFR-10):** The 7-day predictive time-series forecaster was benchmarked on time-ordered test splits, confirming that the machine learning model achieves a lower Mean Absolute Error (MAE) than the naive baseline of using the previous day's value.
* **Security Verification (NFR-03 & NFR-04):** Lockout enforcement after 5 failed login attempts and strict data redaction for administrator accounts were verified by automated integration tests.
* **Clinical Export Integrity (FR-13 & FR-15):** PDF generation was programmatically verified to render multi-page clinical reports complete with patient profiles, baseline tables, trend summaries, anomaly logs, 7-day forecasts, and mandatory medical disclaimers.

---
*End of Software Requirements Specification (SRS) - Digital Twin for Personal Health*
