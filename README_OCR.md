# คู่มือการติดตั้ง OCR สำหรับอ่านไฟล์ PDF ที่เป็นภาพสแกน

## 📋 ความต้องการ

สำหรับอ่านไฟล์ PDF ที่เป็นภาพสแกน (scanned PDF) ต้องติดตั้ง:

1. **Tesseract OCR** - สำหรับแปลงภาพเป็นข้อความ
2. **Poppler** - สำหรับแปลง PDF เป็นภาพ

## 🔧 ขั้นตอนการติดตั้ง

### 1. ติดตั้ง Tesseract OCR

#### Windows:
1. ดาวน์โหลด Tesseract OCR จาก:
   - https://github.com/UB-Mannheim/tesseract/wiki
   - เลือกเวอร์ชันล่าสุด (แนะนำ: tesseract-ocr-w64-setup-5.x.x.exe)

2. ติดตั้ง:
   - เปิดไฟล์ installer
   - **สำคัญ:** จำ path ที่ติดตั้ง (โดยปกติ: `C:\Program Files\Tesseract-OCR`)
   - ระหว่างติดตั้ง **เลือกติดตั้งภาษาไทย (Thai)** ด้วย
   - เสร็จแล้วกด Finish

3. ตรวจสอบการติดตั้ง:
   ```bash
   tesseract --version
   ```

#### macOS:
```bash
brew install tesseract tesseract-lang
```

#### Linux:
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-tha
```

### 2. ติดตั้ง Poppler

#### Windows:
1. ดาวน์โหลด Poppler จาก:
   - https://github.com/oschwartz10612/poppler-windows/releases/
   - เลือกไฟล์ล่าสุด (เช่น: Release-xx.xx.x-x.zip)

2. แตกไฟล์:
   - แตกไฟล์ไปที่ `C:\poppler` (หรือตำแหน่งอื่นที่ต้องการ)
   - จำ path ของโฟลเดอร์ `bin` (เช่น: `C:\poppler\bin`)

#### macOS:
```bash
brew install poppler
```

#### Linux:
```bash
sudo apt-get install poppler-utils
```

### 3. ตั้งค่า Environment Variables (Windows)

1. เปิด **System Properties**:
   - กด `Win + R`
   - พิมพ์ `sysdm.cpl` แล้วกด Enter
   - คลิกแท็บ **Advanced**
   - คลิก **Environment Variables**

2. เพิ่ม Path:
   - ในส่วน **System variables** หา `Path` แล้วคลิก **Edit**
   - คลิก **New** แล้วเพิ่ม:
     - `C:\Program Files\Tesseract-OCR` (หรือ path ที่ติดตั้ง Tesseract)
     - `C:\poppler\bin` (หรือ path ที่เก็บ Poppler)

3. **รีสตาร์ทคอมพิวเตอร์หรือ terminal** เพื่อให้การเปลี่ยนแปลงมีผล

### 4. ตรวจสอบการติดตั้ง

รันคำสั่งนี้ใน terminal:

```bash
# ตรวจสอบ Tesseract
tesseract --version

# ตรวจสอบ Poppler
pdftoppm -v
```

## ✅ ทดสอบการทำงาน

หลังจากติดตั้งเสร็จแล้ว:

1. รีสตาร์ทเว็บแอปพลิเคชัน:
   ```bash
   python app.py
   ```

2. ลองอัปโหลดไฟล์ PDF ที่เป็นภาพสแกน

3. โปรแกรมจะใช้ OCR อ่านข้อความอัตโนมัติ

## ⚠️ หมายเหตุ

- การใช้ OCR อาจใช้เวลานานขึ้น โดยเฉพาะไฟล์ PDF ที่มีหลายหน้า
- ความแม่นยำขึ้นอยู่กับคุณภาพของภาพสแกน
- สำหรับไฟล์ PDF ที่มีข้อความอยู่แล้ว โปรแกรมจะใช้วิธีปกติ (เร็วกว่า)

## 🐛 แก้ไขปัญหา

### ปัญหา: "tesseract is not installed or it's not in your PATH"

**แก้ไข:**
- ตรวจสอบว่า Tesseract ติดตั้งแล้ว
- เพิ่ม path ของ Tesseract เข้าไปใน PATH
- รีสตาร์ท terminal

### ปัญหา: "poppler not found"

**แก้ไข:**
- ตรวจสอบว่า Poppler แตกไฟล์แล้ว
- เพิ่ม path ของ `poppler\bin` เข้าไปใน PATH
- รีสตาร์ท terminal

### ปัญหา: OCR อ่านข้อความผิด

**แก้ไข:**
- ตรวจสอบว่าติดตั้งภาษาไทยแล้ว (tha)
- ใช้ไฟล์ PDF ที่มีคุณภาพดี (ความละเอียดสูง)
- ลองปรับ DPI ในโค้ด (ปัจจุบันใช้ 300 DPI)

## 📚 ข้อมูลเพิ่มเติม

- Tesseract OCR: https://github.com/tesseract-ocr/tesseract
- Poppler: https://poppler.freedesktop.org/
- pytesseract: https://github.com/madmaze/pytesseract
- pdf2image: https://github.com/Belval/pdf2image
