#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
โมดูลสำหรับเปรียบเทียบความคล้ายคลึงกันของเนื้อหา
"""

import re
from collections import Counter
import math


class ContentSimilarity:
    """คลาสสำหรับเปรียบเทียบความคล้ายคลึงกันของเนื้อหา"""
    
    @staticmethod
    def preprocess_text(text):
        """ทำความสะอาดและเตรียมข้อความ"""
        if not text:
            return ""
        
        # แปลงเป็นตัวพิมพ์เล็ก
        text = text.lower()
        
        # ลบอักขระพิเศษ แต่เก็บตัวเลขและตัวอักษรไทย/อังกฤษ
        text = re.sub(r'[^\w\s\u0E00-\u0E7F]', ' ', text)
        
        # ลบช่องว่างซ้ำ
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def tokenize(text):
        """แบ่งข้อความเป็นคำ"""
        if not text:
            return []
        
        # แบ่งตามช่องว่าง
        tokens = text.split()
        
        # กรองคำที่สั้นเกินไป (น้อยกว่า 2 ตัวอักษร)
        tokens = [t for t in tokens if len(t) >= 2]
        
        return tokens
    
    @staticmethod
    def calculate_tf_idf(text1, text2):
        """คำนวณ TF-IDF similarity"""
        # Preprocess
        text1 = ContentSimilarity.preprocess_text(text1)
        text2 = ContentSimilarity.preprocess_text(text2)
        
        if not text1 or not text2:
            return 0.0
        
        # Tokenize
        tokens1 = ContentSimilarity.tokenize(text1)
        tokens2 = ContentSimilarity.tokenize(text2)
        
        if not tokens1 or not tokens2:
            return 0.0
        
        # สร้าง vocabulary
        all_tokens = set(tokens1 + tokens2)
        
        # คำนวณ TF (Term Frequency)
        tf1 = Counter(tokens1)
        tf2 = Counter(tokens2)
        
        # คำนวณ IDF (Inverse Document Frequency)
        # ในกรณีนี้เรามี 2 เอกสาร
        idf = {}
        for token in all_tokens:
            count = 0
            if token in tf1:
                count += 1
            if token in tf2:
                count += 1
            idf[token] = math.log(2 / count) if count > 0 else 0
        
        # คำนวณ TF-IDF vectors
        vector1 = []
        vector2 = []
        
        for token in all_tokens:
            tf_idf1 = (tf1.get(token, 0) / len(tokens1)) * idf[token]
            tf_idf2 = (tf2.get(token, 0) / len(tokens2)) * idf[token]
            vector1.append(tf_idf1)
            vector2.append(tf_idf2)
        
        # คำนวณ Cosine Similarity
        dot_product = sum(a * b for a, b in zip(vector1, vector2))
        magnitude1 = math.sqrt(sum(a * a for a in vector1))
        magnitude2 = math.sqrt(sum(a * a for a in vector2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        similarity = dot_product / (magnitude1 * magnitude2)
        return similarity
    
    @staticmethod
    def calculate_jaccard_similarity(text1, text2):
        """คำนวณ Jaccard Similarity"""
        text1 = ContentSimilarity.preprocess_text(text1)
        text2 = ContentSimilarity.preprocess_text(text2)
        
        if not text1 or not text2:
            return 0.0
        
        tokens1 = set(ContentSimilarity.tokenize(text1))
        tokens2 = set(ContentSimilarity.tokenize(text2))
        
        if not tokens1 or not tokens2:
            return 0.0
        
        intersection = len(tokens1 & tokens2)
        union = len(tokens1 | tokens2)
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    @staticmethod
    def calculate_similarity(text1, text2, method='tfidf'):
        """คำนวณความคล้ายคลึงกัน"""
        if method == 'tfidf':
            return ContentSimilarity.calculate_tf_idf(text1, text2)
        elif method == 'jaccard':
            return ContentSimilarity.calculate_jaccard_similarity(text1, text2)
        else:
            # ใช้ค่าเฉลี่ยของทั้งสองวิธี
            tfidf = ContentSimilarity.calculate_tf_idf(text1, text2)
            jaccard = ContentSimilarity.calculate_jaccard_similarity(text1, text2)
            return (tfidf + jaccard) / 2
    
    @staticmethod
    def extract_keywords(text, top_n=10):
        """ดึงคำสำคัญจากข้อความ"""
        text = ContentSimilarity.preprocess_text(text)
        tokens = ContentSimilarity.tokenize(text)
        
        if not tokens:
            return []
        
        # นับความถี่
        word_freq = Counter(tokens)
        
        # เรียงตามความถี่
        top_words = word_freq.most_common(top_n)
        
        return [word for word, freq in top_words]
