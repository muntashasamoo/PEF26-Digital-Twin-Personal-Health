"""
Generates an executive, academic PowerPoint presentation (.pptx)
for the Digital Twin for Personal Health project.
Course: Software Engineering Course Project (PEF26)
Group: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Colors
    c_navy = RGBColor(15, 23, 42)       # Slate 900
    c_blue = RGBColor(37, 99, 235)      # Blue 600
    c_teal = RGBColor(13, 148, 136)     # Teal 600
    c_white = RGBColor(255, 255, 255)
    c_gray = RGBColor(100, 116, 139)    # Slate 500
    c_light_bg = RGBColor(248, 250, 252)# Slate 50
    c_card_bg = RGBColor(255, 255, 255)
    c_border = RGBColor(226, 232, 240)  # Slate 200

    def add_header(slide, title_text, category_text="SOFTWARE ENGINEERING COURSE PROJECT (PEF26)"):
        # Header banner
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.1))
        tf = header_box.text_frame
        tf.word_wrap = True
        
        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = c_blue

        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = c_navy

    # ---------------- SLIDE 1: TITLE SLIDE ----------------
    slide1 = prs.slides.add_slide(blank_layout)
    bg1 = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = c_navy
    bg1.line.color.rgb = c_navy

    # Title box
    tbox = slide1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.5))
    tf1 = tbox.text_frame
    tf1.word_wrap = True

    p0 = tf1.paragraphs[0]
    p0.text = "COURSE PROJECT FINAL PRESENTATION (PEF26)"
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(96, 165, 250) # Light blue

    p1 = tf1.add_paragraph()
    p1.text = "Digital Twin for Personal Health"
    p1.font.size = Pt(36)
    p1.font.bold = True
    p1.font.color.rgb = c_white
    p1.space_before = Pt(8)

    p2 = tf1.add_paragraph()
    p2.text = "An AI-Powered Personal Health Modeling, Anomaly Detection & Predictive Decision-Support System"
    p2.font.size = Pt(16)
    p2.font.color.rgb = RGBColor(203, 213, 225)
    p2.space_before = Pt(10)

    # Student metadata card
    mcard = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(5.0), Inches(11.3), Inches(1.6))
    mcard.fill.solid()
    mcard.fill.fore_color.rgb = RGBColor(30, 41, 59)
    mcard.line.color.rgb = RGBColor(51, 65, 85)
    
    mtf = mcard.text_frame
    mtf.word_wrap = True
    mp1 = mtf.paragraphs[0]
    mp1.text = "PROJECT AUTHORS & GROUP DETAILS:"
    mp1.font.size = Pt(11)
    mp1.font.bold = True
    mp1.font.color.rgb = RGBColor(147, 197, 253)

    mp2 = mtf.add_paragraph()
    mp2.text = "• Muntasha Samoo (Student ID: S24CSC011)        • Zuhaib Rasool (Student ID: S24CSC018)"
    mp2.font.size = Pt(14)
    mp2.font.bold = True
    mp2.font.color.rgb = c_white
    mp2.space_before = Pt(6)

    # ---------------- SLIDE 2: PROBLEM STATEMENT & MARKET GAP ----------------
    slide2 = prs.slides.add_slide(blank_layout)
    add_header(slide2, "Problem Statement & Commercial Market Gap Analysis")

    # Card 1: The Problem
    c1 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    c1.fill.solid()
    c1.fill.fore_color.rgb = c_white
    c1.line.color.rgb = c_border
    tf_c1 = c1.text_frame
    tf_c1.word_wrap = True
    p = tf_c1.paragraphs[0]
    p.text = "Current Limitations in Consumer Wearables"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = c_blue

    points_c1 = [
        "Descriptive Only: Existing wearables report retrospective history rather than personal future predictions.",
        "Subscription Paywalls: Advanced metrics and AI coaching locked behind $5.99/mo to $99.99/yr fees.",
        "Proprietary Hardware Lock-In: Requires buying specialized sensors ($299+ Oura, WHOOP).",
        "Generic Norms: Compares individuals against population averages rather than their own physiological baselines.",
        "Privacy Concerns: Health telemetry monetization by commercial cloud ecosystems."
    ]
    for pt in points_c1:
        p = tf_c1.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(11)
        p.font.color.rgb = c_navy
        p.space_before = Pt(8)

    # Card 2: Five Studied Platforms
    c2 = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    c2.fill.solid()
    c2.fill.fore_color.rgb = c_white
    c2.line.color.rgb = c_border
    tf_c2 = c2.text_frame
    tf_c2.word_wrap = True
    p = tf_c2.paragraphs[0]
    p.text = "Commercial Benchmarks Studied (Literature Review)"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = c_teal

    benchmarks = [
        ("Twin Health", "High clinical cost ($1,200-$3,000/yr), locked to diabetes only."),
        ("Oura Ring", "Paid membership required ($69.99/yr), black-box readiness score."),
        ("Google Health Coach", "Gemini features gated behind Fitbit Premium ($99.99/yr)."),
        ("WHOOP 4.0", "Mandatory subscription ($239/yr), locked API telemetry access."),
        ("Apple Health", "iOS ecosystem exclusive, no predictive machine learning model.")
    ]
    for name, lim in benchmarks:
        p = tf_c2.add_paragraph()
        p.text = f"• {name}: {lim}"
        p.font.size = Pt(11)
        p.font.color.rgb = c_navy
        p.space_before = Pt(8)

    # ---------------- SLIDE 3: PROPOSED SOLUTION & ARCHITECTURE ----------------
    slide3 = prs.slides.add_slide(blank_layout)
    add_header(slide3, "Proposed Solution: Multi-Tier Layered Architecture")

    # Insert Architecture Diagram Image if available
    img_path = r"documentation\diagrams\architecture_diagram.png"
    if os.path.exists(img_path):
        slide3.shapes.add_picture(img_path, Inches(0.8), Inches(1.6), width=Inches(8.2))
    
    # Side card highlighting pillars
    sc = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.3), Inches(1.6), Inches(3.2), Inches(5.2))
    sc.fill.solid()
    sc.fill.fore_color.rgb = c_white
    sc.line.color.rgb = c_blue
    stf = sc.text_frame
    stf.word_wrap = True
    p = stf.paragraphs[0]
    p.text = "Architectural Pillars"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = c_blue

    pillars = [
        "1. Presentation Layer:\nResponsive SPA (Tailwind CSS, Chart.js, HTML5/ES6).",
        "2. API Gateway:\nFastAPI async server, JWT auth, RBAC permissions.",
        "3. ML Pipeline:\n14-Day Baseline, Z-score Anomaly, 7-Day Ridge Forecast.",
        "4. Cryptographic Storage:\nSQLite WAL mode with AES-256-GCM field encryption.",
        "5. Clinical PDF Reports:\nReportLab on-demand multi-page summary compilation."
    ]
    for pil in pillars:
        p = stf.add_paragraph()
        p.text = pil
        p.font.size = Pt(10)
        p.font.color.rgb = c_navy
        p.space_before = Pt(8)

    # ---------------- SLIDE 4: FUNCTIONAL REQUIREMENTS ----------------
    slide4 = prs.slides.add_slide(blank_layout)
    add_header(slide4, "Functional Requirements Implementation (FR-01 to FR-16)")

    # 3 columns of cards
    col_w = Inches(3.6)
    c_y = Inches(1.6)
    c_h = Inches(5.2)

    # Col 1: Ingestion & Baseline
    box1 = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), c_y, col_w, c_h)
    box1.fill.solid(); box1.fill.fore_color.rgb = c_white; box1.line.color.rgb = c_border
    tf_b1 = box1.text_frame; tf_b1.word_wrap = True
    p = tf_b1.paragraphs[0]; p.text = "Ingestion & Baselines"; p.font.size = Pt(12); p.font.bold = True; p.font.color.rgb = c_blue
    frs1 = [
        "FR-01: Auth & Login Required",
        "FR-02: Consent Lifecycle (Withdrawal)",
        "FR-03: Wearables API Connector",
        "FR-04: Auto 60-min & On-Demand Sync",
        "FR-05: Deduplication & HR Range Clean",
        "FR-06: 14-Day Minimum Baseline"
    ]
    for f in frs1:
        p = tf_b1.add_paragraph(); p.text = f"• {f}"; p.font.size = Pt(10); p.space_before = Pt(8)

    # Col 2: Analytics & Alerts
    box2 = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(4.8), c_y, col_w, c_h)
    box2.fill.solid(); box2.fill.fore_color.rgb = c_white; box2.line.color.rgb = c_border
    tf_b2 = box2.text_frame; tf_b2.word_wrap = True
    p = tf_b2.paragraphs[0]; p.text = "Analytics & Alerts"; p.font.size = Pt(12); p.font.bold = True; p.font.color.rgb = c_teal
    frs2 = [
        "FR-07: Twin Vitals vs Baseline",
        "FR-08: 7d/30d Interactive Trends",
        "FR-09: Z-score Anomaly Detection",
        "FR-10: In-App Alerts (<5 min) & Email",
        "FR-11: 7-Day ML Forecast & Risk"
    ]
    for f in frs2:
        p = tf_b2.add_paragraph(); p.text = f"• {f}"; p.font.size = Pt(10); p.space_before = Pt(8)

    # Col 3: Collaboration & Governance
    box3 = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.8), c_y, col_w, c_h)
    box3.fill.solid(); box3.fill.fore_color.rgb = c_white; box3.line.color.rgb = c_border
    tf_b3 = box3.text_frame; tf_b3.word_wrap = True
    p = tf_b3.paragraphs[0]; p.text = "Clinical Sharing & Governance"; p.font.size = Pt(12); p.font.bold = True; p.font.color.rgb = RGBColor(147, 51, 234)
    frs3 = [
        "FR-12: Doctor Portal (Read-Only)",
        "FR-13: PDF Summary Report Export",
        "FR-14: Account Deletion (Cascade Purge)",
        "FR-15: Mandatory Medical Disclaimer",
        "FR-16: Admin User Control (Redacted)"
    ]
    for f in frs3:
        p = tf_b3.add_paragraph(); p.text = f"• {f}"; p.font.size = Pt(10); p.space_before = Pt(8)

    # ---------------- SLIDE 5: AGILE SCRUM & TRELLO SPRINTS ----------------
    slide5 = prs.slides.add_slide(blank_layout)
    add_header(slide5, "Agile Scrum Framework & Trello Sprints Breakdown")

    # Embed Trello Board Screenshot if available
    img_trello = r"documentation\trello_board\screenshots\image6.png"
    if os.path.exists(img_trello):
        slide5.shapes.add_picture(img_trello, Inches(0.8), Inches(1.6), width=Inches(6.8))

    # Sprints card
    sp_card = slide5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.9), Inches(1.6), Inches(4.6), Inches(5.2))
    sp_card.fill.solid(); sp_card.fill.fore_color.rgb = c_white; sp_card.line.color.rgb = c_blue
    tf_sp = sp_card.text_frame; tf_sp.word_wrap = True
    p = tf_sp.paragraphs[0]; p.text = "Agile Sprints Execution (16 Stories)"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = c_blue

    sprints = [
        ("Sprint 1 (Weeks 1-2)", "Auth, Consent, Wearables API (US-01 to US-04)"),
        ("Sprint 2 (Weeks 3-4)", "Data Cleaning, 14-Day Baseline, Anomalies (US-05, 06, 09)"),
        ("Sprint 3 (Weeks 5-6)", "Twin Dashboard, 7d/30d Trends, Alerts (US-07, 08, 10)"),
        ("Sprint 4 (Weeks 7-8)", "7-Day ML Forecast, Risk & PDF Reports (US-11, 13)"),
        ("Sprint 5 (Weeks 9-10)", "Doctor Sharing, Deletion, Disclaimer, Admin (US-12, 14, 15, 16)")
    ]
    for sname, sdesc in sprints:
        p = tf_sp.add_paragraph(); p.text = f"• {sname}: {sdesc}"; p.font.size = Pt(9.5); p.space_before = Pt(7)

    # ---------------- SLIDE 6: MACHINE LEARNING & PREDICTION ----------------
    slide6 = prs.slides.add_slide(blank_layout)
    add_header(slide6, "Machine Learning Engine: Personal Baseline & 7-Day Forecasting")

    # Left card: 14-Day Baseline
    ml_left = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    ml_left.fill.solid(); ml_left.fill.fore_color.rgb = c_white; ml_left.line.color.rgb = c_border
    tf_ml1 = ml_left.text_frame; tf_ml1.word_wrap = True
    p = tf_ml1.paragraphs[0]; p.text = "14-Day Baseline & Anomaly Detection"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = c_blue

    ml1_pts = [
        "14-Day Calibration Rule: Requires 14 days of valid sensor data before computing personal bounds (FR-06).",
        "Statistical Modeling: Calculates individual Mean (μ), Standard Deviation (σ), and 95% Confidence Intervals [μ - 2σ, μ + 2σ].",
        "Dynamic Recalibration: Re-evaluates baseline rolling statistics upon fresh wearable sync.",
        "Z-score Anomaly Detection: departure algorithm identifies acute biological outliers (FR-09).",
        "Triaged Severity: Classifies deviations into Mild, Moderate, or High severity."
    ]
    for pt in ml1_pts:
        p = tf_ml1.add_paragraph(); p.text = f"• {pt}"; p.font.size = Pt(10.5); p.space_before = Pt(8)

    # Right card: 7-Day Forecasting & NFR-10
    ml_right = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    ml_right.fill.solid(); ml_right.fill.fore_color.rgb = c_white; ml_right.line.color.rgb = c_border
    tf_ml2 = ml_right.text_frame; tf_ml2.word_wrap = True
    p = tf_ml2.paragraphs[0]; p.text = "7-Day Autoregressive Forecaster (NFR-10)"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = c_teal

    ml2_pts = [
        "Time-Series Model: Fits Autoregressive Ridge Regression with lag-1, lag-2 features (FR-11).",
        "Multi-Step Iterative Forecast: Projects prospective Resting HR and Sleep for next 7 days.",
        "NFR-10 Accuracy Verified: Model Mean Absolute Error (MAE) evaluated on time-ordered test set is lower than naive baseline (yesterday's value).",
        "Health Risk Classification: Low, Medium, High risk scoring based on projected baseline drift.",
        "Clinical Consultation Advisory: Triggered automatically upon High Risk detection."
    ]
    for pt in ml2_pts:
        p = tf_ml2.add_paragraph(); p.text = f"• {pt}"; p.font.size = Pt(10.5); p.space_before = Pt(8)

    # ---------------- SLIDE 7: SECURITY & VERIFICATION ----------------
    slide7 = prs.slides.add_slide(blank_layout)
    add_header(slide7, "Security, Non-Functional Requirements & Test Automation")

    # Card 1: Security & Encryption
    sec_card = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    sec_card.fill.solid(); sec_card.fill.fore_color.rgb = c_white; sec_card.line.color.rgb = c_border
    tf_sec = sec_card.text_frame; tf_sec.word_wrap = True
    p = tf_sec.paragraphs[0]; p.text = "Cryptographic Security & Privacy"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = c_blue

    sec_pts = [
        "NFR-01: All data in transit secured with TLS 1.2+ and JWT tokens.",
        "NFR-02: AES-256-GCM encryption at rest for raw wearable telemetry payloads.",
        "NFR-03: PBKDF2-HMAC-SHA256 salted password hashing.",
        "NFR-03: 15-Minute account lockout enforced after 5 failed login attempts.",
        "NFR-04: Strict RBAC: Patients see own data, Doctors see shared data in read-only mode, Admins see zero health data.",
        "NFR-05: Immediate cascade deletion of all health data upon user account termination."
    ]
    for pt in sec_pts:
        p = tf_sec.add_paragraph(); p.text = f"• {pt}"; p.font.size = Pt(10); p.space_before = Pt(6)

    # Card 2: Test Automation Suite
    test_card = slide7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    test_card.fill.solid(); test_card.fill.fore_color.rgb = c_white; test_card.line.color.rgb = c_border
    tf_test = test_card.text_frame; tf_test.word_wrap = True
    p = tf_test.paragraphs[0]; p.text = "18 Automated Tests Passing (Pytest)"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = RGBColor(16, 185, 129)

    test_suites = [
        ("test_auth.py", "PBKDF2 hashes, 5-attempt lockout, account deletion denial."),
        ("test_data_processing.py", "Deduplication, HR 30-220 bpm filter, missing days."),
        ("test_baseline.py", "14-day threshold rule, days remaining countdown."),
        ("test_anomaly_and_forecasting.py", "Z-score alerts, 7-day forecast, NFR-10 MAE."),
        ("test_wearables_sync.py", "Consent gating, connect/disconnect, 3-retry sync."),
        ("test_doctor_and_admin.py", "Doctor read-only access, admin data redaction."),
        ("test_pdf_report.py", "ReportLab PDF generation, empty data validation.")
    ]
    for tname, tdesc in test_suites:
        p = tf_test.add_paragraph(); p.text = f"✓ {tname}: {tdesc}"; p.font.size = Pt(9.5); p.space_before = Pt(5)

    # ---------------- SLIDE 8: CONCLUSION & DEMO INSTRUCTIONS ----------------
    slide8 = prs.slides.add_slide(blank_layout)
    add_header(slide8, "Conclusion, Live Execution & Submission Verification")

    end_card = slide8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    end_card.fill.solid(); end_card.fill.fore_color.rgb = c_white; end_card.line.color.rgb = c_blue
    tf_end = end_card.text_frame; tf_end.word_wrap = True
    p = tf_end.paragraphs[0]; p.text = "Ready for Course Evaluation & Live Demonstration"; p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = c_blue

    c_points = [
        "Complete Deliverables: Working application (FastAPI / SPA), IEEE 830 SRS, Tools Documentation, Paid Tools Disclosure, and GitHub organization.",
        "One-Command Execution: Launch the full application with 'python run.py'. Opens http://127.0.0.1:8000 automatically.",
        "Pre-Seeded Demo Accounts for Evaluators:\n  • Patient Twin: user@digitaltwin.io / Password123! (30-day baseline active, forecast, PDF export)\n  • Doctor Review: doctor@hospital.org / DoctorPass123! (Read-Only Mode)\n  • Administrator: admin@digitaltwin.io / AdminPass123! (Redacted Health Data)",
        "Automated Test Verification: Run 'python -m pytest -v' to execute all 18 passing tests.",
        "Group Authors: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)."
    ]
    for pt in c_points:
        p = tf_end.add_paragraph(); p.text = f"• {pt}"; p.font.size = Pt(11); p.space_before = Pt(8)

    out_file = "Digital_Twin_Personal_Health_Presentation.pptx"
    prs.save(out_file)
    print(f"Presentation saved successfully as {out_file}")

if __name__ == '__main__':
    create_deck()
