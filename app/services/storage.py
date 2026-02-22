"""File storage service for reference images and outputs."""

import shutil
from pathlib import Path
from typing import BinaryIO
import uuid

DATA_DIR = Path(__file__).parent.parent.parent / "data"
CHARACTERS_DIR = DATA_DIR / "characters"
OUTPUTS_DIR = DATA_DIR / "outputs"


class StorageService:
    """Handle file storage for images."""
    
    def __init__(self):
        CHARACTERS_DIR.mkdir(parents=True, exist_ok=True)
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    
    def save_reference_image(
        self, 
        character_id: str, 
        image_data: bytes, 
        filename: str
    ) -> str:
        """Save a reference image for a character.
        
        Returns the relative path to the saved file.
        """
        # Create character directory
        char_dir = CHARACTERS_DIR / character_id
        char_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename preserving extension
        ext = Path(filename).suffix.lower() or ".png"
        unique_name = f"{uuid.uuid4().hex[:8]}{ext}"
        file_path = char_dir / unique_name
        
        # Write image
        file_path.write_bytes(image_data)
        
        return str(file_path.relative_to(DATA_DIR))
    
    def get_reference_images(self, character_id: str) -> list[Path]:
        """Get all reference images for a character."""
        char_dir = CHARACTERS_DIR / character_id
        if not char_dir.exists():
            return []
        return list(char_dir.glob("*"))
    
    def get_reference_image_path(self, relative_path: str) -> Path:
        """Get absolute path from relative path."""
        return DATA_DIR / relative_path
    
    def delete_character_images(self, character_id: str) -> bool:
        """Delete all images for a character."""
        char_dir = CHARACTERS_DIR / character_id
        if char_dir.exists():
            shutil.rmtree(char_dir)
            return True
        return False
    
    def save_output_image(
        self, 
        scene_id: str, 
        image_data: bytes
    ) -> str:
        """Save a generated scene image.
        
        Returns the relative path to the saved file.
        """
        file_path = OUTPUTS_DIR / f"{scene_id}.png"
        file_path.write_bytes(image_data)
        return str(file_path.relative_to(DATA_DIR))


# Singleton instance
storage_service = StorageService()
