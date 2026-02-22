"""Scene generation endpoints (stub for Phase 1)."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, status

from ..db import get_db
from ..models.scene import SceneCreate, SceneResponse, SceneStatus

router = APIRouter(prefix="/api/scenes", tags=["scenes"])


@router.post("/generate", response_model=SceneResponse, status_code=status.HTTP_202_ACCEPTED)
async def generate_scene(request: SceneCreate):
    """Generate a scene with a character (stub - returns pending)."""
    # Verify character exists
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT id FROM characters WHERE id = ?",
            (request.character_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Character {request.character_id} not found"
            )
        
        # Create scene record
        scene_id = f"scene_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc).isoformat()
        
        await db.execute(
            """
            INSERT INTO scenes (id, character_id, status, pose, expression, background, style, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                scene_id,
                request.character_id,
                SceneStatus.PENDING.value,
                request.pose,
                request.expression,
                request.background,
                request.style,
                now
            )
        )
        await db.commit()
    
    return SceneResponse(
        id=scene_id,
        character_id=request.character_id,
        status=SceneStatus.PENDING,
        pose=request.pose,
        expression=request.expression,
        background=request.background,
        style=request.style,
        created_at=datetime.fromisoformat(now)
    )


@router.get("/{scene_id}", response_model=SceneResponse)
async def get_scene(scene_id: str):
    """Get scene status and result."""
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM scenes WHERE id = ?",
            (scene_id,)
        )
        row = await cursor.fetchone()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scene {scene_id} not found"
        )
    
    image_url = f"/outputs/{row['id']}.png" if row["image_path"] else None
    
    return SceneResponse(
        id=row["id"],
        character_id=row["character_id"],
        status=SceneStatus(row["status"]),
        image_url=image_url,
        pose=row["pose"],
        expression=row["expression"],
        background=row["background"],
        style=row["style"],
        created_at=datetime.fromisoformat(row["created_at"])
    )


@router.get("", response_model=list[SceneResponse])
async def list_scenes(character_id: Optional[str] = None):
    """List all scenes, optionally filtered by character."""
    async with get_db() as db:
        if character_id:
            cursor = await db.execute(
                "SELECT * FROM scenes WHERE character_id = ? ORDER BY created_at DESC",
                (character_id,)
            )
        else:
            cursor = await db.execute("SELECT * FROM scenes ORDER BY created_at DESC")
        rows = await cursor.fetchall()
    
    scenes = []
    for row in rows:
        image_url = f"/outputs/{row['id']}.png" if row["image_path"] else None
        scenes.append(SceneResponse(
            id=row["id"],
            character_id=row["character_id"],
            status=SceneStatus(row["status"]),
            image_url=image_url,
            pose=row["pose"],
            expression=row["expression"],
            background=row["background"],
            style=row["style"],
            created_at=datetime.fromisoformat(row["created_at"])
        ))
    
    return scenes
