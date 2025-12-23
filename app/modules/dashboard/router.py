from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from . import schemas, service


router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"]
)




@router.get("/metrics", response_model=schemas.DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    
    try:
        return service.get_dashboard_metrics(db)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul des métriques: {str(e)}"
        )


@router.get("/metrics/satisfaction", response_model=schemas.SatisfactionMetrics)
def get_satisfaction_metrics(db: Session = Depends(get_db)):

    try:
        return service.calculate_satisfaction_metrics(db)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul de la satisfaction: {str(e)}"
        )


@router.get("/metrics/ai-performance", response_model=schemas.AIPerformanceMetrics)
def get_ai_performance_metrics(db: Session = Depends(get_db)):
    
    try:
        return service.calculate_ai_performance(db)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul de la performance IA: {str(e)}"
        )


@router.get("/metrics/response-times", response_model=schemas.ResponseTimeMetrics)
def get_response_time_metrics(db: Session = Depends(get_db)):
    
    try:
        return service.calculate_response_times(db)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul des temps de réponse: {str(e)}"
        )


@router.get("/metrics/tickets", response_model=schemas.TicketStatusBreakdown)
def get_ticket_breakdown(db: Session = Depends(get_db)):
    
    try:
        return service.calculate_ticket_breakdown(db)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors du calcul de la répartition des tickets: {str(e)}"
        )




@router.get("/alerts", response_model=List[schemas.DashboardAlertResponse])
def get_alerts(
    include_resolved: bool = Query(False, description="Include resolved alerts"),
    db: Session = Depends(get_db)
):
   
    try:
        return service.get_active_alerts(db, include_resolved=include_resolved)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la récupération des alertes: {str(e)}"
        )


@router.post("/alerts/check", response_model=List[schemas.DashboardAlertResponse])
def check_and_create_alerts(db: Session = Depends(get_db)):
    
    try:
        alerts = service.check_and_create_alerts(db)
        return alerts
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la vérification des alertes: {str(e)}"
        )


@router.patch("/alerts/{alert_id}/resolve", response_model=schemas.DashboardAlertResponse)
def resolve_alert(
    alert_id: int,
    resolve_request: schemas.AlertResolveRequest,
    db: Session = Depends(get_db)
):
    
    alert = service.resolve_alert(db, alert_id, resolve_request.resolved_by)
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alerte non trouvée"
        )
    
    return alert


@router.patch("/alerts/{alert_id}/read", response_model=schemas.DashboardAlertResponse)
def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    alert = service.mark_alert_as_read(db, alert_id)
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alerte non trouvée"
        )
    
    return alert

