from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.models import Base, TimestampMixin
from typing import Optional
import enum


class RoleEnum(str, enum.Enum):
    """User roles"""
    client = "client"
    agent = "agent"


class User(Base, TimestampMixin):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    nom = Column(String, nullable=False)
    prenom = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    profile_picture = Column(String, nullable=True)
    role = Column(Enum(RoleEnum), default=RoleEnum.client, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
   
    
    
    
    tickets_created = relationship(
        "Tickets",
        foreign_keys="Tickets.user_id",
        back_populates="user"
    )
    tickets_assigned = relationship(
        "Tickets",
        foreign_keys="Tickets.assigned_to",
        back_populates="assigned_user"
    )
    

class AdminUser(Base, TimestampMixin): 
    __tablename__ = "admin_users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    nom = Column(String, nullable=False)
    prenom = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)