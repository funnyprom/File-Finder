@echo off
chcp 65001 >nul
echo ========================================
echo ติดตั้ง OCR Dependencies
echo ========================================
echo.
echo กำลังติดตั้ง Python packages...
pip install pytesseract pdf2image Pillow
echo.
echo ========================================
echo ขั้นตอนต่อไป:
echo ========================================
echo.
echo 1. ติดตั้ง Tesseract OCR:
echo    - ดาวน์โหลดจาก: https://github.com/UB-Mannheim/tesseract/wiki
echo    - ติดตั้งและจำ path ที่ติดตั้ง (เช่น C:\Program Files\Tesseract-OCR)
echo.
echo 2. ติดตั้ง Poppler (สำหรับแปลง PDF เป็นภาพ):
echo    - ดาวน์โหลดจาก: https://github.com/oschwartz10612/poppler-windows/releases/
echo    - แตกไฟล์และจำ path ที่เก็บ (เช่น C:\poppler\bin)
echo.
echo 3. เพิ่ม path ทั้งสองเข้าไปใน Environment Variables:
echo    - เปิด System Properties ^> Environment Variables
echo    - เพิ่ม path ของ Tesseract และ Poppler\bin เข้าไปใน PATH
echo.
echo 4. รีสตาร์ท terminal หรือคอมพิวเตอร์
echo.
echo ========================================
pause
