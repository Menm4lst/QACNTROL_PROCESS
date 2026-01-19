"""Report routes"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import report_service


router = APIRouter()


@router.get("/reports/apps/excel")
def download_apps_excel(db: Session = Depends(get_db)):
    """Download Excel report with all apps"""
    try:
        output = report_service.generate_apps_excel(db)
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=apps_report.xlsx"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/due-apps/excel")
def download_due_apps_excel(db: Session = Depends(get_db)):
    """Download Excel report with due apps only"""
    try:
        output = report_service.generate_due_apps_excel(db)
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=due_apps_report.xlsx"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/apps/{app_id}/test-history/excel")
def download_app_test_history_excel(app_id: int, db: Session = Depends(get_db)):
    """Download Excel report with test history for an app"""
    try:
        output = report_service.generate_app_test_history_excel(db, app_id)
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=app_{app_id}_test_history.xlsx"}
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/executive-summary/pdf")
def download_executive_summary_pdf(db: Session = Depends(get_db)):
    """Download PDF executive summary"""
    try:
        output = report_service.generate_executive_summary_pdf(db)
        
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=executive_summary.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get statistics for dashboard charts"""
    try:
        stats = report_service.get_dashboard_stats(db)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
