# Canvas API - MVP Spec (Due: Sunday Feb 22)

## What We're Building

An API-first illustration platform. MVP focus: **Character Consistency**.

## Core Features (MVP)

### 1. Character Registry
- Upload reference images (1-3 per character)
- Extract face embeddings (use InsightFace or similar)  
- Store character profile (name, refs, embeddings, style notes)
- API: POST /characters, GET /characters/:id

### 2. Scene Generation
- Compose scenes with registered characters
- Input: character_id, pose, expression, background, style
- Output: Consistent image with that character
- API: POST /scenes/generate

### 3. Rendering Engine
- Use PuLID + FLUX.1-dev for consistency
- Can run on Spark (192.168.1.153) or use Replicate API as fallback
- Consistency check: compare face embeddings before/after

## Tech Stack
- **Backend:** Python FastAPI
- **Database:** SQLite (simple for MVP)
- **Image Processing:** PIL, InsightFace
- **ML:** Diffusers, PuLID, FLUX.1-dev
- **Storage:** Local filesystem initially

## API Shape

```
POST /api/characters
{
  "name": "Hero",
  "reference_images": ["base64...", "base64..."],
  "style_notes": "anime style, blue hair"
}
→ { "character_id": "char_123", "status": "ready" }

POST /api/scenes/generate
{
  "character_id": "char_123",
  "pose": "standing, arms crossed",
  "expression": "confident smile", 
  "background": "city skyline at sunset",
  "style": "comic book"
}
→ { "scene_id": "scene_456", "image_url": "/outputs/scene_456.png" }

GET /api/scenes/:id
→ { "status": "completed", "image_url": "...", "metadata": {...} }
```

## Directory Structure
```
canvas-api/
├── app/
│   ├── main.py           # FastAPI app
│   ├── routers/
│   │   ├── characters.py
│   │   └── scenes.py
│   ├── models/
│   │   ├── character.py
│   │   └── scene.py
│   ├── services/
│   │   ├── embedding.py  # Face embedding extraction
│   │   ├── renderer.py   # PuLID/FLUX rendering
│   │   └── storage.py    # File storage
│   └── db.py             # SQLite setup
├── data/
│   ├── characters/       # Reference images
│   └── outputs/          # Generated scenes
├── requirements.txt
├── Dockerfile
└── README.md
```

## Phase 1 (Friday Night)
- [ ] FastAPI skeleton
- [ ] Character CRUD with SQLite
- [ ] Reference image upload/storage
- [ ] Face embedding extraction (InsightFace)

## Phase 2 (Saturday)
- [ ] PuLID + FLUX integration (Replicate API first, Spark later)
- [ ] Scene generation endpoint
- [ ] Basic consistency verification

## Phase 3 (Sunday)
- [ ] Simple web UI (upload character, generate scene)
- [ ] Error handling, edge cases
- [ ] Documentation
- [ ] Demo ready

## Resources
- PuLID paper: https://arxiv.org/abs/2404.16022
- PuLID GitHub: https://github.com/ToTheBeginning/PuLID
- FLUX.1-dev: https://huggingface.co/black-forest-labs/FLUX.1-dev
- Replicate PuLID: https://replicate.com/zsxkib/pulid

## Notes
- Spark GPU: NVIDIA Grace (192.168.1.153), can run FLUX
- Replicate fallback: $0.03-0.05 per generation
- Focus on working first, optimize later
