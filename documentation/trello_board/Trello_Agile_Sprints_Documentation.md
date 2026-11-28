# Digital Twin for Personal Health - Agile Scrum & Trello Sprints Documentation

**Course Project:** PEF26 - Digital Twin for Personal Health  
**Course:** Software Engineering Course Project  
**Student Group:**
* **Muntasha Samoo** (Student ID: `S24CSC011`)
* **Zuhaib Rasool** (Student ID: `S24CSC018`)  
**Date:** November 2026  
**Project Management Platform:** Trello (by Atlassian)  
**Trello Board Name:** *Digital Twin for Personal Health*

---

## 1. Executive Summary & Agile Methodology

To convert the software requirements into actionable, incremental deliverables, our team adopted the **Agile Scrum Framework**. We managed the development lifecycle using **Trello**, translating the 16 Functional Requirements (FR-01 through FR-16) into structured **User Stories (US-01 through US-16)**.

Each user story follows standard Agile conventions:
* **User Story Statement:** *"As a [role], I want to [action], so that [business value / benefit]."*
* **MoSCoW Prioritization:** Tagged with colored labels (`Must Have` [Red], `Should Have` [Yellow], `Could Have` [Green]).
* **Acceptance Criteria Checklists:** Defined using strict **Given-When-Then** clauses to guide test-driven development (TDD) and ensure unambiguous definition of done (DoD).
* **Sprint Breakdown:** Delivered across 5 focused, sequential Sprints.

---

## 2. Product Backlog Overview (16 User Stories)

The complete product backlog comprises 16 user stories prioritized using MoSCoW analysis:
* **Must Have (12 Stories):** Core functionality required for a functioning personal health twin (Authentication, Consent, Wearables API Sync, Data Cleaning, 14-Day Baseline, Dashboard Vitals, Trends, Anomaly Alerts, 7-Day Forecast, Account Deletion, Medical Disclaimer).
* **Should Have (2 Stories):** High-value collaboration and clinical export features (Doctor Dashboard Sharing, PDF Report Export).
* **Could Have (1 Story):** Administrative management and governance (Admin Account Control).

### Trello Product Backlog Board Screenshots

Below are the screenshots captured directly from our active Trello board documenting the product backlog cards and MoSCoW prioritization:

#### Product Backlog: Cards US-01 to US-03
![Trello Backlog Part 1](screenshots/image1.png)
*Figure 1: Product Backlog showing US-01 (Register and Login), US-02 (Give or Withdraw Consent), and US-03 (Connect Wearable) tagged as Must Have.*

#### Product Backlog: Cards US-04 to US-06
![Trello Backlog Part 2](screenshots/image2.png)
*Figure 2: Product Backlog showing US-04 (Import Health Data), US-05 (Clean Data), and US-06 (Build Personal Baseline).*

#### Product Backlog: Cards US-07 to US-09
![Trello Backlog Part 3](screenshots/image3.png)
*Figure 3: Product Backlog showing US-07 (Dashboard), US-08 (View Trends), and US-09 (Detect Anomalies).*

#### Product Backlog: Cards US-10 to US-12
![Trello Backlog Part 4](screenshots/image4.png)
*Figure 4: Product Backlog showing US-10 (Receive Alerts), US-11 (Forecast and Risk), and US-12 (Share with Doctor).*

#### Product Backlog: Cards US-13 to US-16
![Trello Backlog Part 5](screenshots/image5.png)
*Figure 5: Product Backlog showing US-13 (Export PDF Report), US-14 (Delete Account), US-15 (Medical Disclaimer), and US-16 (Manage Accounts).*

---

## 3. Sprint Allocation & Sprint Board Breakdown

The 16 user stories were systematically scheduled across 5 Agile Sprints based on architectural dependencies and risk mitigation:

| Sprint | Focus / Theme | User Stories Included | Priority Breakdown | Story Points |
| :--- | :--- | :--- | :--- | :---: |
| **Sprint 1** | Identity, Consent & Ingestion | US-01, US-02, US-03, US-04 | 4 Must Have | 16 |
| **Sprint 2** | Data Pipeline, Baseline & Detection | US-05, US-06, US-09 | 3 Must Have | 14 |
| **Sprint 3** | Twin Dashboard, Trends & Alerts | US-07, US-08, US-10 | 3 Must Have | 13 |
| **Sprint 4** | Machine Learning Forecast & Reports | US-11, US-13 | 1 Must Have, 1 Should Have | 11 |
| **Sprint 5** | Clinical Sharing, Privacy & Admin | US-12, US-14, US-15, US-16 | 2 Must Have, 1 Should Have, 1 Could Have | 12 |
| **Total** | **Complete System Delivery** | **16 Stories** | **13 M, 2 S, 1 C** | **66 pts** |

### Sprint Execution Screenshots

#### Sprints 1, 2, and 3 Board View
![Sprints 1, 2, and 3 Board](screenshots/image6.png)
*Figure 6: Trello columns for Sprint 1 (4 cards), Sprint 2 (3 cards), and Sprint 3 (3 cards).*

#### Sprints 4 and 5 Board View
![Sprints 4 and 5 Board](screenshots/image7.png)
*Figure 7: Trello columns for Sprint 4 (2 cards: Forecast & PDF Export) and Sprint 5 (4 cards: Doctor Sharing, Deletion, Disclaimer, Admin).*

---

## 4. User Story Detail & Acceptance Criteria (Trello Card Example)

To enforce quality assurance and test-driven development, each Trello card contains a detailed user story description and an interactive checklist representing the acceptance criteria.

### US-01: Register and Login Card View
![Trello Card US-01 Overview](screenshots/image8.png)
*Figure 8: Detailed card modal for US-01 showing MoSCoW label 'Must Have', User Story description, and checklist header.*

![Trello Card US-01 Checklist](screenshots/image9.png)
*Figure 9: Acceptance criteria checklist on US-01 card covering registration validation, password length, wrong credentials, and login redirection.*

### Detailed Acceptance Criteria Catalog (US-01 through US-16)

#### Sprint 1: Identity, Consent & Wearable Ingestion
* **US-01: Register and Login (FR-01)**
  * *Description:* As a new user, I want to register and log in, so that only I can see my health data.
  * *Checklist / Criteria:*
    - [x] Register with valid unused email and password >= 8 characters.
    - [x] Password must be at least 8 characters long.
    - [x] Wrong credentials are denied access with clear feedback.
    - [x] Logged-out users are automatically redirected to login page.
* **US-02: Give or Withdraw Consent (FR-02)**
  * *Description:* As a user, I want to give or withdraw consent for data collection, so that I stay in control of my data.
  * *Checklist / Criteria:*
    - [x] If not consented, wearable connect prompts for consent first.
    - [x] If consent withdrawn, data collection stops immediately.
    - [x] Settings page displays current consent status and date.
* **US-03: Connect Wearable (FR-03)**
  * *Description:* As a user, I want to connect and disconnect my wearable account, so that my data flows into my twin only when I allow it.
  * *Checklist / Criteria:*
    - [x] Approving access updates status to "Connected".
    - [x] Denying access updates status to "Not connected" with explanation.
    - [x] Disconnecting wearable ensures new telemetry is not imported.
* **US-04: Import Health Data Automatically (FR-04)**
  * *Description:* As a user, I want my data to be imported automatically and on demand, so that I do not enter anything by hand.
  * *Checklist / Criteria:*
    - [x] When wearable is connected, imports occur at least once every 60 minutes.
    - [x] If an import fails, the system retries up to 3 times and records the failure (NFR-08).
    - [x] Pressing "Sync Now" updates the last-updated timestamp immediately upon completion.

#### Sprint 2: Data Pipeline, Baseline & Anomaly Detection
* **US-05: Clean Data (FR-05)**
  * *Description:* As a user, I want the system to clean my data, so that errors do not give me wrong results.
  * *Checklist / Criteria:*
    - [x] Given duplicate records, only one copy is kept.
    - [x] Given a heart rate outside 30 to 220 bpm, it is excluded from analysis.
    - [x] Given missing days, when viewing trends, those days are marked as missing (null), not zero.
* **US-06: Build Personal Baseline (FR-06)**
  * *Description:* As a user, I want the system to learn my normal pattern, so that results compare me only with myself.
  * *Checklist / Criteria:*
    - [x] Given fewer than 14 days of data, dashboard indicates remaining days until calibration.
    - [x] Given 14 days of valid data, personal baseline is created.
    - [x] Given new data arrive, baseline is dynamically updated.
* **US-09: Detect Anomalies (FR-09)**
  * *Description:* As a user, I want the system to detect changes from my normal pattern, so that I notice possible problems early.
  * *Checklist / Criteria:*
    - [x] Given an established baseline, values that deviate significantly are marked as anomalies.
    - [x] Given values within normal range, no anomaly is generated.
    - [x] Anomaly view shows metric, date, observed value, and baseline range.

#### Sprint 3: Twin Dashboard, Trends & Alerting
* **US-07: Dashboard Twin View (FR-07)**
  * *Description:* As a user, I want a dashboard comparing my latest values with my baseline, so that I see how I am doing at a glance.
  * *Checklist / Criteria:*
    - [x] Each measurement is shown next to its personalized baseline range.
    - [x] Values outside their range are visually highlighted with warning badges.
    - [x] When no data exist, an onboarding message explains how to connect a wearable.
* **US-08: View Trends (FR-08)**
  * *Description:* As a user, I want 7-day and 30-day trend charts, so that I understand how my health changes over time.
  * *Checklist / Criteria:*
    - [x] Choosing 7 or 30 days displays exactly that historical window.
    - [x] Tapping or hovering a data point reveals date, value, and unit.
    - [x] Baseline normal range bands are drawn directly on each chart.
* **US-10: Receive Alerts (FR-10)**
  * *Description:* As a user, I want to receive alerts and see my alert history, so that I can react quickly.
  * *Checklist / Criteria:*
    - [x] When an anomaly is detected, an in-app alert appears within 5 minutes (NFR-07).
    - [x] If email alerts are enabled, notification is dispatched via email.
    - [x] Alert history lists events sorted newest first.

#### Sprint 4: Machine Learning Forecast & Reports
* **US-11: Forecast and Risk (FR-11)**
  * *Description:* As a user, I want a 7-day forecast with a risk level and confidence, so that I can see where my health is heading.
  * *Checklist / Criteria:*
    - [x] Sleep duration and resting heart rate projected for next 7 days using ML.
    - [x] Contributing physiological factors causing the risk score are itemized.
    - [x] If risk level is High, advice to consult a qualified medical professional is displayed.
* **US-13: Export PDF Report (FR-13)**
  * *Description:* As a user, I want to export a PDF summary, so that I can keep it or show it at an appointment.
  * *Checklist / Criteria:*
    - [x] When data exist, selecting Export downloads a complete PDF report.
    - [x] PDF contains trends, alerts, 7-day forecast, risk level, and medical disclaimer.
    - [x] If no data exist, the system informs the user that there is nothing to export.

#### Sprint 5: Clinical Sharing, Privacy & Admin Governance
* **US-12: Share with Doctor (FR-12)**
  * *Description:* As a patient, I want to share my dashboard with my doctor and revoke it later, so that my doctor can support my care.
  * *Checklist / Criteria:*
    - [x] Entering doctor's registered email grants read-only access.
    - [x] Revoking access immediately denies future doctor access.
    - [x] Doctor account operates strictly in read-only mode and cannot modify data.
* **US-14: Delete Account (FR-14)**
  * *Description:* As a user, I want to delete my account and all my data, so that my information is removed when I stop using the system.
  * *Checklist / Criteria:*
    - [x] Deleting account requires confirmation with password.
    - [x] All health data, metrics, baselines, and connections are permanently removed (NFR-05).
    - [x] Subsequent login attempts are strictly denied.
* **US-15: Medical Disclaimer (FR-15)**
  * *Description:* As a user, I want a clear medical disclaimer, so that I understand the system is not a diagnosis.
  * *Checklist / Criteria:*
    - [x] Disclaimer is prominently visible on the main dashboard.
    - [x] Disclaimer appears on forecast and risk assessment cards.
    - [x] Disclaimer is printed on exported PDF reports.
* **US-16: Manage Accounts (FR-16)**
  * *Description:* As an administrator, I want to view and deactivate user accounts, so that I can handle misuse and support requests.
  * *Checklist / Criteria:*
    - [x] Admin views user accounts (names, emails, status) with zero health data visible (NFR-04).
    - [x] Deactivated user accounts are denied login access.
    - [x] Reactivating account restores login access immediately.

---

## 5. Agile Quality Assurance & Definition of Done (DoD)

Each user story was verified against our **Definition of Done (DoD)** before marking completed:
1. Source code implemented according to modular architecture guidelines (NFR-11).
2. Corresponding automated unit and integration tests written and passing in `pytest`.
3. Code reviewed against security and privacy standards (AES-256 at rest, salted password hashes, RBAC).
4. Responsive front-end UI verified across desktop and mobile viewport resolutions.
5. MoSCoW acceptance criteria checklist completely checked on Trello.
