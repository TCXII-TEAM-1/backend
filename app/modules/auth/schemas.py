from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from enum import Enum


class RoleEnum(str, Enum):
    """User roles"""
    client = "client"
    agent = "agent"


class UserCreate(BaseModel):
    email: EmailStr
    nom: str
    prenom: str
    password: str
    

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    email: Optional[EmailStr] = None
    profile_picture: Optional[str] = None

class UserRead(BaseModel):
    id: int
    email: str
    nom: str
    prenom: str
    created_at: datetime
    profile_picture: Optional[str] = None
    role: RoleEnum = RoleEnum.client
    is_active: bool = True
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None


# Admin schemas
class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminRead(BaseModel):
    id: int
    email: str
    nom: str
    prenom: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class AdminUserCreate(BaseModel):
    """Schema for admin to create users with role selection"""
    email: EmailStr
    nom: str
    prenom: str
    password: str
    role: RoleEnum  # Admin must specify role

class AdminUserUpdate(BaseModel):
    """Schema for admin to update users"""
    nom: Optional[str] = None
    prenom: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[RoleEnum] = None
    is_active: Optional[bool] = None
