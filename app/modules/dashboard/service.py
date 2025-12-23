from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from typing import Optional, List
import json

from app.modules.tickets.models import Tickets, StatusEnum, PriorityEnum, CategoryEnum
from .models import DashboardAlert
from . import schemas




def calculate_satisfaction_metrics(db: Session) -> schemas.SatisfactionMetrics:
    
    # Get all tickets with feedback
    tickets_with_feedback = db.query(Tickets).filter(
        Tickets.is_satisfied.isnot(None)
    ).all()
    
    total_feedbacks = len(tickets_with_feedback)
    
    if total_feedbacks == 0:
        return schemas.SatisfactionMetrics(
            overall_rate=0.0,
            total_feedbacks=0,
            satisfied_count=0,
            unsatisfied_count=0,
            ai_satisfaction_rate=None,
            agent_satisfaction_rate=None,
            by_category=None
        )
    
    satisfied_count = sum(1 for t in tickets_with_feedback if t.is_satisfied)
    unsatisfied_count = total_feedbacks - satisfied_count
    overall_rate = (satisfied_count / total_feedbacks) * 100
    
    # AI vs Agent satisfaction
    ai_tickets = [t for t in tickets_with_feedback if t.status == StatusEnum.ai_resolved]
    agent_tickets = [t for t in tickets_with_feedback if t.status == StatusEnum.treated]
    
    ai_satisfaction_rate = None
    if ai_tickets:
        ai_satisfied = sum(1 for t in ai_tickets if t.is_satisfied)
        ai_satisfaction_rate = (ai_satisfied / len(ai_tickets)) * 100
    
    agent_satisfaction_rate = None
    if agent_tickets:
        agent_satisfied = sum(1 for t in agent_tickets if t.is_satisfied)
        agent_satisfaction_rate = (agent_satisfied / len(agent_tickets)) * 100
    
    # By category
    by_category = {}
    for category in CategoryEnum:
        cat_tickets = [t for t in tickets_with_feedback if t.category == category]
        if cat_tickets:
            cat_satisfied = sum(1 for t in cat_tickets if t.is_satisfied)
            by_category[category.value] = (cat_satisfied / len(cat_tickets)) * 100
    
    return schemas.SatisfactionMetrics(
        overall_rate=round(overall_rate, 2),
        total_feedbacks=total_feedbacks,
        satisfied_count=satisfied_count,
        unsatisfied_count=unsatisfied_count,
        ai_satisfaction_rate=round(ai_satisfaction_rate, 2) if ai_satisfaction_rate else None,
        agent_satisfaction_rate=round(agent_satisfaction_rate, 2) if agent_satisfaction_rate else None,
        by_category={k: round(v, 2) for k, v in by_category.items()} if by_category else None
    )



def calculate_ai_performance(db: Session) -> schemas.AIPerformanceMetrics:
    """Calculate AI performance metrics"""
    
    total_tickets = db.query(Tickets).count()
    
    ai_resolved = db.query(Tickets).filter(
        Tickets.status == StatusEnum.ai_resolved
    ).count()
    
    ai_processed = db.query(Tickets).filter(
        Tickets.status == StatusEnum.ai_processed
    ).count()
    
    total_ai_tickets = ai_resolved + ai_processed
    
    ai_resolution_rate = 0.0
    if total_ai_tickets > 0:
        ai_resolution_rate = (ai_resolved / total_ai_tickets) * 100
    
    ai_vs_total_ratio = 0.0
    if total_tickets > 0:
        ai_vs_total_ratio = (total_ai_tickets / total_tickets) * 100
    
    # Average AI confidence score
    avg_confidence = db.query(func.avg(Tickets.ai_confidence_score)).filter(
        Tickets.ai_confidence_score.isnot(None)
    ).scalar()
    
    return schemas.AIPerformanceMetrics(
        total_ai_tickets=total_ai_tickets,
        ai_resolved=ai_resolved,
        ai_processed=ai_processed,
        ai_resolution_rate=round(ai_resolution_rate, 2),
        ai_vs_total_ratio=round(ai_vs_total_ratio, 2),
        avg_confidence_score=round(float(avg_confidence), 2) if avg_confidence else None
    )



def calculate_response_times(db: Session) -> schemas.ResponseTimeMetrics:
    
    tickets_with_response = db.query(Tickets).filter(
        Tickets.first_response_at.isnot(None)
    ).all()
    
    avg_first_response_time = None
    if tickets_with_response:
        response_times = []
        for ticket in tickets_with_response:
            delta = ticket.first_response_at - ticket.created_at
            hours = delta.total_seconds() / 3600
            response_times.append(hours)
        avg_first_response_time = sum(response_times) / len(response_times)
    
    
    resolved_tickets = db.query(Tickets).filter(
        Tickets.resolved_at.isnot(None)
    ).all()
    
    avg_resolution_time = None
    if resolved_tickets:
        resolution_times = []
        for ticket in resolved_tickets:
            delta = ticket.resolved_at - ticket.created_at
            hours = delta.total_seconds() / 3600
            resolution_times.append(hours)
        avg_resolution_time = sum(resolution_times) / len(resolution_times)
    
    return schemas.ResponseTimeMetrics(
        avg_first_response_time=round(avg_first_response_time, 2) if avg_first_response_time else None,
        avg_resolution_time=round(avg_resolution_time, 2) if avg_resolution_time else None,
        tickets_with_response=len(tickets_with_response),
        tickets_resolved=len(resolved_tickets)
    )



def calculate_ticket_breakdown(db: Session) -> schemas.TicketStatusBreakdown:
    
    
    total = db.query(Tickets).count()
    open_tickets = db.query(Tickets).filter(Tickets.is_closed == False).count()
    closed = db.query(Tickets).filter(Tickets.is_closed == True).count()
    
    untreated = db.query(Tickets).filter(
        Tickets.status == StatusEnum.untreated,
        Tickets.is_closed == False
    ).count()
    
    ai_processed = db.query(Tickets).filter(
        Tickets.status == StatusEnum.ai_processed,
        Tickets.is_closed == False
    ).count()
    
    ai_resolved = db.query(Tickets).filter(
        Tickets.status == StatusEnum.ai_resolved,
        Tickets.is_closed == False
    ).count()
    
    treated = db.query(Tickets).filter(
        Tickets.status == StatusEnum.treated,
        Tickets.is_closed == False
    ).count()
    
    escalated = db.query(Tickets).filter(
        Tickets.status == StatusEnum.escalated,
        Tickets.is_closed == False
    ).count()
    
    unassigned = db.query(Tickets).filter(
        Tickets.assigned_to.is_(None),
        Tickets.is_closed == False
    ).count()
    
    
    escalation_rate = (escalated / open_tickets * 100) if open_tickets > 0 else 0.0
    pending_rate = (untreated / open_tickets * 100) if open_tickets > 0 else 0.0
    
    return schemas.TicketStatusBreakdown(
        total=total,
        open=open_tickets,
        closed=closed,
        untreated=untreated,
        ai_processed=ai_processed,
        ai_resolved=ai_resolved,
        treated=treated,
        escalated=escalated,
        unassigned=unassigned,
        escalation_rate=round(escalation_rate, 2),
        pending_rate=round(pending_rate, 2)
    )



def get_dashboard_metrics(db: Session) -> schemas.DashboardMetrics:
    
    satisfaction = calculate_satisfaction_metrics(db)
    ai_performance = calculate_ai_performance(db)
    response_times = calculate_response_times(db)
    ticket_status = calculate_ticket_breakdown(db)
    
    
    by_priority = schemas.PriorityBreakdown(
        low=db.query(Tickets).filter(
            Tickets.priority == PriorityEnum.low,
            Tickets.is_closed == False
        ).count(),
        medium=db.query(Tickets).filter(
            Tickets.priority == PriorityEnum.medium,
            Tickets.is_closed == False
        ).count(),
        high=db.query(Tickets).filter(
            Tickets.priority == PriorityEnum.high,
            Tickets.is_closed == False
        ).count(),
        critical=db.query(Tickets).filter(
            Tickets.priority == PriorityEnum.critical,
            Tickets.is_closed == False
        ).count()
    )
    
    return schemas.DashboardMetrics(
        satisfaction=satisfaction,
        ai_performance=ai_performance,
        response_times=response_times,
        ticket_status=ticket_status,
        by_priority=by_priority
    )




def check_and_create_alerts(db: Session) -> List[DashboardAlert]:
    
    alerts_created = []
    

    satisfaction = calculate_satisfaction_metrics(db)
    ticket_status = calculate_ticket_breakdown(db)
    
    if satisfaction.total_feedbacks >= 10 and satisfaction.overall_rate < 75.0:
        alert = create_alert(
            db=db,
            alert_type="low_satisfaction",
            severity="critical" if satisfaction.overall_rate < 60 else "warning",
            title="Taux de satisfaction faible",
            message=f"Le taux de satisfaction global est de {satisfaction.overall_rate}%, en dessous du seuil de 75%",
            metric_value=satisfaction.overall_rate,
            threshold_value=75.0
        )
        alerts_created.append(alert)
    
    
    if ticket_status.open > 0 and ticket_status.escalation_rate > 15.0:
        alert = create_alert(
            db=db,
            alert_type="high_escalation",
            severity="critical" if ticket_status.escalation_rate > 25 else "warning",
            title="Taux d'escalade élevé",
            message=f"Le taux d'escalade est de {ticket_status.escalation_rate}%, avec {ticket_status.escalated} tickets escaladés",
            metric_value=ticket_status.escalation_rate,
            threshold_value=15.0
        )
        alerts_created.append(alert)
    
    
    if ticket_status.open > 0 and ticket_status.pending_rate > 20.0:
        alert = create_alert(
            db=db,
            alert_type="pending_tickets",
            severity="warning",
            title="Nombre élevé de tickets en attente",
            message=f"{ticket_status.untreated} tickets non traités ({ticket_status.pending_rate}% des tickets ouverts)",
            metric_value=float(ticket_status.untreated),
            threshold_value=20.0
        )
        alerts_created.append(alert)
    
    
    ai_perf = calculate_ai_performance(db)
    if ai_perf.total_ai_tickets >= 10 and ai_perf.ai_resolution_rate < 40.0:
        alert = create_alert(
            db=db,
            alert_type="ai_performance",
            severity="warning",
            title="Performance IA faible",
            message=f"Le taux de résolution par l'IA est de {ai_perf.ai_resolution_rate}%, en dessous de 40%",
            metric_value=ai_perf.ai_resolution_rate,
            threshold_value=40.0
        )
        alerts_created.append(alert)
    
    return alerts_created


def create_alert(
    db: Session,
    alert_type: str,
    severity: str,
    title: str,
    message: str,
    metric_value: Optional[float] = None,
    threshold_value: Optional[float] = None,
    related_data: Optional[str] = None
) -> DashboardAlert:
    
    
    existing_alert = db.query(DashboardAlert).filter(
        and_(
            DashboardAlert.alert_type == alert_type,
            DashboardAlert.is_resolved == False,
            DashboardAlert.created_at >= datetime.utcnow() - timedelta(hours=24)
        )
    ).first()
    
    if existing_alert:
        
        existing_alert.message = message
        existing_alert.metric_value = metric_value
        existing_alert.severity = severity
        db.commit()
        db.refresh(existing_alert)
        return existing_alert
    
    
    alert = DashboardAlert(
        alert_type=alert_type,
        severity=severity,
        title=title,
        message=message,
        metric_value=metric_value,
        threshold_value=threshold_value,
        related_data=related_data
    )
    
    db.add(alert)
    db.commit()
    db.refresh(alert)
    
    return alert


def get_active_alerts(db: Session, include_resolved: bool = False) -> List[DashboardAlert]:
    
    query = db.query(DashboardAlert)
    
    if not include_resolved:
        query = query.filter(DashboardAlert.is_resolved == False)
    
    return query.order_by(
        DashboardAlert.severity.desc(),
        DashboardAlert.created_at.desc()
    ).all()


def resolve_alert(db: Session, alert_id: int, resolved_by: int) -> Optional[DashboardAlert]:
    alert = db.query(DashboardAlert).filter(DashboardAlert.id == alert_id).first()
    
    if not alert:
        return None
    
    alert.is_resolved = True
    alert.resolved_at = datetime.utcnow()
    alert.resolved_by = resolved_by
    
    db.commit()
    db.refresh(alert)
    
    return alert


def mark_alert_as_read(db: Session, alert_id: int) -> Optional[DashboardAlert]:
    alert = db.query(DashboardAlert).filter(DashboardAlert.id == alert_id).first()
    
    if not alert:
        return None
    
    alert.is_read = True
    db.commit()
    db.refresh(alert)
    
    return alert
