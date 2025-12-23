"""
Agent router for ticket management
Only users with role=agent can access these endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.modules.auth.service import get_current_user
from app.modules.auth.models import User, RoleEnum
from app.modules.tickets import schemas, service, models


router = APIRouter(prefix="/agent", tags=["Agent"])


def require_agent(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to check if user is an agent"""
    if current_user.role != RoleEnum.agent:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès réservé aux agents"
        )
    return current_user



@router.get("/tickets", response_model=List[schemas.TicketResponse])
def get_all_tickets(
    skip: int = 0, 
    limit: int = 50, 
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    return service.get_tickets(db, skip=skip, limit=limit)


@router.get("/tickets/search", response_model=List[schemas.TicketResponse])
def search_tickets(
    ticket_id: Optional[int] = None,
    subject: Optional[str] = None,
    client: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    assigned_to: Optional[int] = None,
    is_escalated: Optional[bool] = None,
    is_closed: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_agent: User = Depends(require_agent)
):
    """Advanced ticket search for agents"""
    return service.search_tickets_for_agents(
        db, ticket_id=ticket_id, subject=subject, client_name=client,
        status=status, priority=priority, category=category,
        assigned_to=assigned_to, is_escalated=is_escalated, 
        is_closed=is_closed, skip=skip, limit=limit
    )


@router.get("/tickets/user/{user_id}", response_model=List[schemas.TicketResponse])
def get_tickets_by_user(
    user_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_agent: User = Depends(require_agent)
):
    """Get all tickets for a specific client"""
    return service.get_user_tickets(db, user_id, skip, limit)


@router.get("/my-tickets", response_model=List[schemas.TicketResponse])
def get_my_assigned_tickets(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_agent: User = Depends(require_agent)
):
    """Get tickets assigned to current agent"""
    return service.get_agent_tickets(db, current_agent.id, skip, limit)



@router.get("/tickets/{ticket_id}", response_model=schemas.TicketResponse)
def get_ticket(
    ticket_id: int, 
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    """Get a specific ticket by ID"""
    ticket = service.get_ticket_by_id(db, ticket_id=ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    return ticket




@router.patch("/tickets/{ticket_id}", response_model=schemas.TicketResponse)
def update_ticket(
    ticket_id: int, 
    ticket_update: schemas.TicketUpdate, 
    db: Session = Depends(get_db),
    current_agent: User = Depends(require_agent)
):
    """Update a ticket"""
    updated = service.update_ticket(db, ticket_id, ticket_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    return updated


@router.post("/tickets/{ticket_id}/assign/{agent_id}", response_model=schemas.TicketResponse)
def assign_ticket(
    ticket_id: int, 
    agent_id: int, 
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    """Assign a ticket to an agent"""
    ticket = service.assign_ticket(db, ticket_id, agent_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    return ticket


@router.post("/tickets/{ticket_id}/unassign", response_model=schemas.TicketResponse)
def unassign_ticket(
    ticket_id: int, 
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    """Unassign a ticket"""
    ticket = service.unassign_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    return ticket


@router.patch("/tickets/{ticket_id}/status", response_model=schemas.TicketResponse)
def update_ticket_status(
    ticket_id: int, 
    status: models.StatusEnum, 
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    """Update ticket status"""
    ticket = service.update_ticket_status(db, ticket_id, status)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    return ticket


@router.delete("/tickets/{ticket_id}", response_model=schemas.TicketResponse)
def close_ticket(
    ticket_id: int, 
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    """Close a ticket (soft delete)"""
    ticket = service.delete_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    return ticket




@router.post("/tickets/{ticket_id}/messages", response_model=schemas.TicketChatResponse)
def add_message(
    ticket_id: int, 
    chat_data: schemas.TicketChatCreate, 
    db: Session = Depends(get_db),
    current_agent: User = Depends(require_agent)
):
    """Add a message to a ticket"""
    return service.add_chat_message(
        db=db, 
        ticket_id=ticket_id,
        message=chat_data.message,
        sender_type="agent",
        sender_id=current_agent.id,
        ai_response=chat_data.ai_response,
        is_internal=chat_data.is_internal
    )


@router.get("/tickets/{ticket_id}/messages", response_model=List[schemas.TicketChatResponse])
def get_chat_history(
    ticket_id: int, 
    include_internal: bool = True,  # Agents can see internal notes
    db: Session = Depends(get_db),
    current_agent: User = Depends(require_agent)
):
    """Get ticket chat history (including internal notes)"""
    return service.get_ticket_chat_history(db, ticket_id, include_internal)




@router.get("/stats/dashboard")
def get_dashboard_stats(
    db: Session = Depends(get_db), 
    current_agent: User = Depends(require_agent)
):
    """Get dashboard statistics"""
    return service.get_ticket_statistics(db)
