from sqlalchemy.orm import Session 
from datetime import datetime
from sqlalchemy import and_, or_
from .models import Tickets, StatusEnum, PriorityEnum, CategoryEnum, TicketChat
from . import schemas , models
from typing import Optional, List
def get_tickets(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Tickets).offset(skip).limit(limit).all()

def get_ticket_by_id(db: Session, ticket_id: int):
    return db.query(Tickets).filter(Tickets.id == ticket_id).first()



def generate_ticket_reference(db: Session) -> str:
    """
    Generate a unique ticket reference in format: REF-YYYY-NNNNNN
    Example: REF-2025-000123
    """
    current_year = datetime.now().year
    prefix = f"REF-{current_year}-"
    
    # Get the latest ticket reference for this year
    latest_ticket = db.query(Tickets).filter(
        Tickets.reference.like(f"{prefix}%")
    ).order_by(Tickets.id.desc()).first()
    
    if latest_ticket and latest_ticket.reference:
        try:
            last_number = int(latest_ticket.reference.split('-')[-1])
            new_number = last_number + 1
        except (ValueError, IndexError):
            new_number = 1
    else:
        new_number = 1
    
    return f"{prefix}{new_number:06d}"


def create_ticket(db: Session, ticket: schemas.TicketCreate, user_id: int):
    # Generate unique reference
    reference = generate_ticket_reference(db)
   
    db_ticket = Tickets(
        reference=reference,
        title=ticket.title,
        description=ticket.description,
        user_id=user_id,
        status=StatusEnum.untreated,
        category=ticket.category if hasattr(ticket, 'category') else CategoryEnum.general,
        priority=ticket.priority if hasattr(ticket, 'priority') else PriorityEnum.medium
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket




def update_ticket(db: Session, ticket_id: int, ticket_update: schemas.TicketUpdate):
    """Update ticket fields without logging to an activity table"""

    ticket = db.query(models.Tickets).filter(models.Tickets.id == ticket_id).first()
    
    if not ticket:
        return None

    update_data = ticket_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(ticket, key, value)

    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    
    return ticket

def delete_ticket(db: Session, ticket_id: int):
    """Delete a ticket (soft delete by closing)"""
    ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
    if not ticket:
        return None
    
    ticket.is_closed = True
    ticket.closed_at = datetime.utcnow()
    db.commit()
    return ticket







def update_ticket_status(db: Session, ticket_id: int, status: StatusEnum, user_id: int = None):
    """Update ticket status"""
    ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
    if not ticket:
        return None
    
    old_status = ticket.status
    ticket.status = status
    
  
    if status in [StatusEnum.treated, StatusEnum.ai_resolved]:
        ticket.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(ticket)
   
    
    return ticket


def assign_ticket(db: Session, ticket_id: int, agent_id: int, assigned_by: int = None):
   
    ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
    if not ticket:
        return None
    
    old_agent = ticket.assigned_to
    ticket.assigned_to = agent_id
    
  
    if not ticket.first_response_at:
        ticket.first_response_at = datetime.utcnow()
    
    db.commit()
    db.refresh(ticket)
    
 
    return ticket




def unassign_ticket(db: Session, ticket_id: int, user_id: int = None):
    
    ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
    if not ticket:
        return None
    
    old_agent = ticket.assigned_to
    ticket.assigned_to = None
    db.commit()
    db.refresh(ticket)
    
    
    
    return ticket


def search_tickets_for_agents(
    db: Session, 
    ticket_id: Optional[int] = None,
    subject: Optional[str] = None,
    client_name: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    assigned_to: Optional[int] = None,
    user_id: Optional[int] = None,
    is_escalated: Optional[bool] = None,
    is_closed: Optional[bool] = None,
    tags: Optional[str] = None,
    skip: int = 0, 
    limit: int = 10
):
    
    from app.modules.auth.models import User
    from sqlalchemy import and_, or_  
    
   
    query = db.query(Tickets).join(
        User, 
        Tickets.user_id == User.id,
        isouter=True
    )

    # filters
    filters = []
    
    if ticket_id is not None:
        filters.append(Tickets.id == ticket_id)
    
    if subject:

        filters.append(Tickets.title.ilike(f"%{subject}%"))
    
  
    if client_name:
        filters.append(
            or_(
                User.nom.ilike(f"%{client_name}%"),
                User.prenom.ilike(f"%{client_name}%")
            )
        )
    
    if status:
        try:
            status_enum = StatusEnum(status)
            filters.append(Tickets.status == status_enum)
        except ValueError:
            pass
    
    if priority:
        try:
            priority_enum = PriorityEnum(priority)
            filters.append(Tickets.priority == priority_enum)
        except ValueError:
            pass
    
    if category:
        try:
            category_enum = CategoryEnum(category)
            filters.append(Tickets.category == category_enum)
        except ValueError:
            pass
    
    if assigned_to is not None:
        filters.append(Tickets.assigned_to == assigned_to)
  
    if user_id is not None:
        filters.append(Tickets.user_id == user_id)
  
    if is_escalated is not None:
        if is_escalated:
            filters.append(Tickets.status == StatusEnum.escalated)
        else:
            filters.append(Tickets.status != StatusEnum.escalated)
    
    if is_closed is not None:
        filters.append(Tickets.is_closed == is_closed)
    
    if tags:
        filters.append(Tickets.tags.ilike(f"%{tags}%"))
    
   
    if filters:
        query = query.filter(and_(*filters))
    
   
    query = query.order_by(Tickets.created_at.desc())
    
   
    return query.offset(skip).limit(limit).all()

def get_tickets_by_status(db: Session, status: StatusEnum, skip: int = 0, limit: int = 10):
    """Get tickets filtered by status"""
    return db.query(Tickets).filter(
        Tickets.status == status,
        Tickets.is_closed == False
    ).order_by(Tickets.created_at.desc()).offset(skip).limit(limit).all()

def get_escalated_tickets(db: Session, skip: int = 0, limit: int = 10):
    """Get all escalated tickets"""
    return get_tickets_by_status(db, StatusEnum.escalated, skip, limit)

def get_unassigned_tickets(db: Session, skip: int = 0, limit: int = 10):
    """Get all unassigned tickets"""
    return db.query(Tickets).filter(
        Tickets.assigned_to.is_(None),
        Tickets.is_closed == False
    ).order_by(Tickets.created_at.desc()).offset(skip).limit(limit).all()

def get_agent_tickets(db: Session, agent_id: int, skip: int = 0, limit: int = 10):
    """Get all tickets assigned to a specific agent"""
    return db.query(Tickets).filter(
        Tickets.assigned_to == agent_id,
        Tickets.is_closed == False
    ).order_by(Tickets.created_at.desc()).offset(skip).limit(limit).all()

def get_user_tickets(db: Session, user_id: int, skip: int = 0, limit: int = 10):
    """Get all tickets created by a specific user"""
    return db.query(Tickets).filter(
        Tickets.user_id == user_id
    ).order_by(Tickets.created_at.desc()).offset(skip).limit(limit).all()
"adding chat message to ticket"""
def add_chat_message(
    db: Session, 
    ticket_id: int, 
    message: str,
    sender_type: str,
    sender_id: Optional[int] = None,
    ai_response: Optional[str] = None,
    is_internal: bool = False
):
    """Add a chat message to a ticket"""
    chat = TicketChat(
        ticket_id=ticket_id,
        user_chat=message,
        ai_chat=ai_response,
        sender_type=sender_type,
        sender_id=sender_id,
        is_internal=is_internal
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)
    
  
    if sender_type == "agent":
        ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
        if ticket and not ticket.first_response_at:
            ticket.first_response_at = datetime.utcnow()
            db.commit()
    
   
   
   
   
    return chat
def get_ticket_chat_history(db: Session, ticket_id: int, include_internal: bool = False):
    """Get all chat messages for a ticket"""
    query = db.query(TicketChat).filter(TicketChat.ticket_id == ticket_id)
    
    if not include_internal:
        query = query.filter(TicketChat.is_internal == False)
    
    return query.order_by(TicketChat.created_at.asc()).all()




def count_tickets_by_status(db: Session, status: Optional[StatusEnum] = None):
    """Count tickets, optionally filtered by status"""
    query = db.query(Tickets).filter(Tickets.is_closed == False)
    if status:
        query = query.filter(Tickets.status == status)
    return query.count()




"dashboard stats"
def get_ticket_statistics(db: Session):
    """Get comprehensive ticket statistics"""
    return {
        "total": db.query(Tickets).count(),
        "open": db.query(Tickets).filter(Tickets.is_closed == False).count(),
        "closed": db.query(Tickets).filter(Tickets.is_closed == True).count(),
        "untreated": count_tickets_by_status(db, StatusEnum.untreated),
        "ai_processed": count_tickets_by_status(db, StatusEnum.ai_processed),
        "ai_resolved": count_tickets_by_status(db, StatusEnum.ai_resolved),
        "treated": count_tickets_by_status(db, StatusEnum.treated),
        "escalated": count_tickets_by_status(db, StatusEnum.escalated),
        "unassigned": db.query(Tickets).filter(
            Tickets.assigned_to.is_(None),
            Tickets.is_closed == False
        ).count(),
        "by_priority": {
            "low": db.query(Tickets).filter(
                Tickets.priority == PriorityEnum.low,
                Tickets.is_closed == False
            ).count(),
            "medium": db.query(Tickets).filter(
                Tickets.priority == PriorityEnum.medium,
                Tickets.is_closed == False
            ).count(),
            "high": db.query(Tickets).filter(
                Tickets.priority == PriorityEnum.high,
                Tickets.is_closed == False
            ).count(),
            "critical": db.query(Tickets).filter(
                Tickets.priority == PriorityEnum.critical,
                Tickets.is_closed == False
            ).count(),
        }
    }







def submit_ticket_feedback(
    db: Session, 
    ticket_id: int, 
    is_satisfied: bool,
    feedback_reason: Optional[str] = None,
    user_id: Optional[int] = None
):
    """
    Submit feedback for a resolved/closed ticket.
    Only the ticket creator can submit feedback.
    """
   
    ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
    
    if not ticket:
        return None
    
   
    if user_id and ticket.user_id != user_id:
        raise ValueError("Vous ne pouvez donner un feedback que pour vos propres tickets")
    
   
    if ticket.status not in [StatusEnum.ai_resolved, StatusEnum.treated] and not ticket.is_closed:
        raise ValueError("Le feedback ne peut être soumis que pour les tickets résolus ou fermés")
    
   
    if ticket.is_satisfied is not None:
        raise ValueError("Un feedback a déjà été soumis pour ce ticket")
    
   
    ticket.is_satisfied = is_satisfied
    ticket.feedback_reason = feedback_reason
    
    db.commit()
    db.refresh(ticket)
    
    return ticket























