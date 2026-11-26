"""
Generates visual tool showcase diagrams/cards for the Tools & Technologies documentation.
"""
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs(r"documentation\tools_and_technologies\screenshots", exist_ok=True)

tools_info = [
    {
        "filename": "fastapi_swagger_tool.png",
        "title": "FastAPI & Swagger OpenAPI Documentation",
        "category": "Backend Framework & API Gateway",
        "desc": "High-performance asynchronous REST API framework in Python 3.11.\nProvides automated OpenAPI 3.0 schemas, interactive Swagger documentation (/docs),\nand strict Pydantic payload validation for health biometric endpoints.",
        "color": "#059669",
        "icon_label": "FastAPI"
    },
    {
        "filename": "scikit_learn_ml_tool.png",
        "title": "Scikit-Learn, NumPy & SciPy Data Engine",
        "category": "Machine Learning & Statistical Forecasting",
        "desc": "Powers the 14-day rolling statistical personal baseline engine,\nZ-score anomaly deviation detection, and 7-day predictive autoregressive\nRidge regression models for resting heart rate and sleep debt.",
        "color": "#2563EB",
        "icon_label": "scikit-learn"
    },
    {
        "filename": "aes256_sqlite_crypto_tool.png",
        "title": "SQLite3 & AES-256-GCM Encryption Engine",
        "category": "Data Persistence & Cryptographic Security",
        "desc": "Implements NFR-02 AES-256-GCM field encryption at rest for sensitive biometric payloads,\nPBKDF2-HMAC-SHA256 salted password hashing (NFR-03),\nand 15-minute brute-force lockout tracking.",
        "color": "#7C3AED",
        "icon_label": "AES-256"
    },
    {
        "filename": "chartjs_frontend_tool.png",
        "title": "Chart.js & Tailwind CSS Responsive Dashboard",
        "category": "Presentation Layer & Interactive Visualization",
        "desc": "Responsive single-page web architecture using Tailwind CSS, glassmorphism,\nand Chart.js time-series plots with baseline confidence boundaries\nand interactive hover tooltips (FR-07, FR-08).",
        "color": "#EA580C",
        "icon_label": "Chart.js"
    },
    {
        "filename": "reportlab_pdf_tool.png",
        "title": "ReportLab Health Summary PDF Generator",
        "category": "Clinical Document Export Engine",
        "desc": "Engineers multi-page PDF health summaries containing personal baselines,\nvital trends, anomaly telemetry logs, 7-day ML forecasts, and mandatory\nmedical disclaimers for doctor appointments (FR-13, FR-15).",
        "color": "#DC2626",
        "icon_label": "ReportLab"
    },
    {
        "filename": "pytest_automation_tool.png",
        "title": "Pytest Automated Verification Framework",
        "category": "Quality Assurance & Test-Driven Development",
        "desc": "Complete automated testing suite comprising 18 modular unit and integration\ntest cases validating authentication security, lockout, deduplication, 14-day baseline\ncalibration, anomaly alerting, and NFR-10 MAE accuracy.",
        "color": "#0284C7",
        "icon_label": "pytest"
    }
]

for t in tools_info:
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=250)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Background card
    ax.add_patch(patches.FancyBboxPatch((3, 5), 94, 90, boxstyle="round,pad=1.5", ec=t['color'], fc='#FFFFFF', lw=2))
    
    # Header bar
    ax.add_patch(patches.FancyBboxPatch((3, 72), 94, 23, boxstyle="round,pad=1", ec=t['color'], fc=t['color']))
    ax.text(8, 86, t['title'], fontsize=14, fontweight='bold', color='#FFFFFF')
    ax.text(8, 77, t['category'].upper(), fontsize=9, fontweight='semibold', color='#E0F2FE')

    # Icon circle
    ax.add_patch(patches.Circle((88, 83), 7, fc='#FFFFFF', ec=t['color'], lw=1.5))
    ax.text(88, 83, t['icon_label'][:4], ha='center', va='center', fontsize=7, fontweight='bold', color=t['color'])

    # Description box
    ax.text(8, 52, t['desc'], fontsize=10, color='#1E293B', linespacing=1.6)

    # Verification badge at bottom
    ax.add_patch(patches.FancyBboxPatch((8, 12), 84, 14, boxstyle="round,pad=0.5", ec='#CBD5E1', fc='#F8FAFC', lw=1))
    ax.text(12, 19, "Integrated & Verified in Working Repository (PEF26 - Muntasha Samoo & )", fontsize=8.5, fontweight='bold', color='#475569')

    plt.tight_layout()
    out_path = os.path.join(r"documentation\tools_and_technologies\screenshots", t['filename'])
    plt.savefig(out_path, dpi=250, bbox_inches='tight')
    plt.close()
    print(f"Generated {t['filename']}")

print("All tool showcase cards generated successfully!")
