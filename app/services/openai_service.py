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
        
        # Matn uzunligini cheklash
        max_content_length = 8000  # Ko'proq matn qabul qilish
        if len(book_content) > max_content_length:
            # Aqlli qirqish - boshidan va oxiridan
            half = max_content_length // 2
            book_content = book_content[:half] + "\n\n[...]\n\n" + book_content[-half:]
        
        prompt = f"""
На основе текста книги ответь на вопрос детально и полно:

Текст книги:
{book_content}

Вопрос: {question}

Формат JSON:
{{
    "answer": "подробный и полный ответ на вопрос",
    "confidence": 0.95,
    "context": "отрывок текста, на основе которого дан ответ (максимум 300 символов)"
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
    
    def generate_book_summary(self, book_content: str) -> dict:
        """Kitob xulosasini yaratish"""
        
        # Matnni qisqartirish
        max_length = 10000
        if len(book_content) > max_length:
            book_content = book_content[:max_length] + "..."
        
        prompt = f"""
Создай краткое резюме книги на основе текста:

{book_content}

Формат JSON:
{{
    "summary": "краткое содержание книги (3-5 абзацев)",
    "key_points": ["ключевая мысль 1", "ключевая мысль 2", "ключевая мысль 3"],
    "themes": ["тема 1", "тема 2"],
    "characters": ["персонаж 1", "персонаж 2"] (если есть)
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system",
                        "content": "Вы литературный критик. Создавайте структурированные резюме книг."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                response_format={"type": "json_object"}
            )
            
            return self._parse_json_response(response.choices[0].message.content)
            
        except Exception as e:
            print(f"Ошибка генерации резюме: {e}")
            return {
                "summary": "Не удалось создать резюме книги",
                "key_points": [],
                "themes": [],
                "characters": []
            }
    
    def analyze_reading_progress(self, questions_history: list) -> dict:
        """O'qish progressini tahlil qilish"""
        
        prompt = f"""
Проанализируй историю вопросов читателя и дай рекомендации:

История вопросов:
{json.dumps(questions_history, ensure_ascii=False, indent=2)}

Формат JSON:
{{
    "comprehension_level": "начальный/средний/продвинутый",
    "strong_areas": ["область 1", "область 2"],
    "improvement_areas": ["область для улучшения 1", "область для улучшения 2"],
    "recommendations": ["рекомендация 1", "рекомендация 2"]
}}
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {
                        "role": "system",
                        "content": "Вы педагог и аналитик образования."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                response_format={"type": "json_object"}
            )
            
            return self._parse_json_response(response.choices[0].message.content)
            
        except Exception as e:
            print(f"Ошибка анализа: {e}")
            return {
                "comprehension_level": "средний",
                "strong_areas": [],
                "improvement_areas": [],
                "recommendations": []
            }


# Singleton instance
openai_service = OpenAIService()