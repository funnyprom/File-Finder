# 📚 เอกสารโปรเจกต์ File-Finder

เอกสารฉบับเต็มสำหรับโปรเจกต์ **File-Finder** — เว็บแอปพลิเคชันค้นหาไฟล์ที่มีเนื้อหาคล้ายกัน

---

## สารบัญ

1. [ภาพรวมโปรเจกต์](#ภาพรวมโปรเจกต์)
2. [สถาปัตยกรรม](#สถาปัตยกรรม)
3. [โมดูลหลัก](#โมดูลหลัก)
4. [API Endpoints](#api-endpoints)
5. [การติดตั้งและรัน](#การติดตั้งและรัน)
6. [การใช้งาน CLI](#การใช้งาน-cli)
7. [การตั้งค่าและข้อจำกัด](#การตั้งค่าและข้อจำกัด)
8. [การมีส่วนร่วม](#การมีส่วนร่วม)

---

## ภาพรวมโปรเจกต์

File-Finder เป็นเครื่องมือค้นหาไฟล์โดยเปรียบเทียบ**เนื้อหาจริง**ของไฟล์ (ไม่ใช่แค่ชื่อหรือ hash) รองรับ PDF, DOC, DOCX, TXT และรองรับ Network Path (เช่น `\\server\share`) เหมาะสำหรับการหาใบเสนอราคาที่คล้ายกัน เอกสารที่เกี่ยวข้อง หรือไฟล์ที่มีหัวข้อเดียวกัน

### คุณสมบัติหลัก

| คุณสมบัติ | รายละเอียด |
|-----------|-------------|
| เว็บอินเทอร์เฟซ | Flask + HTML/CSS ใช้งานผ่านเบราว์เซอร์ |
| การเปรียบเทียบ | TF-IDF, Jaccard Similarity หรือ Combined |
| รูปแบบไฟล์ | PDF, DOC, DOCX, TXT (รวมถึง PDF สแกนด้วย OCR) |
| Path | Windows path, Network path (`\\server\share`) |
| ระดับความคล้าย | ปรับ threshold ได้ (เช่น 50%, 70%, 90%) |

---

## สถาปัตยกรรม

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│   Browser       │────▶│   Flask (app.py)  │────▶│  TextExtractor      │
│   (index.html)  │     │   Routes          │     │  content_similarity │
└─────────────────┘     └──────────────────┘     └─────────────────────┘
         │                          │                          │
         │                          ▼                          ▼
         │                 ┌──────────────────┐     ┌─────────────────────┐
         └────────────────▶│  uploads/        │     │  ไฟล์ใน search_path │
                           │  (ไฟล์ตัวอย่าง)  │     │  (สแกนและเปรียบเทียบ)│
                           └──────────────────┘     └─────────────────────┘
```

- **Frontend**: หน้าเดียว (Single Page) — อัปโหลดไฟล์, ระบุ path, ตั้งค่า, ดูผล
- **Backend**: Flask ให้ REST-like endpoints (`/upload`, `/search`, `/scan`)
- **Core**: `text_extractor.py` ดึงข้อความ, `content_similarity.py` คำนวณความคล้าย

---

## โมดูลหลัก

### 1. `app.py` — Flask Web Application

- **หน้าที่**: จัดการ HTTP requests, รับไฟล์อัปโหลด, เรียก TextExtractor และ ContentSimilarity
- **Config สำคัญ**:
  - `UPLOAD_FOLDER`: `uploads`
  - `MAX_CONTENT_LENGTH`: 100 MB
  - `ALLOWED_EXTENSIONS`: pdf, doc, docx, txt
- **โฟลเดอร์**: สร้าง `uploads/` อัตโนมัติเมื่อเริ่มแอป

### 2. `text_extractor.py` — การดึงข้อความ

- **หน้าที่**: อ่านข้อความจาก PDF, DOC, DOCX, TXT
- **วิธีที่ใช้**: PyPDF2, pdfplumber, python-docx; สำหรับ PDF สแกนใช้ pytesseract + pdf2image (OCR)
- **ฟังก์ชันสำคัญ**: `TextExtractor.extract_text(path)`, `TextExtractor.is_supported(path)`

### 3. `content_similarity.py` — การเปรียบเทียบความคล้าย

- **หน้าที่**: คำนวณความคล้ายระหว่างข้อความสองชุด
- **วิธีที่ใช้**:
  - **TF-IDF**: เหมาะกับเอกสารทั่วไป
  - **Jaccard**: เหมาะกับเอกสารสั้น
  - **Combined**: นำทั้งสองมาหาค่าเฉลี่ย
- **ฟังก์ชันสำคัญ**: `ContentSimilarity.calculate_similarity(text1, text2, method)`, `extract_keywords(text, top_n)`

### 4. `find_similar_files.py` — CLI Version

- **หน้าที่**: ใช้จาก command line โดยไม่ต้องเปิดเว็บ
- **ตัวอย่าง**: `python find_similar_files.py "\\server\share" --extensions .pdf`

### 5. ไฟล์เสริม

- `check_ocr.py`: ตรวจสอบว่า Tesseract/Poppler พร้อมใช้งานหรือไม่
- `install_ocr.bat`: สคริปต์ช่วยติดตั้ง/ตรวจสอบ OCR บน Windows
- `start_server.bat`, `run_web.bat`, `run_example.bat`: สคริปต์รันเซิร์ฟเวอร์และตัวอย่าง

---

## API Endpoints

### `GET /`

- แสดงหน้าแรก (ฟอร์มอัปโหลดและค้นหา)
- ไม่มีพารามิเตอร์

### `POST /upload`

- **Content-Type**: `multipart/form-data`
- **Body**: `file` — ไฟล์ที่อัปโหลด (pdf, doc, docx, txt)
- **Response สำเร็จ (200)**:
  ```json
  { "success": true, "filename": "20240306_120000_example.pdf", "message": "อัปโหลดสำเร็จ" }
  ```
- **Response ข้อผิดพลาด (400)**: `{ "error": "ข้อความ error" }`

### `POST /search`

- **Content-Type**: `application/json`
- **Body**:
  - `search_path` (string, บังคับ): path ที่จะสแกน (เช่น `C:\Docs` หรือ `\\server\share`)
  - `uploaded_file` (string): ชื่อไฟล์ใน `uploads/` ที่ใช้เป็นตัวอย่าง
  - `min_similarity` (float, ค่าเริ่มต้น 0.5): ค่าความคล้ายขั้นต่ำ (0–1)
  - `method` (string): `tfidf` | `jaccard` | `combined`
- **Response สำเร็จ (200)**:
  ```json
  {
    "success": true,
    "files_scanned": 100,
    "count": 5,
    "results": [
      {
        "path": "C:\\Docs\\file.pdf",
        "name": "file.pdf",
        "similarity": 85.5,
        "keywords": ["คำ1", "คำ2"],
        "size": 1024000,
        "size_mb": 1.0,
        "note": "Exact file match"  // ถ้ามี
      }
    ]
  }
  ```
- **Response ข้อผิดพลาด (400/500)**: `{ "error": "ข้อความ error" }`

### `POST /scan`

- **Content-Type**: `application/json`
- **Body**: `search_path` (string, บังคับ)
- **Response**: รายการไฟล์ที่รองรับใน path นั้น (path, name, size, size_mb) — ไม่มีการเปรียบเทียบเนื้อหา

### `GET /uploads/<filename>`

- ดาวน์โหลดไฟล์ที่อัปโหลดจากโฟลเดอร์ `uploads/`

---

## การติดตั้งและรัน

### ความต้องการระบบ

- Python 3.7+
- ดูรายการแพ็กเกจใน `requirements.txt`

### ขั้นตอนติดตั้ง

```bash
# โคลน repository
git clone https://github.com/funnyprom/File-Finder.git
cd File-Finder

# สร้าง virtual environment (แนะนำ)
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/macOS

# ติดตั้ง dependencies
pip install -r requirements.txt
```

### รันเว็บแอป

```bash
python app.py
```

จากนั้นเปิดเบราว์เซอร์ที่: **http://127.0.0.1:5000**

### การติดตั้ง OCR (สำหรับ PDF สแกน)

ดูรายละเอียดใน [README_OCR.md](README_OCR.md) — ต้องติดตั้ง Tesseract OCR และ Poppler แล้วเพิ่ม path ในตัวแปรสภาพแวดล้อม (Windows)

---

## การใช้งาน CLI

```bash
python find_similar_files.py <path> [--extensions .pdf .doc] [--min-similarity 0.7]
```

ตัวอย่าง:

```bash
python find_similar_files.py "\\server\share\documents" --extensions .pdf .docx
python find_similar_files.py "C:\Users\Documents" --min-similarity 0.6
```

---

## การตั้งค่าและข้อจำกัด

- **ขนาดไฟล์อัปโหลด**: สูงสุด 100 MB (กำหนดใน `app.config['MAX_CONTENT_LENGTH']`)
- **ขนาดไฟล์ที่สแกน**: ไฟล์ใหญ่กว่า 50 MB จะถูกข้าม (กำหนดใน `app.py` ในส่วน search)
- **โฟลเดอร์ที่ข้าม**: โฟลเดอร์ที่ขึ้นต้นด้วย `.` จะไม่ถูกสแกน
- **ไฟล์ที่อัปโหลด**: เก็บใน `uploads/` (และอยู่ใน `.gitignore เพื่อไม่ให้ push ขึ้น repo)

---

## การมีส่วนร่วม

1. Fork repository [https://github.com/funnyprom/File-Finder](https://github.com/funnyprom/File-Finder)
2. สร้าง branch สำหรับ feature/fix
3. แก้ไขและทดสอบ
4. ส่ง Pull Request

หากพบข้อบกพร่องหรือต้องการฟีเจอร์ใหม่ สามารถเปิด Issue ใน GitHub ได้

---

## ลิงก์ที่เกี่ยวข้อง

- **Repository**: [https://github.com/funnyprom/File-Finder](https://github.com/funnyprom/File-Finder)
- **README หลัก**: [README.md](README.md)
- **คู่มือ OCR**: [README_OCR.md](README_OCR.md)
- **License**: MIT
