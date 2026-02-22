"""Scene models for Canvas API."""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class SceneStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class SceneCreate(BaseModel):
    """Request model for generating a scene."""
    character_id: str
    pose: Optional[str] = Field(None, max_length=200)
    expression: Optional[str] = Field(None, max_length=200)
    background: Optional[str] = Field(None, max_length=500)
    style: Optional[str] = Field(None, max_length=200)


class SceneResponse(BaseModel):
    """Response model for scene operations."""
    id: str
    character_id: str
    status: SceneStatus
    image_url: Optional[str] = None
    pose: Optional[str] = None
    expression: Optional[str] = None
    background: Optional[str] = None
    style: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class Scene(BaseModel):
    """Internal scene model."""
    id: str
    character_id: str
    status: SceneStatus
    image_path: Optional[str] = None
    pose: Optional[str] = None
    expression: Optional[str] = None
    background: Optional[str] = None
    style: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
