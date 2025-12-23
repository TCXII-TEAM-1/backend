from fastapi import HTTPException, status, Depends
from app.modules.auth.services import get_current_user
from app.modules.auth.models import User
from app.modules.tickets.models import Tickets
from sqlalchemy.orm import Session
from app.core.database import get_db

class PermissionService:
    @staticmethod

        if current_user.role != "agent":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Accès refusé: Réservé aux agents"
            )
        return current_user

    @staticmethod
    def is_ticket_owner(
        ticket_id: int, 
        current_user: User = Depends(get_current_user), 
        db: Session = Depends(get_db)
    ):

        ticket = db.query(Tickets).filter(Tickets.id == ticket_id).first()
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket non trouvé")
        
        if ticket.user_id != current_user.id and current_user.role != "agent":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas l'autorisation d'accéder à ce ticket"
            )
        return ticket




