#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test PDF extraction"""

import os
from text_extractor import TextExtractor

upload_dir = 'uploads'
if os.path.exists(upload_dir):
    files = [f for f in os.listdir(upload_dir) if f.endswith('.pdf')]
    print(f"Found {len(files)} PDF files in uploads folder")
    
    for filename in files:
        filepath = os.path.join(upload_dir, filename)
        print(f"\nTesting: {filename}")
        print(f"File exists: {os.path.exists(filepath)}")
        print(f"File size: {os.path.getsize(filepath)} bytes")
        
        try:
            text = TextExtractor.extract_text(filepath)
            if text:
                print(f"Success! Extracted {len(text)} characters")
                print(f"First 200 chars: {text[:200]}...")
            else:
                print("Failed: No text extracted")
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
else:
    print("Uploads folder not found")
