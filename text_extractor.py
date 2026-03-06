#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
โมดูลสำหรับดึงข้อความจากไฟล์ต่างๆ
"""

import os
from pathlib import Path


class TextExtractor:
    """คลาสสำหรับดึงข้อความจากไฟล์"""
    
    @staticmethod
    def extract_text(filepath):
        """ดึงข้อความจากไฟล์ตามประเภท"""
        filepath = Path(filepath)
        ext = filepath.suffix.lower()
        
        try:
            if ext == '.pdf':
                return TextExtractor._extract_pdf(filepath)
            elif ext in ['.doc', '.docx']:
                return TextExtractor._extract_docx(filepath)
            elif ext == '.txt':
                return TextExtractor._extract_txt(filepath)
            else:
                return None
        except Exception as e:
            # ใช้ sys.stderr เพื่อหลีกเลี่ยงปัญหา encoding
            import sys
            try:
                print(f"Error extracting text from {filepath}: {e}", file=sys.stderr)
            except:
                pass
            return None
    
    @staticmethod
    def _extract_pdf(filepath):
        """ดึงข้อความจาก PDF"""
        text = ""
        
        # ลองใช้ PyPDF2 ก่อน
        try:
            import PyPDF2
            with open(filepath, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                num_pages = len(pdf_reader.pages)
                
                if num_pages == 0:
                    raise Exception("PDF ไฟล์ไม่มีหน้า")
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    except Exception as e:
                        import sys
                        try:
                            print(f"Warning: Cannot read page {page_num + 1}: {e}", file=sys.stderr)
                        except:
                            pass
                        continue
                
                if text.strip():
                    return text.strip()
        except ImportError:
            pass
        except Exception as e:
            print(f"PyPDF2 error: {e}")
        
        # ถ้า PyPDF2 ไม่ได้ผล ลองใช้ pdfplumber
        try:
            import pdfplumber
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                    except Exception as e:
                        import sys
                        try:
                            print(f"Warning: Cannot read page: {e}", file=sys.stderr)
                        except:
                            pass
                        continue
            if text.strip():
                return text.strip()
        except ImportError:
            if not text.strip():
                raise ImportError("Please install PyPDF2 or pdfplumber to read PDF files")
        except Exception as e:
            import sys
            try:
                print(f"pdfplumber error: {e}", file=sys.stderr)
            except:
                pass
        
        # ถ้ายังไม่มีข้อความ ลองใช้ OCR สำหรับไฟล์ภาพสแกน
        if not text.strip():
            try:
                text = TextExtractor._extract_pdf_with_ocr(filepath)
                if text.strip():
                    return text.strip()
            except Exception as e:
                import sys
                try:
                    print(f"OCR attempt failed: {e}", file=sys.stderr)
                except:
                    pass
        
        # ถ้ายังไม่มีข้อความ
        if not text.strip():
            raise Exception("Cannot extract text from PDF. If this is a scanned image, please install Tesseract OCR and required packages (pytesseract, pdf2image, Pillow)")
        
        return text.strip()
    
    @staticmethod
    def _extract_pdf_with_ocr(filepath):
        """ดึงข้อความจาก PDF ที่เป็นภาพสแกนด้วย OCR"""
        try:
            import pytesseract
            from pdf2image import convert_from_path
            from PIL import Image
        except ImportError:
            raise ImportError("For OCR support, please install: pytesseract, pdf2image, Pillow, and Tesseract OCR")
        
        # ตั้งค่า path สำหรับ Tesseract (ถ้ายังไม่ได้ตั้งใน environment)
        tesseract_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME', '')),
        ]
        tesseract_found = False
        for tesseract_path in tesseract_paths:
            if os.path.exists(tesseract_path):
                pytesseract.pytesseract.tesseract_cmd = tesseract_path
                tesseract_found = True
                break
        
        if not tesseract_found:
            # ลองหาใน PATH
            import shutil
            tesseract_cmd = shutil.which('tesseract')
            if tesseract_cmd:
                pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
                tesseract_found = True
        
        if not tesseract_found:
            raise Exception("Tesseract OCR not found. Please install from https://github.com/UB-Mannheim/tesseract/wiki")
        
        text = ""
        
        try:
            # ตั้งค่า path สำหรับ Poppler (ถ้ายังไม่ได้ตั้งใน environment)
            poppler_path = None
            poppler_paths = [
                r'C:\poppler\bin',
                r'C:\Program Files\poppler\bin',
                r'C:\Program Files (x86)\poppler\bin',
                os.path.join(os.getenv('LOCALAPPDATA', ''), 'Microsoft', 'WinGet', 'Packages', 'oschwartz10612.Poppler_*', 'bin'),
            ]
            for pp_path in poppler_paths:
                if os.path.exists(pp_path):
                    poppler_path = pp_path
                    break
            
            # ถ้ายังไม่เจอ ลองหาใน PATH
            if not poppler_path:
                import shutil
                if shutil.which('pdftoppm'):
                    # Poppler อยู่ใน PATH แล้ว ไม่ต้องระบุ path
                    poppler_path = None
            
            # แปลง PDF เป็นภาพ
            if poppler_path:
                images = convert_from_path(filepath, dpi=300, poppler_path=poppler_path)
            else:
                images = convert_from_path(filepath, dpi=300)
            
            if not images:
                raise Exception("Cannot convert PDF to images")
            
            # ใช้ OCR อ่านข้อความจากแต่ละหน้า
            for page_num, image in enumerate(images):
                try:
                    # ใช้ pytesseract อ่านข้อความ (รองรับภาษาไทยและอังกฤษ)
                    page_text = pytesseract.image_to_string(image, lang='tha+eng')
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    import sys
                    try:
                        print(f"Warning: OCR failed for page {page_num + 1}: {e}", file=sys.stderr)
                    except:
                        pass
                    continue
            
            return text.strip()
        
        except Exception as e:
            # ถ้า convert_from_path ไม่ได้ อาจต้องติดตั้ง poppler
            error_msg = str(e)
            if "poppler" in error_msg.lower() or "convert" in error_msg.lower():
                raise Exception("Please install Poppler for Windows. Download from: https://github.com/oschwartz10612/poppler-windows/releases/")
            raise Exception(f"OCR error: {e}")
    
    @staticmethod
    def _extract_docx(filepath):
        """ดึงข้อความจาก DOCX"""
        try:
            from docx import Document
            doc = Document(filepath)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except ImportError:
            raise ImportError("ต้องติดตั้ง python-docx สำหรับอ่าน DOCX")
        except Exception as e:
            raise Exception(f"Error reading DOCX: {e}")
    
    @staticmethod
    def _extract_txt(filepath):
        """ดึงข้อความจาก TXT"""
        try:
            # ลอง encoding ต่างๆ
            encodings = ['utf-8', 'utf-8-sig', 'tis-620', 'cp874', 'latin-1']
            for encoding in encodings:
                try:
                    with open(filepath, 'r', encoding=encoding) as f:
                        return f.read().strip()
                except UnicodeDecodeError:
                    continue
            # ถ้าไม่ได้เลย ลองอ่านแบบ binary
            with open(filepath, 'rb') as f:
                return f.read().decode('utf-8', errors='ignore').strip()
        except Exception as e:
            raise Exception(f"Error reading TXT: {e}")
    
    @staticmethod
    def is_supported(filepath):
        """ตรวจสอบว่าไฟล์รองรับหรือไม่"""
        ext = Path(filepath).suffix.lower()
        return ext in ['.pdf', '.doc', '.docx', '.txt']
