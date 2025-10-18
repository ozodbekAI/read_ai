from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import settings
from app.routes import translate, tts, flashcard, book

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))


# Upload papkalarini yaratish
for folder in ["books", "audio", "images"]:
    Path(f"uploads/{folder}").mkdir(parents=True, exist_ok=True)

# App yaratish
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Routes
app.include_router(translate.router, prefix="/api")
app.include_router(tts.router, prefix="/api")
app.include_router(flashcard.router, prefix="/api")
app.include_router(book.router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": "Read AI API",
        "version": settings.VERSION,
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)