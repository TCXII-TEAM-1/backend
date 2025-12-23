from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.models import Base, TimestampMixin
import enum

class AlertSeverityEnum(str, enum.Enum):
    info = "info"
    warning = "warning"
    critical = "critical"

class AlertTypeEnum(str, enum.Enum):
    low_satisfaction = "low_satisfaction"
    high_escalation = "high_escalation"
    pending_tickets = "pending_tickets"
    ai_performance = "ai_performance"
    system = "system"

class DashboardAlert(Base, TimestampMixin):
    __tablename__ = "dashboard_alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    
    metric_value = Column(Float, nullable=True)
    threshold_value = Column(Float, nullable=True)
    
    is_read = Column(Boolean, default=False)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    related_data = Column(Text, nullable=True)

    # Relationship to user who resolved the alert
    resolver = relationship("User", foreign_keys=[resolved_by])

    def __repr__(self):
        return f"<DashboardAlert(id={self.id}, type={self.alert_type}, severity={self.severity})>"
