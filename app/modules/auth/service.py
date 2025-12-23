# app/modules/auth/services.py
from fastapi import HTTPException, status, Depends, UploadFile
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
from app.modules.auth.models import User, RoleEnum
from app.modules.auth.schemas import UserCreate, UserLogin, UserRead, UserUpdate, TokenData 
from app.core.config import settings
from app.core.database import get_db
from app.core.file_upload import save_upload_file, delete_file
from sqlalchemy import and_, or_
from typing import Optional, List
from sqlalchemy.orm import Session
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")



def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        return TokenData(user_id=int(user_id))
    except JWTError:
        raise credentials_exception

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    token_data = verify_token(token)
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur non trouvé"
        )
    return user

async def create_user(user_data: UserCreate, db: Session, profile_picture: Optional[UploadFile] = None) -> UserRead:
    logger.info(f"Creating user with email: {user_data.email}")
    logger.info(f"Profile picture provided: {profile_picture.filename if profile_picture and profile_picture.filename else 'None'}")
    
    try:
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            logger.warning(f"User with email {user_data.email} already exists")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Un compte avec cet email existe déjà"
            )
        
        logger.info("Hashing password...")
        hashed_pwd = hash_password(user_data.password)
        
        # Handle profile picture upload
        picture_path = None
        if profile_picture and profile_picture.filename:
            logger.info("Processing profile picture upload...")
            picture_path = await save_upload_file(profile_picture)
            logger.info(f"✓ Profile picture saved: {picture_path}")
        else:
            logger.info("No profile picture to upload")
    
        logger.info("Creating user in database...")
        new_user = User(
            email=user_data.email,
            nom=user_data.nom,
            prenom=user_data.prenom,
            hashed_password=hashed_pwd,
            profile_picture=picture_path,
            role=RoleEnum.client,  # Public registration always creates clients
            is_active=True
        )
    
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        logger.info(f"✓ User created successfully with ID: {new_user.id}")
        return UserRead.model_validate(new_user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"✗ Error creating user: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la création de l'utilisateur: {str(e)}"
        )

def authenticate_user(credentials: UserLogin, db: Session) -> dict:
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
  
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserRead.model_validate(user)
    }

def get_user(user_id: int, db: Session) -> UserRead:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    return UserRead.model_validate(user)

async def update_user(user_id: int, user_data: UserUpdate, current_user: User, db: Session, profile_picture: Optional[UploadFile] = None) -> UserRead:
    
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vous ne pouvez modifier que votre propre profil"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Utilisateur non trouvé"
        )
    
    
    if user_data.email and user_data.email != user.email:
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cet email est déjà utilisé"
            )
    
    # Handle profile picture upload
    if profile_picture and profile_picture.filename:
        # Delete old profile picture if exists
        if user.profile_picture:
            delete_file(user.profile_picture)
        # Save new profile picture
        picture_path = await save_upload_file(profile_picture)
        user.profile_picture = picture_path

    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return UserRead.model_validate(user)




