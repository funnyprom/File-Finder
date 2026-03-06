#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test script to check if server can start"""

import sys
import os

print("Testing imports...")
try:
    from flask import Flask
    print("[OK] Flask imported")
except ImportError as e:
    print(f"[ERROR] Flask import error: {e}")
    sys.exit(1)

try:
    from text_extractor import TextExtractor
    print("[OK] TextExtractor imported")
except ImportError as e:
    print(f"[ERROR] TextExtractor import error: {e}")
    sys.exit(1)

try:
    from content_similarity import ContentSimilarity
    print("[OK] ContentSimilarity imported")
except ImportError as e:
    print(f"[ERROR] ContentSimilarity import error: {e}")
    sys.exit(1)

print("\nTesting Flask app creation...")
try:
    from app import app
    print("[OK] Flask app created")
    print(f"[OK] Upload folder: {app.config['UPLOAD_FOLDER']}")
    print(f"[OK] Max file size: {app.config['MAX_CONTENT_LENGTH'] / (1024*1024)} MB")
except Exception as e:
    print(f"[ERROR] App creation error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\nAll tests passed! Server should be able to start.")
print("Run: python app.py")
