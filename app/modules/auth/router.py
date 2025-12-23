from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.modules.auth.schemas import UserCreate, UserLogin, UserRead, UserUpdate, Token , TokenData 
from app.modules.auth import service as services
from app.modules.auth.models import User
from app.core.database import get_db
from typing import Optional
from pydantic import ValidationError
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/registers", response_model=UserRead, status_code=201)
async def register(
    email: str = Form(...),
    nom: str = Form(...),
    prenom: str = Form(...),
    password: str = Form(...),
    profile_picture: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    logger.info(f"Register endpoint called with email: {email}")
    try:
        user_data = UserCreate(email=email, nom=nom, prenom=prenom, password=password)
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error creating UserCreate: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    
    return await services.create_user(user_data, db, profile_picture)

@router.post("/login")
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    
    return services.authenticate_user(credentials, db)

@router.get("/me", response_model=UserRead)
def get_current_user_profile(current_user: User = Depends(services.get_current_user)):
       return UserRead.model_validate(current_user)

@router.get("/profile/{user_id}", response_model=UserRead)
def get_profile(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(services.get_current_user)
):
    
    return services.get_user(user_id, db)

@router.put("/profile/{user_id}", response_model=UserRead)
async def update_profile(
    user_id: int, 
    nom: Optional[str] = Form(None),
    prenom: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    profile_picture: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(services.get_current_user)
):
    user_data = UserUpdate(nom=nom, prenom=prenom, email=email)
    return await services.update_user(user_id, user_data, current_user, db, profile_picture)


