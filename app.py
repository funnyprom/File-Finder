#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
เว็บแอปพลิเคชันสำหรับค้นหาไฟล์ที่มีเนื้อหาคล้ายกัน
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from pathlib import Path
from werkzeug.utils import secure_filename
import json
from datetime import datetime

from text_extractor import TextExtractor
from content_similarity import ContentSimilarity

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'doc', 'docx', 'txt'}

# สร้างโฟลเดอร์ uploads ถ้ายังไม่มี
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    """ตรวจสอบว่าไฟล์ที่อัปโหลดถูกต้องหรือไม่"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


@app.route('/')
def index():
    """หน้าแรก - อัปโหลดไฟล์"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """รับไฟล์ที่อัปโหลด"""
    if 'file' not in request.files:
        return jsonify({'error': 'ไม่มีไฟล์'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'ไม่ได้เลือกไฟล์'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'message': 'อัปโหลดสำเร็จ'
        })
    
    return jsonify({'error': 'ประเภทไฟล์ไม่รองรับ'}), 400


@app.route('/search', methods=['POST'])
def search_similar():
    """ค้นหาไฟล์ที่มีเนื้อหาคล้ายกัน"""
    try:
        data = request.get_json()
        search_path = data.get('search_path', '')
        uploaded_file = data.get('uploaded_file', '')
        min_similarity = float(data.get('min_similarity', 0.5))
        method = data.get('method', 'tfidf')
        
        if not search_path:
            return jsonify({'error': 'กรุณาระบุ path ที่ต้องการค้นหา'}), 400
        
        if not os.path.exists(search_path):
            return jsonify({'error': f'Path ไม่พบ: {search_path}'}), 400
        
        # ดึงข้อความจากไฟล์ที่อัปโหลด
        uploaded_text = None
        error_message = None
        if uploaded_file:
            uploaded_path = os.path.join(app.config['UPLOAD_FOLDER'], uploaded_file)
            if not os.path.exists(uploaded_path):
                return jsonify({'error': f'ไม่พบไฟล์ที่อัปโหลด: {uploaded_file}'}), 400
            
            try:
                uploaded_text = TextExtractor.extract_text(uploaded_path)
                if uploaded_text and len(uploaded_text.strip()) == 0:
                    error_message = 'ไฟล์ที่อัปโหลดไม่มีข้อความ (อาจเป็นไฟล์ภาพสแกนหรือไฟล์ว่าง)'
                    uploaded_text = None
            except Exception as e:
                error_message = f'เกิดข้อผิดพลาดในการอ่านไฟล์: {str(e)}'
                uploaded_text = None
        
        if not uploaded_text:
            if error_message:
                return jsonify({'error': error_message}), 400
            # ตรวจสอบว่าไฟล์เป็น PDF หรือไม่
            if uploaded_file.lower().endswith('.pdf'):
                return jsonify({
                    'error': 'ไม่สามารถอ่านข้อความจากไฟล์ PDF ได้\n\nโปรแกรมกำลังพยายามใช้ OCR อ่านไฟล์ภาพสแกน...\n\nหากยังไม่ได้ผล กรุณาตรวจสอบ:\n- ติดตั้ง Tesseract OCR แล้วหรือยัง\n- ติดตั้ง Poppler สำหรับ Windows แล้วหรือยัง\n\nคำแนะนำการติดตั้ง:\n1. Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki\n2. Poppler: https://github.com/oschwartz10612/poppler-windows/releases/'
                }), 400
            return jsonify({'error': 'ไม่สามารถอ่านไฟล์ที่อัปโหลดได้ กรุณาตรวจสอบว่าไฟล์ไม่เสียหายและมีข้อความ'}), 400
        
        # นับจำนวนไฟล์ทั้งหมดก่อน (เพื่อแสดง progress)
        print(f"Scanning directory: {search_path}")
        total_files = 0
        for root, dirs, files in os.walk(search_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for filename in files:
                filepath = os.path.join(root, filename)
                if TextExtractor.is_supported(filepath):
                    total_files += 1
        
        print(f"Found {total_files} supported files to process")
        
        # คำนวณ hash ของไฟล์ที่อัปโหลด (สำหรับหาไฟล์เดียวกัน)
        uploaded_hash = None
        try:
            import hashlib
            uploaded_path_full = os.path.join(app.config['UPLOAD_FOLDER'], uploaded_file)
            if os.path.exists(uploaded_path_full):
                hash_md5 = hashlib.md5()
                with open(uploaded_path_full, 'rb') as f:
                    for chunk in iter(lambda: f.read(8192), b''):
                        hash_md5.update(chunk)
                uploaded_hash = hash_md5.hexdigest()
                print(f"Uploaded file hash: {uploaded_hash[:16]}...")
        except Exception as e:
            print(f"Warning: Cannot calculate hash: {e}")
        
        # ค้นหาไฟล์ใน path
        results = []
        files_scanned = 0
        max_file_size = 50 * 1024 * 1024  # 50MB limit
        
        for root, dirs, files in os.walk(search_path):
            # ข้าม hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for filename in files:
                filepath = os.path.join(root, filename)
                
                # ตรวจสอบว่าเป็นไฟล์ที่รองรับ
                if not TextExtractor.is_supported(filepath):
                    continue
                
                # ข้ามไฟล์ที่ใหญ่เกินไป (อาจใช้เวลานาน)
                try:
                    file_size = os.path.getsize(filepath)
                    if file_size > max_file_size:
                        print(f"Skipping large file: {filename} ({file_size / (1024*1024):.1f} MB)")
                        continue
                except:
                    pass
                
                files_scanned += 1
                
                # แสดง progress ทุก 10 ไฟล์
                if files_scanned % 10 == 0:
                    print(f"Processing: {files_scanned}/{total_files} files...")
                
                try:
                    # ตรวจสอบว่าเป็นไฟล์เดียวกันด้วย hash (เร็วกว่า)
                    file_hash = None
                    is_exact_match = False
                    if uploaded_hash:
                        try:
                            import hashlib
                            hash_md5 = hashlib.md5()
                            with open(filepath, 'rb') as f:
                                for chunk in iter(lambda: f.read(8192), b''):
                                    hash_md5.update(chunk)
                            file_hash = hash_md5.hexdigest()
                            if file_hash == uploaded_hash:
                                is_exact_match = True
                                print(f"Found exact match (same file): {filename}")
                        except:
                            pass
                    
                    # ดึงข้อความจากไฟล์
                    file_text = TextExtractor.extract_text(filepath)
                    
                    if not file_text:
                        # ถ้าเป็นไฟล์เดียวกัน (hash เดียวกัน) แต่อ่านข้อความไม่ได้ ให้เพิ่มเข้าไปเลย
                        if is_exact_match:
                            file_info = {
                                'path': filepath,
                                'name': filename,
                                'similarity': 100.0,
                                'keywords': [],
                                'size': os.path.getsize(filepath),
                                'size_mb': round(os.path.getsize(filepath) / (1024 * 1024), 2),
                                'note': 'Exact file match (same hash)'
                            }
                            results.append(file_info)
                        continue
                    
                    # ถ้าเป็นไฟล์เดียวกัน ให้ similarity = 100%
                    if is_exact_match:
                        similarity = 1.0
                    else:
                        # คำนวณความคล้ายคลึงกัน
                        similarity = ContentSimilarity.calculate_similarity(
                            uploaded_text, file_text, method=method
                        )
                    
                    if similarity >= min_similarity:
                        # ดึงคำสำคัญ
                        keywords = ContentSimilarity.extract_keywords(file_text, top_n=5)
                        
                        file_info = {
                            'path': filepath,
                            'name': filename,
                            'similarity': round(similarity * 100, 2),
                            'keywords': keywords,
                            'size': os.path.getsize(filepath),
                            'size_mb': round(os.path.getsize(filepath) / (1024 * 1024), 2)
                        }
                        if is_exact_match:
                            file_info['note'] = 'Exact file match'
                        results.append(file_info)
                
                except Exception as e:
                    import sys
                    try:
                        print(f"Error processing {filepath}: {e}", file=sys.stderr)
                    except:
                        pass
                    continue
        
        # เรียงตาม similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return jsonify({
            'success': True,
            'files_scanned': files_scanned,
            'results': results,
            'count': len(results)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/scan', methods=['POST'])
def scan_directory():
    """สแกนไดเรกทอรีเพื่อแสดงไฟล์ทั้งหมด"""
    try:
        data = request.get_json()
        search_path = data.get('search_path', '')
        
        if not search_path:
            return jsonify({'error': 'กรุณาระบุ path ที่ต้องการค้นหา'}), 400
        
        if not os.path.exists(search_path):
            return jsonify({'error': f'Path ไม่พบ: {search_path}'}), 400
        
        files = []
        for root, dirs, filenames in os.walk(search_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for filename in filenames:
                filepath = os.path.join(root, filename)
                if TextExtractor.is_supported(filepath):
                    try:
                        file_info = {
                            'path': filepath,
                            'name': filename,
                            'size': os.path.getsize(filepath),
                            'size_mb': round(os.path.getsize(filepath) / (1024 * 1024), 2)
                        }
                        files.append(file_info)
                    except:
                        continue
        
        return jsonify({
            'success': True,
            'files': files,
            'count': len(files)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """ดาวน์โหลดไฟล์ที่อัปโหลด"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == '__main__':
    import sys
    import io
    # Fix encoding for Windows console
    if sys.stdout.encoding != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("เว็บแอปพลิเคชันค้นหาไฟล์ที่มีเนื้อหาคล้ายกัน")
    print("=" * 60)
    print("เปิดเบราว์เซอร์ไปที่: http://127.0.0.1:5000")
    print("=" * 60)
    print("กำลังเริ่มเซิร์ฟเวอร์...")
    try:
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {e}")
        import traceback
        traceback.print_exc()
