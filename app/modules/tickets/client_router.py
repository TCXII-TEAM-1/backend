"""
Client router for ticket operations
Only users with role=client can access these endpoints
Clients can only see their own tickets
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.modules.auth.service import get_current_user
from app.modules.auth.models import User, RoleEnum
from app.modules.tickets import schemas, service, models


router = APIRouter(prefix="/client", tags=["Client"])


def require_client(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to check if user is a client"""
    if current_user.role != RoleEnum.client:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès réservé aux clients"
        )
    return current_user




@router.post("/tickets", response_model=schemas.TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(
    ticket: schemas.TicketCreate, 
    db: Session = Depends(get_db), 
    current_client: User = Depends(require_client)
):
    """Create a new ticket"""
    try:
        return service.create_ticket(db=db, ticket=ticket, user_id=current_client.id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Erreur lors de la création du ticket: {str(e)}"
        )


@router.get("/tickets", response_model=List[schemas.TicketResponse])
def get_my_tickets(
    skip: int = 0, 
    limit: int = 50, 
    db: Session = Depends(get_db), 
    current_client: User = Depends(require_client)
):
    """Get all tickets created by the current client"""
    return service.get_user_tickets(db, current_client.id, skip, limit)


@router.get("/tickets/{ticket_id}", response_model=schemas.TicketResponse)
def get_ticket(
    ticket_id: int, 
    db: Session = Depends(get_db), 
    current_client: User = Depends(require_client)
):
    """Get a specific ticket (only if owned by client)"""
    ticket = service.get_ticket_by_id(db, ticket_id=ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    
   
    if ticket.user_id != current_client.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez voir que vos propres tickets"
        )
    return ticket



@router.post("/tickets/{ticket_id}/messages", response_model=schemas.TicketChatResponse)
def add_message(
    ticket_id: int, 
    chat_data: schemas.TicketChatCreate, 
    db: Session = Depends(get_db),
    current_client: User = Depends(require_client)
):
   
    ticket = service.get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    if ticket.user_id != current_client.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez envoyer des messages que sur vos propres tickets"
        )
    
    return service.add_chat_message(
        db=db, 
        ticket_id=ticket_id,
        message=chat_data.message,
        sender_type="user",
        sender_id=current_client.id,
        ai_response=chat_data.ai_response,
        is_internal=False  
    )


@router.get("/tickets/{ticket_id}/messages", response_model=List[schemas.TicketChatResponse])
def get_chat_history(
    ticket_id: int, 
    db: Session = Depends(get_db),
    current_client: User = Depends(require_client)
):
    
    ticket = service.get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket non trouvé")
    if ticket.user_id != current_client.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez voir que vos propres tickets"
        )
    
    return service.get_ticket_chat_history(db, ticket_id, include_internal=False)



@router.post("/tickets/{ticket_id}/feedback", response_model=schemas.TicketResponse)
def submit_feedback(
    ticket_id: int,
    feedback: schemas.TicketFeedbackCreate,
    db: Session = Depends(get_db),
    current_client: User = Depends(require_client)
):
    
    try:
        ticket = service.submit_ticket_feedback(
            db=db,
            ticket_id=ticket_id,
            is_satisfied=feedback.is_satisfied,
            feedback_reason=feedback.feedback_reason,
            user_id=current_client.id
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
