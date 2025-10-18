from openai import OpenAI
from app.config import settings
import json
import re

class OpenAIService:
    """OpenAI API bilan ishlash"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    def _parse_json_response(self, content: str) -> dict:
        """JSON javobni parse qilish"""
        content = content.strip()
        
        # Markdown code block ni olib tashlash
        if content.startswith("```"):
            content = re.sub(r'^```(?:json)?\s*', '', content)
            content = re.sub(r'\s*```$', '', content)
            content = content.strip()
        
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            print(f"JSON parse ошибка: {e}")
            print(f"Контент: {content[:200]}")
            raise ValueError(f"JSON parse ошибка: {str(e)}")
    
    def translate(self, text: str, from_lang: str, to_lang: str) -> str:
        """Перевод текста"""
        response = self.client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {
                    "role": "system", 
                    "content": f"Вы профессиональный переводчик. Переведите текст с {from_lang} на {to_lang}. Верните только перевод, ничего больше."
                },
                {"role": "user", "content": text}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content.strip()
    
    def text_to_speech(self, text: str, voice: str) -> bytes:
        """Генерация аудио"""
        response = self.client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text
        )
        return response.content
    
    def generate_flashcard(self, word: str, source_lang: str, target_lang: str) -> dict:
        """Создание обучающей карточки"""
        
        # 1. Перевод и ассоциация
        prompt = f"""
Создай перевод и яркую ассоциацию для запоминания слова:

Слово: {word}
Язык: {source_lang} -> {target_lang}

Формат JSON:
{{
    "translation": "перевод слова",
    "association": "яркая и запоминающаяся ассоциация или история"
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system", 
                        "content": "Вы учитель иностранных языков. Всегда отвечайте в правильном JSON формате."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            result = self._parse_json_response(response.choices[0].message.content)
            
        except Exception as e:
            print(f"Ошибка генерации карточки: {e}")
            result = {
                "translation": word,
                "association": f"Это слово на языке {target_lang}: {word}"
            }
        
        # 2. Генерация изображения
        try:
            image_prompt = f"Simple, minimalist illustration of '{word}', educational style, clean background, vibrant colors"
            
            image_response = self.client.images.generate(
                model="dall-e-3",
                prompt=image_prompt,
                size="1024x1024",
                quality="standard",
                n=1
            )
            result["image_url"] = image_response.data[0].url
            
        except Exception as e:
            print(f"Ошибка генерации изображения: {e}")
            result["image_url"] = f"https://via.placeholder.com/400/4A90E2/ffffff?text={word}"
        
        return result
    
    def answer_question(self, book_content: str, question: str) -> dict:
        """Ответы на вопросы по книге"""
        
        # Ограничение длины текста
        max_content_length = 3000
        if len(book_content) > max_content_length:
            book_content = book_content[:max_content_length] + "..."
        
        prompt = f"""
На основе текста книги ответь на вопрос:

Текст книги:
{book_content}

Вопрос: {question}

Формат JSON:
{{
    "answer": "подробный ответ на вопрос",
    "confidence": 0.95,
    "context": "отрывок текста, на основе которого дан ответ (максимум 200 символов)"
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system",
                        "content": "Вы аналитик книг. Отвечайте только на основе предоставленного текста. Возвращайте ответ в JSON формате."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                response_format={"type": "json_object"}
            )
            
            result = self._parse_json_response(response.choices[0].message.content)
            
            # Проверка полей
            if "confidence" not in result:
                result["confidence"] = 0.8
            if "context" not in result:
                result["context"] = ""
            
            # Ограничение длины контекста
            if len(result["context"]) > 300:
                result["context"] = result["context"][:300] + "..."
            
        except Exception as e:
            print(f"Ошибка ответа на вопрос: {e}")
            result = {
                "answer": "Произошла ошибка при ответе на вопрос. Пожалуйста, попробуйте снова.",
                "confidence": 0.0,
                "context": ""
            }
        
        return result


# Singleton instance
openai_service = OpenAIService()