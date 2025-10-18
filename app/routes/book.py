from fastapi import APIRouter, UploadFile, File, HTTPException
from app.schemas.models import BookAskRequest, BookAskResponse
from app.services.openai_service import openai_service
from app.services.file_service import FileService
import json
from pathlib import Path

router = APIRouter(prefix="/book", tags=["Книги"])

DB_FILE = Path("uploads/books_db.json")

def load_books_db() -> dict:
    if DB_FILE.exists():
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_books_db(books_db: dict):
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(books_db, f, ensure_ascii=False, indent=2)

books_db = load_books_db()

@router.post("/upload")
async def upload_book(file: UploadFile = File(...), title: str = ""):
    try:
        if not file.filename:
            raise HTTPException(400, "Имя файла не найдено")
            
        extension = "." + file.filename.split(".")[-1].lower()
        if extension not in [".pdf", ".txt", ".docx"]:
            raise HTTPException(400, "Поддерживаются только форматы: PDF, TXT, DOCX")
        
        content = await file.read()
        book_id, file_path = FileService.save_file(content, extension, "books")
        
        if extension == ".pdf":
            text = FileService.extract_text_from_pdf(file_path)
        elif extension == ".docx":
            text = FileService.extract_text_from_docx(file_path)
        else:
            text = FileService.extract_text_from_txt(file_path)
        
        if not text or len(text.strip()) == 0:
            raise HTTPException(400, "Не удалось извлечь текст из файла")
        
        books_db[book_id] = {
            "title": title or file.filename,
            "content": text,
            "pages": max(1, len(text.split('\n\n'))),
            "file_path": file_path
        }
        
        save_books_db(books_db)
        
        return {
            "book_id": book_id,
            "title": books_db[book_id]["title"],
            "pages": books_db[book_id]["pages"],
            "status": "success"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки: {str(e)}")

@router.post("/ask", response_model=BookAskResponse)
async def ask_question(request: BookAskRequest):
    try:
        if request.book_id not in books_db:
            raise HTTPException(404, "Книга не найдена")
        
        book = books_db[request.book_id]
        
        result = openai_service.answer_question(
            book_content=book["content"],
            question=request.question
        )
        
        return BookAskResponse(
            answer=result["answer"],
            confidence=result["confidence"],
            context=result["context"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка ответа: {str(e)}")

@router.get("/list")
async def list_books():
    return {
        "books": [
            {
                "book_id": book_id,
                "title": info["title"],
                "pages": info["pages"]
            }
            for book_id, info in books_db.items()
        ]
    }

@router.delete("/{book_id}")
async def delete_book(book_id: str):
    if book_id not in books_db:
        raise HTTPException(404, "Книга не найдена")
    
    del books_db[book_id]
    
    save_books_db(books_db)
    
    return {"status": "success", "message": "Книга удалена"}

@router.get("/stats")
async def get_stats():
    total_books = len(books_db)
    total_pages = sum(info["pages"] for info in books_db.values())
    
    return {
        "total_books": total_books,
        "total_pages": total_pages
    }