from fastapi import APIRouter, HTTPException
from app.schemas.models import TranslateRequest, TranslateResponse
from app.services.openai_service import openai_service

router = APIRouter(prefix="/translate", tags=["Перевод"])

@router.post("", response_model=TranslateResponse)
async def translate(request: TranslateRequest):
    try:
        translated = openai_service.translate(
            text=request.text,
            from_lang=request.from_lang,
            to_lang=request.to_lang
        )
        
        return TranslateResponse(
            original=request.text,
            translated=translated,
            from_lang=request.from_lang,
            to_lang=request.to_lang
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка перевода: {str(e)}")