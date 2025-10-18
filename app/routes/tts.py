from fastapi import APIRouter, HTTPException
from app.schemas.models import TTSRequest, TTSResponse
from app.services.openai_service import openai_service
from app.services.file_service import FileService

router = APIRouter(prefix="/tts", tags=["Озвучка"])

@router.post("", response_model=TTSResponse)
async def text_to_speech(request: TTSRequest):
    """Озвучка текста"""
    try:
        # Генерация аудио
        audio_content = openai_service.text_to_speech(
            text=request.text,
            voice=request.voice
        )
        
        # Сохранение аудио
        audio_id, _ = FileService.save_file(audio_content, ".mp3", "audio")
        
        return TTSResponse(
            audio_url=f"/uploads/audio/{audio_id}.mp3",
            status="success"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка генерации аудио: {str(e)}")