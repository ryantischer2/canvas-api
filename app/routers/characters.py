"""Character CRUD endpoints."""

import json
import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from ..db import get_db
from ..models.character import CharacterCreate, CharacterResponse
from ..services.storage import storage_service
from ..services.embedding import embedding_service

router = APIRouter(prefix="/api/characters", tags=["characters"])


@router.post("", response_model=CharacterResponse, status_code=status.HTTP_201_CREATED)
async def create_character(
    name: str = Form(...),
    style_notes: Optional[str] = Form(None),
    reference_images: list[UploadFile] = File(default=[])
):
    """Create a new character with optional reference images."""
    character_id = f"char_{uuid.uuid4().hex[:12]}"
    now = datetime.now(timezone.utc).isoformat()
    
    # Save reference images
    image_paths = []
    embeddings = []
    
    for upload in reference_images:
        if upload.content_type and not upload.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {upload.filename} is not an image"
            )
        
        image_data = await upload.read()
        path = storage_service.save_reference_image(
            character_id, 
            image_data, 
            upload.filename or "image.png"
        )
        image_paths.append(path)
        
        # Extract embedding
        full_path = storage_service.get_reference_image_path(path)
        embedding = embedding_service.extract_embedding(full_path)
        if embedding is not None:
            embeddings.append(embedding)
    
    # Average embeddings if we have any
    final_embedding = None
    if embeddings:
        avg_embedding = embedding_service.average_embeddings(embeddings)
        final_embedding = embedding_service.serialize_embedding(avg_embedding)
    
    # Save to database
    async with get_db() as db:
        await db.execute(
            """
            INSERT INTO characters (id, name, style_notes, embedding, reference_images, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                character_id,
                name,
                style_notes,
                final_embedding,
                json.dumps(image_paths),
                now,
                now
            )
        )
        await db.commit()
    
    return CharacterResponse(
        id=character_id,
        name=name,
        style_notes=style_notes,
        reference_count=len(image_paths),
        has_embedding=final_embedding is not None,
        created_at=datetime.fromisoformat(now),
        updated_at=datetime.fromisoformat(now)
    )


@router.get("", response_model=list[CharacterResponse])
async def list_characters():
    """List all characters."""
    async with get_db() as db:
        cursor = await db.execute("SELECT * FROM characters ORDER BY created_at DESC")
        rows = await cursor.fetchall()
    
    characters = []
    for row in rows:
        ref_images = json.loads(row["reference_images"]) if row["reference_images"] else []
        characters.append(CharacterResponse(
            id=row["id"],
            name=row["name"],
            style_notes=row["style_notes"],
            reference_count=len(ref_images),
            has_embedding=row["embedding"] is not None,
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"])
        ))
    
    return characters


@router.get("/{character_id}", response_model=CharacterResponse)
async def get_character(character_id: str):
    """Get a character by ID."""
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM characters WHERE id = ?",
            (character_id,)
        )
        row = await cursor.fetchone()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Character {character_id} not found"
        )
    
    ref_images = json.loads(row["reference_images"]) if row["reference_images"] else []
    return CharacterResponse(
        id=row["id"],
        name=row["name"],
        style_notes=row["style_notes"],
        reference_count=len(ref_images),
        has_embedding=row["embedding"] is not None,
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"])
    )


@router.post("/{character_id}/references", response_model=CharacterResponse)
async def add_reference_images(
    character_id: str,
    reference_images: list[UploadFile] = File(...)
):
    """Add reference images to an existing character."""
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT * FROM characters WHERE id = ?",
            (character_id,)
        )
        row = await cursor.fetchone()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Character {character_id} not found"
        )
    
    # Load existing data
    existing_paths = json.loads(row["reference_images"]) if row["reference_images"] else []
    existing_embedding = None
    if row["embedding"]:
        existing_embedding = embedding_service.deserialize_embedding(row["embedding"])
    
    # Save new images and extract embeddings
    new_paths = []
    new_embeddings = []
    
    for upload in reference_images:
        if upload.content_type and not upload.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {upload.filename} is not an image"
            )
        
        image_data = await upload.read()
        path = storage_service.save_reference_image(
            character_id,
            image_data,
            upload.filename or "image.png"
        )
        new_paths.append(path)
        
        full_path = storage_service.get_reference_image_path(path)
        embedding = embedding_service.extract_embedding(full_path)
        if embedding is not None:
            new_embeddings.append(embedding)
    
    # Combine embeddings
    all_embeddings = []
    if existing_embedding is not None:
        all_embeddings.append(existing_embedding)
    all_embeddings.extend(new_embeddings)
    
    final_embedding = None
    if all_embeddings:
        avg_embedding = embedding_service.average_embeddings(all_embeddings)
        final_embedding = embedding_service.serialize_embedding(avg_embedding)
    
    # Update database
    all_paths = existing_paths + new_paths
    now = datetime.now(timezone.utc).isoformat()
    
    async with get_db() as db:
        await db.execute(
            """
            UPDATE characters 
            SET reference_images = ?, embedding = ?, updated_at = ?
            WHERE id = ?
            """,
            (json.dumps(all_paths), final_embedding, now, character_id)
        )
        await db.commit()
    
    return CharacterResponse(
        id=row["id"],
        name=row["name"],
        style_notes=row["style_notes"],
        reference_count=len(all_paths),
        has_embedding=final_embedding is not None,
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(now)
    )


@router.delete("/{character_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_character(character_id: str):
    """Delete a character and all its reference images."""
    async with get_db() as db:
        cursor = await db.execute(
            "SELECT id FROM characters WHERE id = ?",
            (character_id,)
        )
        row = await cursor.fetchone()
        
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Character {character_id} not found"
            )
        
        await db.execute("DELETE FROM characters WHERE id = ?", (character_id,))
        await db.commit()
    
    # Delete files
    storage_service.delete_character_images(character_id)
