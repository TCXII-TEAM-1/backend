
from typing import Optional, List
from datetime import datetime
from enum import Enum



from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from .models import StatusEnum, PriorityEnum, CategoryEnum

class StatusEnum(str, Enum):
    ai_resolved = "ai_resolved"
    ai_processed = "ai_processed"
    treated = "treated"
    untreated = "untreated"
    escalated = "escalated"

class PriorityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class CategoryEnum(str, Enum):
    technical = "technical"
    billing = "billing"
    account = "account"
    feature_request = "feature_request"
    bug_report = "bug_report"
    general = "general"
    complaint = "complaint"
    other = "other"
    



class TicketBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Ticket title/subject")
    description: str = Field(..., min_length=1, description="Detailed description of the issue")
    category: CategoryEnum = Field(default=CategoryEnum.general, description="Ticket category")
    priority: PriorityEnum = Field(default=PriorityEnum.medium, description="Ticket priority")

class TicketCreate(TicketBase):
    """Schema for creating a new ticket"""
    tags: Optional[str] = Field(None, max_length=500, description="Comma-separated tags")

class TicketUpdate(BaseModel):
    """Schema for updating ticket fields"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1)
    category: Optional[CategoryEnum] = None
    priority: Optional[PriorityEnum] = None
    status: Optional[StatusEnum] = None
    assigned_to: Optional[int] = None
    tags: Optional[str] = Field(None, max_length=500)
    internal_notes: Optional[str] = None

class TicketResponse(TicketBase):
    """Schema for ticket response"""
    id: int
    reference: Optional[str] = None  # Reference like REF-2025-000123
    user_id: int
    assigned_to: Optional[int] = None
    status: StatusEnum
    is_closed: bool
    tags: Optional[str] = None
    internal_notes: Optional[str] = None
    
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    first_response_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None

    ai_confidence_score: Optional[int] = None
    ai_suggested_solution: Optional[str] = None
    
    # Feedback
    is_satisfied: Optional[bool] = None
    feedback_reason: Optional[str] = None

    class Config:
        from_attributes = True


class TicketStatusUpdate(BaseModel):
    """Schema for updating ticket status"""

    status: StatusEnum



class TicketAssignment(BaseModel):
    """Schema for assigning ticket to agent"""
    agent_id: int = Field(..., gt=0, description="ID of the agent to assign the ticket to")






class TicketChatBase(BaseModel):
    message: str = Field(..., min_length=1, description="Chat message content")
    sender_type: str = Field(..., description="Type of sender: user, agent, ai, system")

class TicketChatCreate(BaseModel):
    """Schema for creating a chat message"""
    message: str = Field(..., min_length=1, description="Chat message content")
    sender_type: str = Field(..., pattern="^(user|agent|ai|system)$")
    sender_id: Optional[int] = None
    ai_response: Optional[str] = Field(None, description="Optional AI response")
    is_internal: bool = Field(default=False, description="Is this an internal note?")

class TicketChatResponse(BaseModel):
    """Schema for chat message response"""
    id: int
    ticket_id: int
    user_chat: str
    ai_chat: Optional[str] = None
    agent_chat: Optional[str] = None
    sender_type: str
    sender_id: Optional[int] = None
    is_internal: bool
    ai_model_used: Optional[str] = None
    ai_processing_time: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TicketSearchParams(BaseModel):
    """Parameters for searching and filtering tickets"""
    ticket_id: Optional[int] = Field(None, description="Exact ticket ID")
    subject: Optional[str] = Field(None, description="Search in title (partial match)")
    client_name: Optional[str] = Field(None, description="Search by client name")
    status: Optional[StatusEnum] = Field(None, description="Filter by status")
    priority: Optional[PriorityEnum] = Field(None, description="Filter by priority")
    category: Optional[CategoryEnum] = Field(None, description="Filter by category")
    assigned_to: Optional[int] = Field(None, description="Filter by assigned agent")
    user_id: Optional[int] = Field(None, description="Filter by ticket creator")
    is_escalated: Optional[bool] = Field(None, description="Filter escalated tickets")
    is_closed: Optional[bool] = Field(None, description="Filter closed tickets")
    tags: Optional[str] = Field(None, description="Search in tags")
    skip: int = Field(0, ge=0, description="Number of records to skip")
    limit: int = Field(10, ge=1, le=100, description="Maximum records to return")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "escalated",
                "priority": "high",
                "category": "technical",
                "client_name": "john",
                "skip": 0,
                "limit": 10
            }
        }

class PriorityStats(BaseModel):
    """Priority breakdown statistics"""
    low: int
    medium: int
    high: int
    critical: int

class TicketStatistics(BaseModel):
    """Schema for ticket statistics"""
    total: int
    open: int
    closed: int
    untreated: int
    ai_processed: int
    ai_resolved: int
    treated: int
    escalated: int
    unassigned: int
    by_priority: PriorityStats

    class Config:
        json_schema_extra = {
            "example": {
                "total": 250,
                "open": 180,
                "closed": 70,
                "untreated": 25,
                "ai_processed": 40,
                "ai_resolved": 30,
                "treated": 75,
                "escalated": 10,
                "unassigned": 15,
                "by_priority": {
                    "low": 50,
                    "medium": 80,
                    "high": 40,
                    "critical": 10
                }
            }
        }

class TicketListResponse(BaseModel):
    """Paginated list of tickets"""
    tickets: List[TicketResponse]
    total: int
    skip: int
    limit: int

class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    detail: Optional[str] = None
    data: Optional[dict] = None

class TicketFeedbackCreate(BaseModel):
    """Schema for creating ticket feedback"""
    is_satisfied: bool = Field(..., description="Le client est-il satisfait?")
    feedback_reason: Optional[str] = Field(None, max_length=1000, description="Raison du feedback")

    class Config:
        json_schema_extra = {
            "example": {
                "is_satisfied": True,
                "feedback_reason": "Le problème a été résolu rapidement et efficacement"
            }
        }

class TicketFeedbackResponse(BaseModel):
  
    id: int
    is_satisfied: bool
    feedback_reason: Optional[str] = None
    feedback_submitted_at: datetime

    class Config:
        from_attributes = True