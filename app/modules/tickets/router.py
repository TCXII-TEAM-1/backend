from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from . import schemas, service, models
from app.modules.auth.service import get_current_user
from app.modules.auth.models import User


from fastapi.security import OAuth2PasswordRequestForm


router = APIRouter(
    tags=["tickets"]
)
@router.post("/", response_model=schemas.TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(
    ticket: schemas.TicketCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
   
    try:
        return service.create_ticket(db=db, ticket=ticket, user_id=current_user.id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Database Error: {str(e)}"
        )


@router.get("/", response_model=List[schemas.TicketResponse])
def get_tickets(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get all tickets with pagination"""
    return service.get_tickets(db, skip=skip, limit=limit)

@router.get("/{ticket_id}", response_model=schemas.TicketResponse)
def get_ticket_by_id(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get a specific ticket by ID"""
    db_ticket = service.get_ticket_by_id(db, ticket_id=ticket_id)
    if not db_ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return db_ticket

@router.patch("/{ticket_id}", response_model=schemas.TicketResponse)
def update_ticket(
    ticket_id: int, 
    ticket_update: schemas.TicketUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
   
    updated = service.update_ticket(db, ticket_id, ticket_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return updated

@router.delete("/{ticket_id}", response_model=schemas.TicketResponse)
def soft_delete_ticket(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Soft delete a ticket (mark as closed)"""
    ticket = service.delete_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket




@router.get("/agent/search", response_model=List[schemas.TicketResponse])
def advanced_search(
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
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
   
    return service.search_tickets_for_agents(
        db, ticket_id=ticket_id, subject=subject, client_name=client,
        status=status, priority=priority, category=category,
        assigned_to=assigned_to, is_escalated=is_escalated, 
        is_closed=is_closed, skip=skip, limit=limit
    )



@router.post("/{ticket_id}/assign/{agent_id}", response_model=schemas.TicketResponse)
def assign_ticket(ticket_id: int, agent_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Assign a ticket to an agent"""
    ticket = service.assign_ticket(db, ticket_id, agent_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@router.post("/{ticket_id}/unassign", response_model=schemas.TicketResponse)
def unassign_ticket(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
   
    ticket = service.unassign_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@router.patch("/{ticket_id}/status", response_model=schemas.TicketResponse)
def update_status(ticket_id: int, status: models.StatusEnum, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ticket = service.update_ticket_status(db, ticket_id, status)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket



@router.post("/{ticket_id}/messages", response_model=schemas.TicketChatResponse)
def add_message(
    ticket_id: int, 
    chat_data: schemas.TicketChatCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
  
    return service.add_chat_message(
        db=db, 
        ticket_id=ticket_id,
        message=chat_data.message,
        sender_type=chat_data.sender_type,
        sender_id=chat_data.sender_id,
        ai_response=chat_data.ai_response,
        is_internal=chat_data.is_internal
    )

@router.get("/{ticket_id}/messages", response_model=List[schemas.TicketChatResponse])
def get_chat_history(
    ticket_id: int, 
    include_internal: bool = False, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
  
    return service.get_ticket_chat_history(db, ticket_id, include_internal)


@router.get("/stats/dashboard")
def get_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get comprehensive ticket statistics"""
    
    
    return service.get_ticket_statistics(db)



@router.post("/{ticket_id}/feedback", response_model=schemas.TicketResponse)
def submit_feedback(
    ticket_id: int,
    feedback: schemas.TicketFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    
    try:
        ticket = service.submit_ticket_feedback(
            db=db,
            ticket_id=ticket_id,
            is_satisfied=feedback.is_satisfied,
            feedback_reason=feedback.feedback_reason,
            user_id=current_user.id
        )
        
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket non trouvé"
            )
        
        return ticket
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la soumission du feedback: {str(e)}"
        )

@router.get("/{ticket_id}/feedback", response_model=schemas.TicketResponse)
def get_ticket_feedback(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ticket = service.get_ticket_by_id(db, ticket_id)
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket non trouvé"
        )
    
    if ticket.user_id != current_user.id and ticket.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous n'avez pas accès à ce ticket"
        )
    
    
    if ticket.is_satisfied is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun feedback n'a été soumis pour ce ticket"
        )
    
    return ticket





























