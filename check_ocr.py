#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ตรวจสอบการติดตั้ง OCR"""

import os
import subprocess
import sys

def check_command(cmd, name):
    """ตรวจสอบว่าคำสั่งใช้งานได้หรือไม่"""
    try:
        result = subprocess.run([cmd, '--version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            print(f"[OK] {name} installed")
            print(f"     Version: {result.stdout.strip()[:50]}")
            return True
        else:
            print(f"[FAIL] {name} not working")
            return False
    except FileNotFoundError:
        print(f"[FAIL] {name} not found in PATH")
        return False
    except Exception as e:
        print(f"[FAIL] {name} error: {e}")
        return False

def check_tesseract_paths():
    """ตรวจสอบ path ที่เป็นไปได้ของ Tesseract"""
    paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME', '')),
    ]
    
    found = []
    for path in paths:
        if os.path.exists(path):
            found.append(path)
            print(f"[FOUND] Tesseract at: {path}")
    
    if not found:
        print("[NOT FOUND] Tesseract not found in common locations")
        print("           Please install from: https://github.com/UB-Mannheim/tesseract/wiki")
    
    return found

def check_poppler_paths():
    """ตรวจสอบ path ที่เป็นไปได้ของ Poppler"""
    paths = [
        r'C:\poppler\bin',
        r'C:\Program Files\poppler\bin',
        r'C:\Program Files (x86)\poppler\bin',
    ]
    
    found = []
    for path in paths:
        if os.path.exists(path):
            found.append(path)
            print(f"[FOUND] Poppler at: {path}")
    
    if not found:
        print("[NOT FOUND] Poppler not found in common locations")
        print("           Download from: https://github.com/oschwartz10612/poppler-windows/releases/")
    
    return found

def main():
    print("=" * 60)
    print("OCR Installation Check")
    print("=" * 60)
    print()
    
    # ตรวจสอบ Python packages
    print("Python Packages:")
    try:
        import pytesseract
        print("[OK] pytesseract installed")
    except ImportError:
        print("[FAIL] pytesseract not installed")
        print("       Run: pip install pytesseract")
    
    try:
        from pdf2image import convert_from_path
        print("[OK] pdf2image installed")
    except ImportError:
        print("[FAIL] pdf2image not installed")
        print("       Run: pip install pdf2image")
    
    try:
        from PIL import Image
        print("[OK] Pillow installed")
    except ImportError:
        print("[FAIL] Pillow not installed")
        print("       Run: pip install Pillow")
    
    print()
    print("=" * 60)
    print("System Tools:")
    print("=" * 60)
    
    # ตรวจสอบ Tesseract
    print("\n1. Tesseract OCR:")
    tesseract_ok = check_command('tesseract', 'Tesseract')
    if not tesseract_ok:
        print("\n   Checking common installation paths...")
        check_tesseract_paths()
    
    # ตรวจสอบ Poppler
    print("\n2. Poppler:")
    poppler_ok = check_command('pdftoppm', 'Poppler')
    if not poppler_ok:
        print("\n   Checking common installation paths...")
        check_poppler_paths()
    
    print()
    print("=" * 60)
    print("Summary:")
    print("=" * 60)
    
    if tesseract_ok and poppler_ok:
        print("[SUCCESS] OCR is ready to use!")
        print("You can now process scanned PDF files.")
    else:
        print("[WARNING] Some components are missing.")
        print("\nPlease install missing components:")
        if not tesseract_ok:
            print("  - Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki")
        if not poppler_ok:
            print("  - Poppler: https://github.com/oschwartz10612/poppler-windows/releases/")
        print("\nSee README_OCR.md for detailed installation instructions.")

if __name__ == '__main__':
    main()
