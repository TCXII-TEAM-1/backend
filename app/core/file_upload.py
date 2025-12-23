import os
import uuid
from pathlib import Path
from typing import Optional
from fastapi import UploadFile, HTTPException
import shutil
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define upload directory
UPLOAD_DIR = Path("uploads/profile_pictures")
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def create_upload_dir():
    """Create upload directory if it doesn't exist"""
    try:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Upload directory ready: {UPLOAD_DIR}")
    except Exception as e:
        logger.error(f"✗ Failed to create upload directory: {e}")
        raise

def validate_image_file(file: UploadFile) -> bool:
    """Validate that the uploaded file is an image"""
    logger.info(f"Validating file: {file.filename if file else 'None'}")
    
    if not file:
        logger.warning("No file provided")
        return False
    
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    logger.info(f"File extension: {file_ext}")
    
    if file_ext not in ALLOWED_EXTENSIONS:
        logger.error(f"Invalid file type: {file_ext}")
        raise HTTPException(
            status_code=400,
            detail=f"Type de fichier non autorisé. Formats acceptés: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    logger.info(f"✓ File validation passed")
    return True

async def save_upload_file(file: UploadFile) -> str:
    """
    Save uploaded file and return the relative path
    
    Args:
        file: The uploaded file
        
    Returns:
        str: Relative path to the saved file
    """
    logger.info(f"Starting file upload process for: {file.filename}")
    
    try:
        create_upload_dir()
        validate_image_file(file)
        
        # Generate unique filename
        file_ext = Path(file.filename).suffix.lower()
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        
        # Use forward slashes for the relative path (works in URLs and is cross-platform)
        relative_path = f"uploads/profile_pictures/{unique_filename}"
        
        # Get the absolute path for saving
        file_path = UPLOAD_DIR / unique_filename
        
        logger.info(f"Saving file to: {file_path}")
        
        # Save file
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"✓ File saved successfully: {file_path}")
        logger.info(f"Returning relative path: {relative_path}")
        return relative_path
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"✗ Error saving file: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la sauvegarde du fichier: {str(e)}"
        )
    finally:
        try:
            await file.close()
        except Exception as e:
            logger.warning(f"Error closing file: {e}")

def delete_file(file_path: Optional[str]):
    """
    Delete a file from the filesystem
    
    Args:
        file_path: Relative path to the file to delete
    """
    if not file_path:
        return
    
    try:
        full_path = Path(file_path)
        if full_path.exists() and full_path.is_file():
            full_path.unlink()
            logger.info(f"✓ Deleted old file: {file_path}")
    except Exception as e:
        logger.error(f"✗ Error deleting file {file_path}: {str(e)}")
