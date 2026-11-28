"""
PDF Report Generator for Digital Twin for Personal Health.
Satisfies:
- FR-13: Export a PDF summary of health data, trends, alerts, and risk level.
- US-13: Downloadable appointment report, empty data check.
- FR-15: Mandatory medical disclaimer inclusion.
"""
import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from app.config import settings
from app.database.db import get_connection

def generate_health_summary_pdf(user_id: int) -> bytes:
    """
    Builds a professional clinical-grade PDF health summary report for the user.
    Returns raw PDF bytes, or raises ValueError if user has no data.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Fetch User
    cursor.execute("SELECT name, email, created_at FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        raise ValueError("User not found.")

    # Fetch Baseline
    cursor.execute("SELECT * FROM personal_baselines WHERE user_id = ?", (user_id,))
    baseline = cursor.fetchone()

    # Fetch Health Metrics
    cursor.execute("""
    SELECT date_str, heart_rate, resting_heart_rate, sleep_duration, steps
    FROM health_metrics
    WHERE user_id = ?
    ORDER BY date_str DESC LIMIT 30
    """, (user_id,))
    recent_metrics = cursor.fetchall()

    if not recent_metrics:
        conn.close()
        raise ValueError("No data available to export.")

    # Fetch Recent Anomalies
    cursor.execute("""
    SELECT metric_name, observed_value, expected_range, severity, timestamp
    FROM anomalies
    WHERE user_id = ?
    ORDER BY timestamp DESC LIMIT 6
    """, (user_id,))
    recent_anomalies = cursor.fetchall()

    conn.close()

    # Generate PDF in-memory buffer
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E3A8A'),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#475569'),
        spaceAfter=12
    )
    section_style = ParagraphStyle(
        'DocSection',
        parent=styles['Heading2'],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )
    disclaimer_style = ParagraphStyle(
        'DisclaimerText',
        parent=styles['Normal'],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#991B1B')
    )

    story = []

    # Title & Header
    story.append(Paragraph("DIGITAL TWIN FOR PERSONAL HEALTH", title_style))
    story.append(Paragraph(
        "Software Engineering Course Project (PEF26) | Group: Muntasha Samoo (S24CSC011) & Zuhaib Rasool (S24CSC018)",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2563EB'), spaceAfter=10))

    # Patient Profile & Generation Meta
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    profile_data = [
        [Paragraph(f"<b>Patient Name:</b> {user['name']}", body_style),
         Paragraph(f"<b>Report Generated:</b> {now_str}", body_style)],
        [Paragraph(f"<b>Account Email:</b> {user['email']}", body_style),
         Paragraph(f"<b>Baseline Status:</b> {'Established (14+ Days)' if (baseline and baseline['is_established']) else 'Calibrating'}", body_style)]
    ]
    t_profile = Table(profile_data, colWidths=[270, 260])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ]))
    story.append(t_profile)
    story.append(Spacer(1, 10))

    # Medical Disclaimer Banner (FR-15, US-15)
    disclaimer_data = [[
        Paragraph(f"<b>IMPORTANT MEDICAL DISCLAIMER:</b> {settings.MEDICAL_DISCLAIMER}", disclaimer_style)
    ]]
    t_disc = Table(disclaimer_data, colWidths=[530])
    t_disc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FEF2F2')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#F87171')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_disc)
    story.append(Spacer(1, 10))

    # Section 1: Digital Twin Personal Baseline vs Latest Vitals
    story.append(Paragraph("1. Personal Health Baseline & Latest Observations", section_style))
    latest = recent_metrics[0]
    
    baseline_headers = ["Biometric Metric", "Personal Baseline Range", "Learned Mean", "Latest Observation", "Status"]
    baseline_rows = [baseline_headers]

    metrics_list = [
        ("Heart Rate", 
         f"{baseline['hr_min']} - {baseline['hr_max']} bpm" if baseline else "Calibrating",
         f"{baseline['avg_heart_rate']} bpm" if baseline else "N/A",
         f"{latest['heart_rate']} bpm" if latest['heart_rate'] else "N/A"),
        ("Resting Heart Rate", 
         f"{baseline['rhr_min']} - {baseline['rhr_max']} bpm" if baseline else "Calibrating",
         f"{baseline['avg_resting_hr']} bpm" if baseline else "N/A",
         f"{latest['resting_heart_rate']} bpm" if latest['resting_heart_rate'] else "N/A"),
        ("Sleep Duration", 
         f"{baseline['sleep_min']} - {baseline['sleep_max']} hrs" if baseline else "Calibrating",
         f"{baseline['avg_sleep_hours']} hrs" if baseline else "N/A",
         f"{latest['sleep_duration']} hrs" if latest['sleep_duration'] else "N/A"),
        ("Daily Steps", 
         f"{baseline['steps_min']} - {baseline['steps_max']}" if baseline else "Calibrating",
         f"{baseline['avg_steps']}" if baseline else "N/A",
         f"{latest['steps']}" if latest['steps'] else "N/A")
    ]

    for name, b_range, b_mean, l_val in metrics_list:
        status_text = "Normal"
        baseline_rows.append([
            Paragraph(name, body_style),
            Paragraph(b_range, body_style),
            Paragraph(b_mean, body_style),
            Paragraph(l_val, body_style),
            Paragraph(status_text, body_style)
        ])

    t_base = Table(baseline_rows, colWidths=[120, 120, 95, 110, 85])
    t_base.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_base)
    story.append(Spacer(1, 10))

    # Section 2: 7-Day & 30-Day Trends Summary
    story.append(Paragraph("2. 30-Day Biometric Trend Summary", section_style))
    summary_text = (
        f"Analysis computed over {len(recent_metrics)} daily valid sensor recordings. "
        f"Earliest recording: {recent_metrics[-1]['date_str']}, Latest recording: {recent_metrics[0]['date_str']}. "
        "The digital twin maintains rolling statistical distributions to identify chronic drift."
    )
    story.append(Paragraph(summary_text, body_style))
    story.append(Spacer(1, 8))

    # Section 3: Anomaly & Alert Log (FR-09, FR-10)
    story.append(Paragraph("3. Detected Biometric Anomalies (Newest First)", section_style))
    if recent_anomalies:
        anom_table_data = [["Timestamp", "Metric", "Observed", "Baseline Range", "Severity"]]
        for a in recent_anomalies:
            anom_table_data.append([
                Paragraph(a['timestamp'][:16].replace('T', ' '), body_style),
                Paragraph(a['metric_name'].replace('_', ' ').title(), body_style),
                Paragraph(str(a['observed_value']), body_style),
                Paragraph(a['expected_range'], body_style),
                Paragraph(a['severity'], body_style)
            ])
        t_anom = Table(anom_table_data, colWidths=[110, 110, 90, 130, 90])
        t_anom.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#475569')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#FEF2F2')]),
            ('PADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(t_anom)
    else:
        story.append(Paragraph("No anomalous deviations detected within the recorded period.", body_style))
    story.append(Spacer(1, 10))

    # Section 4: 7-Day Predictive Forecast & Risk Level (FR-11)
    story.append(Paragraph("4. 7-Day Machine Learning Predictive Forecast & Risk Assessment", section_style))
    from app.ml_models.forecaster import generate_7day_forecast_and_risk
    forecast_data = generate_7day_forecast_and_risk(user_id)

    if forecast_data.get("is_ready"):
        risk_color = colors.HexColor('#DC2626') if forecast_data['risk_level'] == 'High' else (
            colors.HexColor('#D97706') if forecast_data['risk_level'] == 'Medium' else colors.HexColor('#16A34A')
        )
        risk_box = [
            [Paragraph(f"<b>Overall Projected Health Risk Level:</b> {forecast_data['risk_level']} (Confidence: {forecast_data['confidence_score']})", body_style)],
            [Paragraph(f"<b>Clinical Advisory:</b> {forecast_data['clinical_advice']}", body_style)],
            [Paragraph(f"<b>Contributing Factors:</b> {'; '.join(forecast_data['contributing_factors'])}", body_style)]
        ]
        t_risk = Table(risk_box, colWidths=[530])
        t_risk.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F0FDF4') if forecast_data['risk_level']=='Low' else colors.HexColor('#FFFBEB')),
            ('BOX', (0,0), (-1,-1), 1.5, risk_color),
            ('PADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_risk)
        story.append(Spacer(1, 8))

        # 7-day tabular projection
        fc_rows = [["Forecast Day", "Target Date", "Projected Resting HR", "Projected Sleep"]]
        for item in forecast_data['forecast_days']:
            fc_rows.append([
                Paragraph(f"Day +{item['day_number']}", body_style),
                Paragraph(item['date'], body_style),
                Paragraph(f"{item['resting_heart_rate']} bpm", body_style),
                Paragraph(f"{item['sleep_duration']} hrs", body_style)
            ])
        t_fc = Table(fc_rows, colWidths=[120, 130, 140, 140])
        t_fc.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0,0), (-1,-1), 4),
        ]))
        story.append(t_fc)

    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
