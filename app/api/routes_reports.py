"""
Report Export API Routes.
Satisfies:
- FR-13: Export a PDF summary of health data, alerts, and risk level.
- US-13: Downloadable appointment report, empty data check.
- FR-15: Mandatory medical disclaimer inclusion.
"""
from fastapi import APIRouter, Depends, HTTPException, Response
from app.auth.service import get_current_user
from app.reports.pdf_generator import generate_health_summary_pdf

router = APIRouter(prefix="/reports", tags=["Reports & Exports"])

@router.get("/export-pdf")
def export_pdf_report(current_user: dict = Depends(get_current_user)):
    """
    Exports a comprehensive PDF summary report of the user's digital twin (FR-13, US-13).
    Includes latest vitals, baseline bounds, trends, anomaly logs, 7-day ML forecast,
    and the mandatory medical disclaimer (FR-15).
    """
    try:
        pdf_bytes = generate_health_summary_pdf(current_user["id"])
    except ValueError as e:
        # US-13: Given there is no data, when I select Export, system says there is nothing to export
        raise HTTPException(status_code=400, detail="Nothing to export: No health data recorded yet.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF report: {str(e)}")

    filename = f"Digital_Twin_Health_Report_{current_user['id']}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )
