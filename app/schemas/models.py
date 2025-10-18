from pydantic import BaseModel
from typing import Optional, List

# Tarjima
class TranslateRequest(BaseModel):
    text: str
    from_lang: str
    to_lang: str

class TranslateResponse(BaseModel):
    original: str
    translated: str
    from_lang: str
    to_lang: str

# Text-to-Speech
class TTSRequest(BaseModel):
    text: str
    language: str = "ru"
    voice: str = "alloy"

class TTSResponse(BaseModel):
    audio_url: str
    status: str

# Flashcard
class FlashcardRequest(BaseModel):
    word: str
    source_lang: str
    target_lang: str

class FlashcardResponse(BaseModel):
    word: str
    translation: str
    association: str
    image_url: str

# Book
class BookAskRequest(BaseModel):
    book_id: str
    question: str

class BookAskResponse(BaseModel):
    answer: str
    confidence: float
    context: str