import PyPDF2
import docx
from pathlib import Path
import uuid
from typing import Tuple
import re

class FileService:
    
    @staticmethod
    def save_file(content: bytes, extension: str, folder: str) -> Tuple[str, str]:
        file_id = str(uuid.uuid4())
        file_path = Path("uploads") / folder / f"{file_id}{extension}"
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'wb') as f:
            f.write(content)
        
        return file_id, str(file_path)
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        text = ""
        try:
            with open(file_path, 'rb') as f:
                pdf = PyPDF2.PdfReader(f)
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
        except Exception as e:
            raise Exception(f"PDF ошибка: {str(e)}")
        return text.strip()
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            return '\n\n'.join(paragraphs)
        except Exception as e:
            raise Exception(f"DOCX ошибка: {str(e)}")
    
    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        encodings = ['utf-8', 'windows-1251', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        raise Exception("Не удалось определить кодировку файла")
    
    @staticmethod
    def extract_text_from_epub(file_path: str) -> str:
        try:
            import ebooklib
            from ebooklib import epub
            from bs4 import BeautifulSoup
            
            book = epub.read_epub(file_path)
            chapters = []
            
            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    text = soup.get_text()
                    if text.strip():
                        chapters.append(text)
            
            return '\n\n'.join(chapters)
        except ImportError:
            raise Exception("EPUB поддержка требует библиотеку ebooklib и beautifulsoup4: pip install ebooklib beautifulsoup4")
        except Exception as e:
            raise Exception(f"EPUB ошибка: {str(e)}")
    
    @staticmethod
    def extract_text_from_rtf(file_path: str) -> str:
        try:
            from striprtf.striprtf import rtf_to_text
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                rtf_content = f.read()
            
            return rtf_to_text(rtf_content)
        except ImportError:
            raise Exception("RTF поддержка требует библиотеку striprtf: pip install striprtf")
        except Exception as e:
            raise Exception(f"RTF ошибка: {str(e)}")
    
    @staticmethod
    def extract_text_from_odt(file_path: str) -> str:
        """ODT dan matn olish"""
        try:
            import zipfile
            from xml.etree import ElementTree
            
            with zipfile.ZipFile(file_path) as zip_file:
                content_xml = zip_file.read('content.xml')
            
            tree = ElementTree.fromstring(content_xml)
            
            # ODT namespace
            ns = {
                'text': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
                'office': 'urn:oasis:names:tc:opendocument:xmlns:office:1.0'
            }
            
            paragraphs = []
            for para in tree.findall('.//text:p', ns):
                text = ''.join(para.itertext())
                if text.strip():
                    paragraphs.append(text)
            
            return '\n\n'.join(paragraphs)
        except Exception as e:
            raise Exception(f"ODT ошибка: {str(e)}")
    
    @staticmethod
    def extract_text_from_markdown(file_path: str) -> str:
        """Markdown dan matn olish"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Markdown belgilarini olib tashlash (ixtiyoriy)
            # Yoki shunchaki qaytarish
            return content
        except Exception as e:
            raise Exception(f"Markdown ошибка: {str(e)}")
    
    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """Fayl haqida ma'lumot"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        
        return {
            "name": path.name,
            "extension": path.suffix,
            "size": path.stat().st_size,
            "created": path.stat().st_ctime,
            "modified": path.stat().st_mtime
        }
    
    @staticmethod
    def clean_text(text: str) -> str:
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)

        text = text.replace('\x00', '')
        text = text.replace('\ufeff', '')
        
        return text.strip()