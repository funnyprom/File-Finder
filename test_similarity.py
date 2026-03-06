#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ทดสอบ similarity calculation"""

from content_similarity import ContentSimilarity
from text_extractor import TextExtractor
import os

# ทดสอบด้วยไฟล์เดียวกัน
test_dir = "C:\\Users\\admin\\Desktop\\findfiles"
upload_dir = "uploads"

print("=" * 60)
print("Testing Similarity Calculation")
print("=" * 60)

# หาไฟล์ PDF ใน uploads
if os.path.exists(upload_dir):
    pdf_files = [f for f in os.listdir(upload_dir) if f.endswith('.pdf')]
    if pdf_files:
        test_file = os.path.join(upload_dir, pdf_files[0])
        print(f"\nUsing uploaded file: {pdf_files[0]}")
        
        # อ่านไฟล์ที่อัปโหลด
        text1 = TextExtractor.extract_text(test_file)
        if text1:
            print(f"Uploaded file text length: {len(text1)} characters")
            print(f"First 200 chars: {text1[:200]}")
        else:
            print("ERROR: Cannot read uploaded file!")
            exit(1)
        
        # หาไฟล์เดียวกันใน test_dir
        print(f"\nSearching in: {test_dir}")
        found_files = []
        for root, dirs, files in os.walk(test_dir):
            for filename in files:
                if filename.endswith('.pdf') and filename == pdf_files[0].split('_', 2)[-1] if '_' in pdf_files[0] else filename:
                    filepath = os.path.join(root, filename)
                    found_files.append(filepath)
        
        print(f"Found {len(found_files)} potential matches")
        
        # ทดสอบ similarity
        for filepath in found_files[:5]:  # ทดสอบแค่ 5 ไฟล์แรก
            print(f"\n{'='*60}")
            print(f"Testing: {os.path.basename(filepath)}")
            
            try:
                text2 = TextExtractor.extract_text(filepath)
                if text2:
                    print(f"File text length: {len(text2)} characters")
                    
                    # คำนวณ similarity
                    similarity_tfidf = ContentSimilarity.calculate_similarity(text1, text2, method='tfidf')
                    similarity_jaccard = ContentSimilarity.calculate_similarity(text1, text2, method='jaccard')
                    similarity_combined = ContentSimilarity.calculate_similarity(text1, text2, method='combined')
                    
                    print(f"TF-IDF Similarity: {similarity_tfidf * 100:.2f}%")
                    print(f"Jaccard Similarity: {similarity_jaccard * 100:.2f}%")
                    print(f"Combined Similarity: {similarity_combined * 100:.2f}%")
                    
                    # เปรียบเทียบข้อความ
                    if text1 == text2:
                        print("✓ Texts are IDENTICAL")
                    elif text1.strip() == text2.strip():
                        print("✓ Texts are IDENTICAL (ignoring whitespace)")
                    else:
                        print("✗ Texts are DIFFERENT")
                        print(f"  Text1 length: {len(text1)}")
                        print(f"  Text2 length: {len(text2)}")
                        # หา difference
                        if len(text1) == len(text2):
                            diff_count = sum(1 for a, b in zip(text1, text2) if a != b)
                            print(f"  Character differences: {diff_count}")
                else:
                    print("ERROR: Cannot read file!")
            except Exception as e:
                print(f"ERROR: {e}")
                import traceback
                traceback.print_exc()
    else:
        print("No PDF files found in uploads folder")
else:
    print("Uploads folder not found")
