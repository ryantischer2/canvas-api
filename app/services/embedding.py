"""Face embedding extraction using InsightFace."""

import io
import logging
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

# Lazy load InsightFace (it's heavy)
_face_analyzer = None


def _get_analyzer():
    """Lazy-load the face analyzer."""
    global _face_analyzer
    if _face_analyzer is None:
        try:
            from insightface.app import FaceAnalysis
            
            # Use CPU provider for Mac compatibility
            _face_analyzer = FaceAnalysis(
                name="buffalo_l",
                providers=["CPUExecutionProvider"]
            )
            _face_analyzer.prepare(ctx_id=-1)  # -1 = CPU
            logger.info("InsightFace initialized with CPU provider")
        except Exception as e:
            logger.error(f"Failed to initialize InsightFace: {e}")
            raise RuntimeError(f"InsightFace initialization failed: {e}")
    return _face_analyzer


class EmbeddingService:
    """Extract and manage face embeddings."""
    
    def extract_embedding(self, image_path: Path) -> Optional[np.ndarray]:
        """Extract face embedding from an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Face embedding as numpy array, or None if no face found
        """
        try:
            # Load image
            img = Image.open(image_path)
            if img.mode != "RGB":
                img = img.convert("RGB")
            img_array = np.array(img)
            
            # Get face analyzer
            analyzer = _get_analyzer()
            
            # Detect faces and get embeddings
            faces = analyzer.get(img_array)
            
            if not faces:
                logger.warning(f"No face detected in {image_path}")
                return None
            
            # Return embedding of the largest face (by bbox area)
            largest_face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
            return largest_face.embedding
            
        except Exception as e:
            logger.error(f"Embedding extraction failed for {image_path}: {e}")
            return None
    
    def extract_embedding_from_bytes(self, image_data: bytes) -> Optional[np.ndarray]:
        """Extract face embedding from image bytes."""
        try:
            img = Image.open(io.BytesIO(image_data))
            if img.mode != "RGB":
                img = img.convert("RGB")
            img_array = np.array(img)
            
            analyzer = _get_analyzer()
            faces = analyzer.get(img_array)
            
            if not faces:
                return None
            
            largest_face = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
            return largest_face.embedding
            
        except Exception as e:
            logger.error(f"Embedding extraction from bytes failed: {e}")
            return None
    
    def average_embeddings(self, embeddings: list[np.ndarray]) -> np.ndarray:
        """Average multiple embeddings into one representative embedding."""
        if not embeddings:
            raise ValueError("No embeddings to average")
        return np.mean(embeddings, axis=0)
    
    def compare_embeddings(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray
    ) -> float:
        """Compare two embeddings using cosine similarity.
        
        Returns a value between -1 and 1, where 1 means identical.
        """
        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return float(np.dot(embedding1, embedding2) / (norm1 * norm2))
    
    def serialize_embedding(self, embedding: np.ndarray) -> bytes:
        """Serialize embedding to bytes for database storage."""
        buffer = io.BytesIO()
        np.save(buffer, embedding)
        return buffer.getvalue()
    
    def deserialize_embedding(self, data: bytes) -> np.ndarray:
        """Deserialize embedding from bytes."""
        buffer = io.BytesIO(data)
        return np.load(buffer)


# Singleton instance
embedding_service = EmbeddingService()
