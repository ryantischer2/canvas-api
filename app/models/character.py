"""Character models for Canvas API."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class CharacterCreate(BaseModel):
    """Request model for creating a character."""
    name: str = Field(..., min_length=1, max_length=100)
    style_notes: Optional[str] = Field(None, max_length=500)


class CharacterResponse(BaseModel):
    """Response model for character operations."""
    id: str
    name: str
    style_notes: Optional[str] = None
    reference_count: int = 0
    has_embedding: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class Character(BaseModel):
    """Internal character model."""
    id: str
    name: str
    style_notes: Optional[str] = None
    embedding: Optional[bytes] = None  # Serialized numpy array
    reference_images: list[str] = []  # Paths to reference images
    created_at: datetime
    updated_at: datetime
