import PyPDF2
import docx
from pathlib import Path
import uuid

class FileService:
    
    @staticmethod
    def save_file(content: bytes, extension: str, folder: str) -> tuple:
        """Faylni saqlash"""
        file_id = str(uuid.uuid4())
        file_path = Path("uploads") / folder / f"{file_id}{extension}"
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'wb') as f:
            f.write(content)
        
        return file_id, str(file_path)
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """PDF dan matn olish"""
        text = ""
        with open(file_path, 'rb') as f:
            pdf = PyPDF2.PdfReader(f)
            for page in pdf.pages:
                text += page.extract_text()
        return text
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """DOCX dan matn olish"""
        doc = docx.Document(file_path)
        return '\n'.join([para.text for para in doc.paragraphs])
    
    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        """TXT dan matn olish"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
