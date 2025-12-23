from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum
from .models import AlertSeverityEnum, AlertTypeEnum



class SatisfactionMetrics(BaseModel):
    """Satisfaction metrics breakdown"""
    overall_rate: float = Field(..., description="Overall satisfaction rate (%)")
    total_feedbacks: int = Field(..., description="Total number of feedbacks")
    satisfied_count: int = Field(..., description="Number of satisfied responses")
    unsatisfied_count: int = Field(..., description="Number of unsatisfied responses")
    
    # By resolution type
    ai_satisfaction_rate: Optional[float] = Field(None, description="AI resolution satisfaction rate")
    agent_satisfaction_rate: Optional[float] = Field(None, description="Agent resolution satisfaction rate")
    
    # By category
    by_category: Optional[Dict[str, float]] = Field(None, description="Satisfaction by ticket category")


class AIPerformanceMetrics(BaseModel):
    """AI performance metrics"""
    total_ai_tickets: int = Field(..., description="Total tickets handled by AI")
    ai_resolved: int = Field(..., description="Tickets resolved by AI")
    ai_processed: int = Field(..., description="Tickets processed by AI")
    ai_resolution_rate: float = Field(..., description="AI resolution success rate (%)")
    ai_vs_total_ratio: float = Field(..., description="AI tickets vs total tickets (%)")
    avg_confidence_score: Optional[float] = Field(None, description="Average AI confidence score")


class ResponseTimeMetrics(BaseModel):
    """Response and resolution time metrics"""
    avg_first_response_time: Optional[float] = Field(None, description="Average time to first response (hours)")
    avg_resolution_time: Optional[float] = Field(None, description="Average time to resolution (hours)")
    tickets_with_response: int = Field(..., description="Number of tickets with responses")
    tickets_resolved: int = Field(..., description="Number of resolved tickets")


class TicketStatusBreakdown(BaseModel):
    """Detailed ticket status breakdown"""
    total: int
    open: int
    closed: int
    untreated: int
    ai_processed: int
    ai_resolved: int
    treated: int
    escalated: int
    unassigned: int
    
    escalation_rate: float = Field(..., description="Escalation rate (%)")
    pending_rate: float = Field(..., description="Pending/untreated rate (%)")


class PriorityBreakdown(BaseModel):
    """Priority distribution"""
    low: int
    medium: int
    high: int
    critical: int


class DashboardMetrics(BaseModel):
    """Complete dashboard metrics"""
    satisfaction: SatisfactionMetrics
    ai_performance: AIPerformanceMetrics
    response_times: ResponseTimeMetrics
    ticket_status: TicketStatusBreakdown
    by_priority: PriorityBreakdown
    
    # Timestamp
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# Alert Schemas
class DashboardAlertBase(BaseModel):
    """Base alert schema"""
    alert_type: str
    severity: str
    title: str
    message: str


class DashboardAlertCreate(DashboardAlertBase):
    """Schema for creating an alert"""
    metric_value: Optional[float] = None
    threshold_value: Optional[float] = None
    related_data: Optional[str] = None


class DashboardAlertResponse(DashboardAlertBase):
    """Schema for alert response"""
    id: int
    metric_value: Optional[float] = None
    threshold_value: Optional[float] = None
    is_read: bool
    is_resolved: bool
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[int] = None
    created_at: datetime
    related_data: Optional[str] = None

    class Config:
        from_attributes = True


class AlertResolveRequest(BaseModel):
    resolved_by: int = Field(..., description="ID of user resolving the alert")