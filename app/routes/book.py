from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from app.schemas.models import BookAskRequest, BookAskResponse
from app.services.openai_service import openai_service
from app.services.file_service import FileService
from typing import Optional
import json
from pathlib import Path
from datetime import datetime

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
async def upload_book(
    file: UploadFile = File(...), 
    title: Optional[str] = Form(None),
    author: Optional[str] = Form(None),
    description: Optional[str] = Form(None)
):
    try:
        if not file.filename:
            raise HTTPException(400, "Имя файла не найдено")
        
        supported_formats = [".pdf", ".txt", ".docx", ".epub", ".rtf", ".odt", ".doc", ".md"]
        extension = "." + file.filename.split(".")[-1].lower()
        
        if extension not in supported_formats:
            raise HTTPException(
                400, 
                f"Формат {extension} не поддерживается. Поддерживаемые форматы: {', '.join(supported_formats)}"
            )
        
        content = await file.read()
        file_size = len(content)
        
        book_id, file_path = FileService.save_file(content, extension, "books")
        
        try:
            if extension == ".pdf":
                text = FileService.extract_text_from_pdf(file_path)
            elif extension in [".docx", ".doc"]:
                text = FileService.extract_text_from_docx(file_path)
            elif extension == ".epub":
                text = FileService.extract_text_from_epub(file_path)
            elif extension == ".rtf":
                text = FileService.extract_text_from_rtf(file_path)
            elif extension == ".odt":
                text = FileService.extract_text_from_odt(file_path)
            elif extension == ".md":
                text = FileService.extract_text_from_markdown(file_path)
            else:  # .txt va boshqalar
                text = FileService.extract_text_from_txt(file_path)
        except Exception as e:
            raise HTTPException(400, f"Ошибка извлечения текста: {str(e)}")
        
        if not text or len(text.strip()) == 0:
            raise HTTPException(400, "Не удалось извлечь текст из файла")
        
        words = len(text.split())
        characters = len(text)
        paragraphs = len([p for p in text.split('\n\n') if p.strip()])
        estimated_pages = max(1, words // 250)  # ~250 so'z = 1 sahifa
        
        books_db[book_id] = {
            "title": title or file.filename,
            "author": author or "Unknown",
            "description": description or "",
            "content": text,
            "file_name": file.filename,
            "file_type": extension,
            "file_size": file_size,
            "file_path": file_path,
            "statistics": {
                "pages": estimated_pages,
                "words": words,
                "characters": characters,
                "paragraphs": paragraphs
            },
            "uploaded_at": datetime.now().isoformat(),
            "last_accessed": datetime.now().isoformat()
        }
        
        save_books_db(books_db)
        
        return {
            "book_id": book_id,
            "title": books_db[book_id]["title"],
            "author": books_db[book_id]["author"],
            "file_type": extension,
            "statistics": books_db[book_id]["statistics"],
            "status": "success",
            "message": "Книга успешно загружена"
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
        
        books_db[request.book_id]["last_accessed"] = datetime.now().isoformat()
        save_books_db(books_db)
        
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
        "total": len(books_db),
        "books": [
            {
                "book_id": book_id,
                "title": info["title"],
                "author": info.get("author", "Unknown"),
                "file_type": info.get("file_type", "unknown"),
                "statistics": info.get("statistics", {}),
                "uploaded_at": info.get("uploaded_at", ""),
                "last_accessed": info.get("last_accessed", "")
            }
            for book_id, info in books_db.items()
        ]
    }

@router.get("/{book_id}")
async def get_book_details(book_id: str):
    if book_id not in books_db:
        raise HTTPException(404, "Книга не найдена")
    
    book = books_db[book_id]
    
    return {
        "book_id": book_id,
        "title": book["title"],
        "author": book.get("author", "Unknown"),
        "description": book.get("description", ""),
        "file_name": book.get("file_name", ""),
        "file_type": book.get("file_type", ""),
        "file_size": book.get("file_size", 0),
        "statistics": book.get("statistics", {}),
        "uploaded_at": book.get("uploaded_at", ""),
        "last_accessed": book.get("last_accessed", ""),
        "preview": book["content"][:500] + "..." if len(book["content"]) > 500 else book["content"]
    }

@router.delete("/{book_id}")
async def delete_book(book_id: str):
    if book_id not in books_db:
        raise HTTPException(404, "Книга не найдена")
    
    try:
        file_path = Path(books_db[book_id]["file_path"])
        if file_path.exists():
            file_path.unlink()
    except:
        pass
    
    del books_db[book_id]
    save_books_db(books_db)
    
    return {"status": "success", "message": "Книга удалена"}

@router.get("/stats/overview")
async def get_stats():
    total_books = len(books_db)
    total_pages = sum(info.get("statistics", {}).get("pages", 0) for info in books_db.values())
    total_words = sum(info.get("statistics", {}).get("words", 0) for info in books_db.values())
    total_size = sum(info.get("file_size", 0) for info in books_db.values())
    
    formats_stats = {}
    for info in books_db.values():
        file_type = info.get("file_type", "unknown")
        formats_stats[file_type] = formats_stats.get(file_type, 0) + 1
    
    most_accessed = sorted(
        books_db.items(),
        key=lambda x: x[1].get("last_accessed", ""),
        reverse=True
    )[:5]
    
    return {
        "overview": {
            "total_books": total_books,
            "total_pages": total_pages,
            "total_words": total_words,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "formats": formats_stats
        },
        "most_accessed": [
            {
                "book_id": book_id,
                "title": info["title"],
                "last_accessed": info.get("last_accessed", "")
            }
            for book_id, info in most_accessed
        ]
    }

@router.post("/{book_id}/summary")
async def generate_summary(book_id: str):
    if book_id not in books_db:
        raise HTTPException(404, "Книга не найдена")
    
    book = books_db[book_id]
    
    try:
        summary = openai_service.generate_book_summary(book["content"])
        return {
            "book_id": book_id,
            "title": book["title"],
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(500, f"Ошибка генерации резюме: {str(e)}")

@router.get("/search/{query}")
async def search_books(query: str):
    query_lower = query.lower()
    results = []
    
    for book_id, info in books_db.items():
        title_match = query_lower in info["title"].lower()
        author_match = query_lower in info.get("author", "").lower()
        content_match = query_lower in info["content"][:1000].lower()
        
        if title_match or author_match or content_match:
            results.append({
                "book_id": book_id,
                "title": info["title"],
                "author": info.get("author", "Unknown"),
                "relevance": "high" if title_match else "medium" if author_match else "low"
            })
    
    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }