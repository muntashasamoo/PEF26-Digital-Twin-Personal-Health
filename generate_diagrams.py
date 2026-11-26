"""
Generates high-resolution architectural and UML diagrams for the Digital Twin for Personal Health project.
"""
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

os.makedirs(r"documentation\diagrams", exist_ok=True)

# 1. High-Level Architecture Diagram
def draw_architecture():
    fig, ax = plt.subplots(figsize=(12, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Background title
    ax.text(50, 96, "Digital Twin for Personal Health - Layered System Architecture", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#1E293B')

    colors = {
        'client': '#E0F2FE', 'client_border': '#0284C7',
        'api': '#FEF3C7', 'api_border': '#D97706',
        'engine': '#DCFCE7', 'engine_border': '#16A34A',
        'data': '#F3E8FF', 'data_border': '#9333EA',
        'ext': '#F1F5F9', 'ext_border': '#64748B'
    }

    # Layer 1: Client & Presentation Layer
    rect1 = patches.FancyBboxPatch((5, 74), 90, 17, boxstyle="round,pad=1", ec=colors['client_border'], fc=colors['client'], lw=2)
    ax.add_patch(rect1)
    ax.text(8, 88, "1. PRESENTATION LAYER (SPA & Web Interface)", fontsize=11, fontweight='bold', color='#0369A1')
    
    # Sub-boxes in Layer 1
    clients = [
        ("Patient / User Dashboard\n(Vitals, Baselines, Trends)", 8, 76, 26),
        ("Doctor Review Portal\n(Read-Only Patient Twin)", 37, 76, 26),
        ("Admin Management Portal\n(Account Control & Audit)", 66, 76, 26)
    ]
    for title, x, y, w in clients:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, 9, boxstyle="round,pad=0.5", ec='#0284C7', fc='#FFFFFF', lw=1.2))
        ax.text(x + w/2, y + 4.5, title, ha='center', va='center', fontsize=8.5, color='#0F172A')

    # Layer 2: API & Gateway Layer (FastAPI)
    rect2 = patches.FancyBboxPatch((5, 49), 90, 20, boxstyle="round,pad=1", ec=colors['api_border'], fc=colors['api'], lw=2)
    ax.add_patch(rect2)
    ax.text(8, 66, "2. API GATEWAY & SECURITY LAYER (FastAPI / Uvicorn)", fontsize=11, fontweight='bold', color='#B45309')
    
    apis = [
        ("Auth & RBAC Service\n(Salted Hashes, Lockout)", 8, 51, 16),
        ("Consent Manager\n(Withdrawal & Audit)", 26, 51, 16),
        ("Wearable Connector\n(Sync API & Retry)", 44, 51, 16),
        ("Twin & Trend API\n(Vitals & Baseline)", 62, 51, 16),
        ("Report & PDF Engine\n(ReportLab / FPDF)", 80, 51, 14)
    ]
    for title, x, y, w in apis:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, 12, boxstyle="round,pad=0.5", ec='#D97706', fc='#FFFFFF', lw=1.2))
        ax.text(x + w/2, y + 6, title, ha='center', va='center', fontsize=8, color='#0F172A')

    # Layer 3: Analytics & ML Engine
    rect3 = patches.FancyBboxPatch((5, 26), 90, 18, boxstyle="round,pad=1", ec=colors['engine_border'], fc=colors['engine'], lw=2)
    ax.add_patch(rect3)
    ax.text(8, 41, "3. DATA PROCESSING & MACHINE LEARNING PIPELINE", fontsize=11, fontweight='bold', color='#15803D')
    
    engines = [
        ("Data Cleaner & Validator\n(Deduplication, Outlier Removal)", 8, 28, 20),
        ("Personal Baseline Engine\n(14-Day Rolling ML Calibration)", 30, 28, 20),
        ("Anomaly Detector\n(Z-Score & Isolation Forest)", 52, 28, 20),
        ("7-Day ML Forecaster & Risk\n(Ridge Regression, Risk Levels)", 74, 28, 20)
    ]
    for title, x, y, w in engines:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, 10, boxstyle="round,pad=0.5", ec='#16A34A', fc='#FFFFFF', lw=1.2))
        ax.text(x + w/2, y + 5, title, ha='center', va='center', fontsize=8, color='#0F172A')

    # Layer 4: Storage & Security at Rest
    rect4 = patches.FancyBboxPatch((5, 5), 90, 16, boxstyle="round,pad=1", ec=colors['data_border'], fc=colors['data'], lw=2)
    ax.add_patch(rect4)
    ax.text(8, 18, "4. DATA PERSISTENCE & ENCRYPTION LAYER (SQLite + AES-256)", fontsize=11, fontweight='bold', color='#7E22CE')
    
    storage = [
        ("Users & Consents\n(Salted Hashes)", 8, 7, 20),
        ("Encrypted Health Metrics\n(HR, RHR, Sleep, Steps)", 30, 7, 26),
        ("Baselines & Anomaly History\n(Statistical Models)", 58, 7, 22),
        ("Doctor Shares & Audits\n(Access Control Tokens)", 82, 7, 12)
    ]
    for title, x, y, w in storage:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, 9, boxstyle="round,pad=0.5", ec='#9333EA', fc='#FFFFFF', lw=1.2))
        ax.text(x + w/2, y + 4.5, title, ha='center', va='center', fontsize=8, color='#0F172A')

    # Arrows between layers
    ax.annotate('', xy=(50, 74), xytext=(50, 70), arrowprops=dict(arrowstyle="<->", color='#0284C7', lw=2))
    ax.annotate('', xy=(50, 49), xytext=(50, 45), arrowprops=dict(arrowstyle="<->", color='#D97706', lw=2))
    ax.annotate('', xy=(50, 26), xytext=(50, 22), arrowprops=dict(arrowstyle="<->", color='#16A34A', lw=2))

    plt.tight_layout()
    plt.savefig(r"documentation\diagrams\architecture_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created architecture_diagram.png")

# 2. Use Case Diagram
def draw_use_cases():
    fig, ax = plt.subplots(figsize=(13, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 96, "Digital Twin for Personal Health - UML Use Case Diagram", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0F172A')

    # Boundary box: System Boundary
    boundary = patches.FancyBboxPatch((28, 5), 44, 88, boxstyle="round,pad=1", ec='#64748B', fc='#F8FAFC', lw=2)
    ax.add_patch(boundary)
    ax.text(50, 90, "System Boundary: Digital Twin Application", ha='center', fontsize=11, fontweight='bold', color='#334155')

    # Actors
    def draw_actor(x, y, label, role_color='#2563EB'):
        ax.plot(x, y+3, 'o', markersize=14, color=role_color)
        ax.plot([x, x], [y+1.5, y-2.5], color=role_color, lw=2.5) # Body
        ax.plot([x-2, x+2], [y+0.5, y+0.5], color=role_color, lw=2.5) # Arms
        ax.plot([x, x-2], [y-2.5, y-5], color=role_color, lw=2.5) # Left Leg
        ax.plot([x, x+2], [y-2.5, y-5], color=role_color, lw=2.5) # Right Leg
        ax.text(x, y-7.5, label, ha='center', fontsize=9.5, fontweight='bold', color=role_color)

    draw_actor(12, 60, "Patient / User\n(Individual)", '#0284C7')
    draw_actor(12, 22, "Doctor /\nClinician", '#0D9488')
    draw_actor(88, 50, "System\nAdministrator", '#9333EA')
    draw_actor(88, 80, "Wearables API\n(Fitbit/Oura/WHOOP)", '#EA580C')

    # Use cases
    use_cases = [
        ("UC-01: Register & Authenticate", 50, 83),
        ("UC-02: Manage Consent (Give/Revoke)", 50, 75),
        ("UC-03: Connect & Disconnect Wearable", 50, 67),
        ("UC-04: Ingest & Clean Health Data", 50, 59),
        ("UC-05: View Digital Twin & Baselines", 50, 51),
        ("UC-06: View 7d/30d Trend Analytics", 50, 43),
        ("UC-07: Receive Alerts & Anomaly History", 50, 35),
        ("UC-08: View 7-Day Forecast & Health Risk", 50, 27),
        ("UC-09: Share Twin with Doctor (Read-Only)", 50, 19),
        ("UC-10: Export PDF Health Summary", 50, 11),
        ("UC-11: Manage Accounts (Deactivate)", 88, 25), # Placed for admin
    ]

    for label, x, y in use_cases[:10]:
        ellipse = patches.Ellipse((x, y), 28, 5.5, ec='#0284C7', fc='#FFFFFF', lw=1.5)
        ax.add_patch(ellipse)
        ax.text(x, y, label, ha='center', va='center', fontsize=7.5, fontweight='semibold', color='#0F172A')
        # Connect Patient to Use Cases
        ax.plot([15, 36], [60, y], color='#94A3B8', linestyle='-', lw=1.1)

    # Admin use case inside boundary
    ellipse_admin = patches.Ellipse((50, 8), 28, 5.5, ec='#9333EA', fc='#FAF5FF', lw=1.5)
    ax.add_patch(ellipse_admin)
    ax.text(50, 8, "UC-11: Deactivate/Reactivate Accounts", ha='center', va='center', fontsize=7.5, fontweight='bold', color='#7E22CE')
    ax.plot([85, 64], [50, 8], color='#C084FC', lw=1.2)

    # Doctor connections: UC-05 (Read-only view) & UC-09
    ax.plot([15, 36], [22, 51], color='#0D9488', linestyle='--', lw=1.2) # View Twin
    ax.plot([15, 36], [22, 19], color='#0D9488', linestyle='--', lw=1.2) # Shared Access
    ax.text(25, 37, "<<read-only>>", fontsize=7, color='#0D9488', style='italic')

    # Wearable API connection to UC-03 & UC-04
    ax.plot([85, 64], [80, 67], color='#F97316', linestyle='-', lw=1.2)
    ax.plot([85, 64], [80, 59], color='#F97316', linestyle='-', lw=1.2)

    plt.tight_layout()
    plt.savefig(r"documentation\diagrams\use_case_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created use_case_diagram.png")

# 3. Entity-Relationship Diagram (ERD)
def draw_erd():
    fig, ax = plt.subplots(figsize=(14, 9), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 96, "Digital Twin for Personal Health - Entity-Relationship Diagram (ERD)", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0F172A')

    def draw_entity(x, y, w, h, title, fields, color='#2563EB'):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", ec=color, fc='#FFFFFF', lw=1.5))
        # Header
        ax.add_patch(patches.Rectangle((x, y + h - 4), w, 4, fc=color))
        ax.text(x + w/2, y + h - 2, title, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#FFFFFF')
        
        # Fields
        for i, (pk_fk, name, ftype) in enumerate(fields):
            yf = y + h - 6.5 - (i * 2.6)
            prefix = f"{pk_fk} " if pk_fk else "   "
            ax.text(x + 1, yf, prefix, fontsize=7, fontweight='bold', color='#EF4444' if 'PK' in pk_fk else '#3B82F6')
            ax.text(x + 5, yf, name, fontsize=7.5, color='#1E293B')
            ax.text(x + w - 1, yf, ftype, ha='right', fontsize=7, color='#64748B')

    # USERS entity (Central)
    draw_entity(38, 58, 24, 28, "USERS", [
        ("PK", "id", "INTEGER"),
        ("", "email", "VARCHAR(255)"),
        ("", "password_hash", "VARCHAR(255)"),
        ("", "role", "VARCHAR(20)"),
        ("", "is_active", "BOOLEAN"),
        ("", "failed_login_count", "INTEGER"),
        ("", "lockout_until", "DATETIME"),
        ("", "created_at", "DATETIME"),
        ("", "deleted_at", "DATETIME")
    ], '#1E3A8A')

    # CONSENTS entity
    draw_entity(5, 68, 24, 18, "CONSENTS", [
        ("PK", "id", "INTEGER"),
        ("FK", "user_id", "INTEGER"),
        ("", "has_consented", "BOOLEAN"),
        ("", "consent_date", "DATETIME"),
        ("", "withdrawn_date", "DATETIME")
    ], '#059669')

    # WEARABLE_CONNECTIONS entity
    draw_entity(5, 38, 26, 22, "WEARABLE_ACCOUNTS", [
        ("PK", "id", "INTEGER"),
        ("FK", "user_id", "INTEGER"),
        ("", "provider", "VARCHAR(50)"),
        ("", "access_token_enc", "TEXT"),
        ("", "is_connected", "BOOLEAN"),
        ("", "last_sync_time", "DATETIME"),
        ("", "sync_status", "VARCHAR(20)")
    ], '#D97706')

    # HEALTH_METRICS entity
    draw_entity(70, 58, 26, 26, "HEALTH_METRICS", [
        ("PK", "id", "INTEGER"),
        ("FK", "user_id", "INTEGER"),
        ("", "timestamp", "DATETIME"),
        ("", "heart_rate", "FLOAT"),
        ("", "resting_hr", "FLOAT"),
        ("", "sleep_hours", "FLOAT"),
        ("", "steps", "INTEGER"),
        ("", "is_cleaned", "BOOLEAN")
    ], '#DC2626')

    # PERSONAL_BASELINES entity
    draw_entity(70, 24, 26, 26, "PERSONAL_BASELINES", [
        ("PK", "id", "INTEGER"),
        ("FK", "user_id", "INTEGER"),
        ("", "days_accumulated", "INTEGER"),
        ("", "is_established", "BOOLEAN"),
        ("", "avg_heart_rate", "FLOAT"),
        ("", "avg_resting_hr", "FLOAT"),
        ("", "avg_sleep_hours", "FLOAT"),
        ("", "avg_daily_steps", "FLOAT")
    ], '#7C3AED')

    # ANOMALIES & ALERTS entity
    draw_entity(38, 16, 24, 28, "ANOMALIES_ALERTS", [
        ("PK", "id", "INTEGER"),
        ("FK", "user_id", "INTEGER"),
        ("", "metric_name", "VARCHAR(50)"),
        ("", "deviation_score", "FLOAT"),
        ("", "severity", "VARCHAR(20)"),
        ("", "alert_message", "TEXT"),
        ("", "is_read", "BOOLEAN"),
        ("", "email_sent", "BOOLEAN"),
        ("", "created_at", "DATETIME")
    ], '#B91C1C')

    # DOCTOR_SHARES entity
    draw_entity(5, 10, 24, 20, "DOCTOR_SHARES", [
        ("PK", "id", "INTEGER"),
        ("FK", "patient_id", "INTEGER"),
        ("FK", "doctor_email", "VARCHAR(255)"),
        ("", "is_revoked", "BOOLEAN"),
        ("", "granted_at", "DATETIME"),
        ("", "revoked_at", "DATETIME")
    ], '#0D9488')

    # Relationship connectors
    # USERS -> CONSENTS (1 : 1)
    ax.plot([38, 29], [75, 75], color='#475569', lw=1.5)
    ax.text(35, 76, "1", fontsize=9, fontweight='bold', color='#1E293B')
    ax.text(30, 76, "1", fontsize=9, fontweight='bold', color='#1E293B')

    # USERS -> WEARABLES (1 : N)
    ax.plot([38, 31], [65, 48], color='#475569', lw=1.5)
    ax.text(36, 62, "1", fontsize=9, fontweight='bold', color='#1E293B')
    ax.text(32, 50, "N", fontsize=9, fontweight='bold', color='#1E293B')

    # USERS -> HEALTH_METRICS (1 : N)
    ax.plot([62, 70], [70, 70], color='#475569', lw=1.5)
    ax.text(63, 71, "1", fontsize=9, fontweight='bold', color='#1E293B')
    ax.text(68, 71, "N", fontsize=9, fontweight='bold', color='#1E293B')

    # USERS -> BASELINES (1 : 1)
    ax.plot([62, 70], [60, 36], color='#475569', lw=1.5)
    ax.text(63, 56, "1", fontsize=9, fontweight='bold', color='#1E293B')
    ax.text(68, 38, "1", fontsize=9, fontweight='bold', color='#1E293B')

    # USERS -> ALERTS (1 : N)
    ax.plot([50, 50], [58, 44], color='#475569', lw=1.5)
    ax.text(51, 55, "1", fontsize=9, fontweight='bold', color='#1E293B')
    ax.text(51, 46, "N", fontsize=9, fontweight='bold', color='#1E293B')

    # USERS -> DOCTOR_SHARES (1 : N)
    ax.plot([38, 29], [60, 20], color='#475569', lw=1.5)
    ax.text(36, 54, "1", fontsize=9, fontweight='bold', color='#1E293B')
    ax.text(30, 22, "N", fontsize=9, fontweight='bold', color='#1E293B')

    plt.tight_layout()
    plt.savefig(r"documentation\diagrams\erd_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created erd_diagram.png")

# 4. Sequence Diagram
def draw_sequence():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 96, "Digital Twin for Personal Health - End-to-End Sequence Diagram", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0F172A')

    lifelines = [
        ("User / Patient", 12),
        ("FastAPI Server", 34),
        ("Wearable Connector", 54),
        ("Baseline & ML Engine", 74),
        ("Encrypted Database", 92)
    ]

    for title, x in lifelines:
        ax.add_patch(patches.FancyBboxPatch((x-7, 88), 14, 5, boxstyle="round,pad=0.2", ec='#2563EB', fc='#EFF6FF', lw=1.5))
        ax.text(x, 90.5, title, ha='center', va='center', fontsize=8, fontweight='bold', color='#1E40AF')
        ax.plot([x, x], [88, 8], color='#94A3B8', linestyle='--', lw=1)

    steps = [
        (82, 12, 34, "1. POST /api/auth/login", '#2563EB', False),
        (76, 34, 12, "2. 200 OK (JWT Token Session)", '#16A34A', False),
        (70, 12, 34, "3. POST /api/wearables/sync (Manual/Auto)", '#2563EB', False),
        (64, 34, 54, "4. Fetch Wearable Timeseries (HR, RHR, Sleep, Steps)", '#D97706', False),
        (58, 54, 34, "5. Return Raw Data (JSON Payload)", '#D97706', False),
        (52, 34, 74, "6. Clean Data & Check Range (US-05)", '#7C3AED', False),
        (46, 74, 92, "7. Store Encrypted Metrics (AES-256)", '#9333EA', False),
        (40, 74, 74, "8. Evaluate 14-Day Baseline Threshold (US-06)", '#7C3AED', True),
        (34, 74, 34, "9. Detect Anomalies & Compute 7d Risk (US-09, US-11)", '#DC2626', False),
        (28, 34, 92, "10. Insert Anomaly Alert Record", '#9333EA', False),
        (22, 34, 12, "11. Dispatch In-App Alert (US-10)", '#DC2626', False),
        (16, 12, 34, "12. GET /api/twin/dashboard -> Render Status & Baseline", '#2563EB', False)
    ]

    for y, x1, x2, label, col, is_self in steps:
        if is_self:
            ax.plot([x1, x1+6, x1+6, x1], [y, y, y-3, y-3], color=col, lw=1.5)
            ax.annotate('', xy=(x1, y-3), xytext=(x1+6, y-3), arrowprops=dict(arrowstyle="->", color=col, lw=1.5))
            ax.text(x1+7, y-1.5, label, fontsize=7.5, color=col, fontweight='semibold')
        else:
            ax.annotate('', xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="->", color=col, lw=1.5))
            mid_x = (x1 + x2) / 2
            ax.text(mid_x, y + 1.5, label, ha='center', fontsize=7.5, color=col, fontweight='semibold')

    plt.tight_layout()
    plt.savefig(r"documentation\diagrams\sequence_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created sequence_diagram.png")

# 5. Data Flow Diagram (DFD Level 0 & 1)
def draw_dfd():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 96, "Digital Twin for Personal Health - Data Flow Diagram (DFD Level 1)", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0F172A')

    # External entities (Rectangles)
    def draw_entity(x, y, w, h, text, col='#0284C7'):
        ax.add_patch(patches.Rectangle((x, y), w, h, ec=col, fc='#EFF6FF', lw=2))
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=8.5, fontweight='bold', color=col)

    draw_entity(3, 65, 16, 12, "Patient / User")
    draw_entity(3, 20, 16, 12, "Doctor /\nClinician")
    draw_entity(81, 65, 16, 12, "Wearable API\n(Sensors)")
    draw_entity(81, 20, 16, 12, "Administrator")

    # Processes (Circles / Ellipses)
    def draw_process(x, y, num, text, col='#16A34A'):
        ax.add_patch(patches.Ellipse((x, y), 20, 12, ec=col, fc='#F0FDF4', lw=2))
        ax.text(x, y + 2.5, f"P{num}", ha='center', va='center', fontsize=8, fontweight='bold', color=col)
        ax.text(x, y - 1.5, text, ha='center', va='center', fontsize=7.5, color='#0F172A')

    draw_process(35, 71, "1.0", "Consent &\nWearable Ingestion")
    draw_process(65, 71, "2.0", "Data Cleaning &\nValidation Engine")
    draw_process(65, 38, "3.0", "Baseline Learner &\nAnomaly Detection")
    draw_process(35, 38, "4.0", "Trend Analytics &\n7d Risk Forecaster")

    # Data Store (Open horizontal lines)
    ax.plot([40, 60], [14, 14], color='#7C3AED', lw=2)
    ax.plot([40, 60], [8, 8], color='#7C3AED', lw=2)
    ax.text(50, 11, "D1: Encrypted Health Store (AES-256)", ha='center', va='center', fontsize=8, fontweight='bold', color='#6D28D9')

    # DFD Arrows
    def draw_flow(x1, y1, x2, y2, text, text_pos=(0, 2)):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color='#475569', lw=1.5))
        ax.text((x1+x2)/2 + text_pos[0], (y1+y2)/2 + text_pos[1], text, ha='center', fontsize=7, color='#334155')

    draw_flow(19, 71, 25, 71, "User Consent &\nSync Request")
    draw_flow(81, 71, 75, 71, "Raw Biometric\nStreams")
    draw_flow(45, 71, 55, 71, "Verified Ingestion")
    draw_flow(65, 65, 65, 44, "Cleaned 14d+\nTime Series")
    draw_flow(65, 32, 55, 14, "Encrypted Storage", (-6, 0))
    draw_flow(45, 14, 38, 32, "Historical Readings", (-6, 0))
    draw_flow(55, 38, 45, 38, "Anomalies &\nBaseline Bounds")
    draw_flow(25, 38, 19, 65, "Dashboard Twin &\nIn-App Alerts", (-2, 6))
    draw_flow(25, 35, 19, 26, "Read-Only Patient\nTwin Summary", (-2, -5))
    draw_flow(81, 26, 60, 12, "Deactivate Account", (4, 3))

    plt.tight_layout()
    plt.savefig(r"documentation\diagrams\data_flow_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created data_flow_diagram.png")

# 6. State Machine Diagram
def draw_state_machine():
    fig, ax = plt.subplots(figsize=(12, 7), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    ax.text(50, 95, "Digital Twin for Personal Health - State Machine Diagram", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0F172A')

    # Initial State
    ax.plot(8, 70, 'o', markersize=14, color='#0F172A')
    ax.annotate('', xy=(18, 70), xytext=(10, 70), arrowprops=dict(arrowstyle="->", color='#0F172A', lw=2))
    ax.text(14, 73, "User Registers", fontsize=7.5, color='#475569')

    def draw_state(x, y, w, h, title, desc, col='#2563EB'):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", ec=col, fc='#F8FAFC', lw=2))
        ax.text(x + w/2, y + h - 3, title, ha='center', va='center', fontsize=8.5, fontweight='bold', color=col)
        ax.text(x + w/2, y + h/2 - 1.5, desc, ha='center', va='center', fontsize=7, color='#334155')

    draw_state(18, 62, 22, 16, "UNINITIALIZED", "Wearable disconnected\nNo consent granted\nWaiting for setup", '#64748B')
    draw_state(50, 62, 24, 16, "CALIBRATING_BASELINE", "1 to 13 Days of Valid Data\nShows remaining days\nCalculating rolling stats", '#D97706')
    draw_state(50, 22, 24, 16, "ACTIVE_TWIN_NORMAL", ">= 14 Days Valid Data\nPersonal Baseline Established\nVitals within normal bounds", '#16A34A')
    draw_state(18, 22, 22, 16, "ANOMALY_DETECTED", "Vitals deviate > 2.0 SD\nIn-app alert created\nAlert history logged", '#DC2626')
    draw_state(80, 22, 18, 16, "HIGH_RISK_ALERT", "7-Day ML Forecast critical\nMultiple risk factors\nDoctor consult advised", '#B91C1C')

    # Transitions
    def draw_trans(x1, y1, x2, y2, text, ha='center', va='bottom', off=(0, 2)):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color='#2563EB', lw=1.5))
        ax.text((x1+x2)/2 + off[0], (y1+y2)/2 + off[1], text, ha=ha, va=va, fontsize=7.5, color='#1E40AF', fontweight='semibold')

    draw_trans(40, 70, 50, 70, "Grant Consent &\nConnect Wearable", off=(0, 2))
    draw_trans(62, 62, 62, 38, "Accumulate 14 Valid Days\n(FR-06)", off=(3, 0))
    draw_trans(50, 30, 40, 30, "Significant Deviation\nDetected (FR-09)", off=(0, 2))
    draw_trans(40, 26, 50, 26, "Vitals Return to\nBaseline Normal", off=(0, -4))
    draw_trans(74, 30, 80, 30, "Forecast Risk = HIGH\n(FR-11)", off=(0, 2))

    # Deletion transition to final state
    ax.annotate('', xy=(89, 70), xytext=(40, 75), arrowprops=dict(arrowstyle="->", color='#EF4444', lw=1.5, linestyle=':'))
    ax.text(65, 78, "User Requests Account Deletion (FR-14)", fontsize=7.5, color='#EF4444', fontweight='bold')
    # Final state
    ax.plot(90, 70, 'o', markersize=14, color='#EF4444')
    ax.plot(90, 70, 'o', markersize=8, color='#FFFFFF')

    plt.tight_layout()
    plt.savefig(r"documentation\diagrams\state_machine_diagram.png", dpi=300, bbox_inches='tight')
    plt.close()
    print("Created state_machine_diagram.png")

if __name__ == '__main__':
    draw_architecture()
    draw_use_cases()
    draw_erd()
    draw_sequence()
    draw_dfd()
    draw_state_machine()
    print("All diagrams generated successfully!")
