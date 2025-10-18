from fastapi import APIRouter, HTTPException
from app.schemas.models import FlashcardRequest, FlashcardResponse
from app.services.openai_service import openai_service

router = APIRouter(prefix="/flashcard", tags=["Карточки"])

@router.post("/generate", response_model=FlashcardResponse)
async def generate_flashcard(request: FlashcardRequest):
    """Создать обучающую карточку"""
    try:
        result = openai_service.generate_flashcard(
            word=request.word,
            source_lang=request.source_lang,
            target_lang=request.target_lang
        )
        
        return FlashcardResponse(
            word=request.word,
            translation=result["translation"],
            association=result["association"],
            image_url=result["image_url"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка создания карточки: {str(e)}")