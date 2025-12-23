from app.modules.auth.models import User
from sqlalchemy import Column, Integer, String, ForeignKey, Text, Enum
from sqlalchemy import Column, Integer, String, ForeignKey, Text, Enum, DateTime, Boolean

from sqlalchemy.orm import relationship
from app.core.models import Base, TimestampMixin

import enum


class StatusEnum(str, enum.Enum):
    """Ticket status enumeration"""
    ai_resolved = "ai_resolved"   
    ai_processed = "ai_processed"    
    treated = "treated"          
    untreated = "untreated"          
    escalated = "escalated"         

class PriorityEnum(str, enum.Enum):
    """Ticket priority levels"""
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class CategoryEnum(str, enum.Enum):
    """Ticket categories for better organization"""
    technical = "technical"         
    billing = "billing"              
    account = "account"              
    feature_request = "feature_request" 
    bug_report = "bug_report"       
    general = "general"             
    complaint = "complaint"         
    other = "other"                



class Tickets(Base, TimestampMixin):
  
    __tablename__ = "tickets"

    # Primary Key
    id = Column(Integer, primary_key=True,index=True)
    
  
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=False)
    reference = Column(String(20), unique=True, index=True, nullable=True)
    
  
    category = Column(
        Enum(CategoryEnum), 
        default=CategoryEnum.general, 
        nullable=False,
        index=True
    )
    priority = Column(
        Enum(PriorityEnum), 
        default=PriorityEnum.medium, 
        nullable=False,
        index=True
    )
    status = Column(
        Enum(StatusEnum), 
        default=StatusEnum.untreated, 
        nullable=False,
        index=True
    )
    
    # User Relations
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    # Metadata
    resolved_at = Column(DateTime, nullable=True)  # When ticket was resolved
    first_response_at = Column(DateTime, nullable=True)  # When first response was made
    closed_at = Column(DateTime, nullable=True)  # When ticket was closed
    is_closed = Column(Boolean, default=False, nullable=False)
    
  
    tags = Column(String(500), nullable=True)  # Comma-separated tags
    internal_notes = Column(Text, nullable=True)  # Private notes for agents
    
    # AI Processing
    ai_confidence_score = Column(Integer, nullable=True)  # 0-100 confidence score
    ai_suggested_solution = Column(Text, nullable=True)  # AI's suggested solution
    
    # Feedback
    is_satisfied = Column(Boolean, nullable=True)  # Customer satisfaction flag
    feedback_reason = Column(Text, nullable=True)  # Reason for satisfaction/dissatisfaction

    user = relationship(
        "User", 
        foreign_keys=[user_id],
        back_populates="tickets_created"
    )
 
    assigned_user = relationship(
    "User", 
    foreign_keys=[assigned_to],  # Changed from user_id to assigned_to
    back_populates="tickets_assigned"
)

     
  
    chats = relationship(
        "TicketChat", 
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketChat.created_at",
        
    )
    activities = relationship(
        "TicketActivity",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketActivity.created_at.desc()"
    )
    attachments = relationship(
        "TicketAttachment",
        back_populates="ticket",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Ticket(id={self.id}, title='{self.title}', status={self.status})>"



class TicketChat(Base, TimestampMixin):
    
    __tablename__ = "ticket_chats"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False, index=True)
    
    # Message Content
    user_chat = Column(Text, nullable=False)  # User's message
    ai_chat = Column(Text, nullable=True)  # AI's response (if any)
    agent_chat = Column(Text, nullable=True)  # Agent's response (if any)
    
    # Message Metadata
    sender_type = Column(String(20), nullable=False)  # 'user', 'agent', 'ai', 'system'
    sender_id = Column(Integer, nullable=True)  # User/Agent ID who sent the message
    is_internal = Column(Boolean, default=False)  # True if message is internal note
    
    # AI Metadata
    ai_model_used = Column(String(50), nullable=True)  # Which AI model was used
    ai_processing_time = Column(Integer, nullable=True)  # Processing time in ms
    
    # Relationships
    ticket = relationship("Tickets", back_populates="chats")

    def __repr__(self):
        return f"<TicketChat(id={self.id}, ticket_id={self.ticket_id}, sender={self.sender_type})>"


class TicketActivity(Base, TimestampMixin):
  
    __tablename__ = "ticket_activities"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False, index=True)
    
    # Activity Details
    activity_type = Column(String(50), nullable=False)  # 'status_change', 'assignment', 'comment', etc.
    description = Column(Text, nullable=False)  # Human-readable description
    
    # Who made the change
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # User/Agent who made the change
    
    # Metadata for tracking
    old_value = Column(String(255), nullable=True)  # Previous value
    new_value = Column(String(255), nullable=True)  # New value
    
    # Relationships
    ticket = relationship("Tickets", back_populates="activities")
    user = relationship("User", foreign_keys=[changed_by])

    def __repr__(self):
        return f"<TicketActivity(id={self.id}, ticket_id={self.ticket_id}, type={self.activity_type})>"


class TicketAttachment(Base, TimestampMixin):
    """
    File attachments associated with tickets.
    
    Stores metadata about uploaded files and documents.
    """
    __tablename__ = "ticket_attachments"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False, index=True)
    
    # File Details
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)  # Path where file is stored
    file_size = Column(Integer, nullable=False)  # Size in bytes
    file_type = Column(String(50), nullable=False)  # MIME type
    
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)  # User who uploaded
    
    # Relationships
    ticket = relationship("Tickets", back_populates="attachments")
    user = relationship("User", foreign_keys=[uploaded_by])

    def __repr__(self):
        return f"<TicketAttachment(id={self.id}, ticket_id={self.ticket_id}, file={self.file_name})>"
