@echo off
REM ตัวอย่างการใช้งานโปรแกรมค้นหาไฟล์ที่คล้ายกัน
REM Example usage of find similar files program

echo ========================================
echo โปรแกรมค้นหาไฟล์ที่คล้ายกัน/ซ้ำกัน
echo ========================================
echo.

REM ตัวอย่าง 1: สแกนไดเรกทอรีปัจจุบัน
echo ตัวอย่าง 1: สแกนไดเรกทอรีปัจจุบัน
python find_similar_files.py "%CD%"
echo.
pause

REM ตัวอย่าง 2: สแกนเซิร์ฟเวอร์ (แก้ไข path ตามต้องการ)
REM echo ตัวอย่าง 2: สแกนเซิร์ฟเวอร์
REM python find_similar_files.py "\\server\share"
REM echo.
REM pause

REM ตัวอย่าง 3: หาเฉพาะไฟล์ PDF
REM echo ตัวอย่าง 3: หาเฉพาะไฟล์ PDF
REM python find_similar_files.py "C:\Users" --extensions .pdf --output pdf_results.json
REM echo.
REM pause
