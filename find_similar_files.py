#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
โปรแกรมสำหรับหาไฟล์ที่คล้ายกัน/ซ้ำกันบนเซิร์ฟเวอร์
Program to find similar/duplicate files on server
"""

import os
import hashlib
import argparse
from pathlib import Path
from collections import defaultdict
from difflib import SequenceMatcher
import json
from datetime import datetime


class FileFinder:
    def __init__(self, min_similarity=0.8, use_hash=True, use_size=True, use_name=True):
        self.min_similarity = min_similarity
        self.use_hash = use_hash
        self.use_size = use_size
        self.use_name = use_name
        self.file_groups = defaultdict(list)
        
    def calculate_file_hash(self, filepath, chunk_size=8192):
        """คำนวณ MD5 hash ของไฟล์"""
        hash_md5 = hashlib.md5()
        try:
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(chunk_size), b''):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except (IOError, OSError) as e:
            print(f"Error reading {filepath}: {e}")
            return None
    
    def get_file_info(self, filepath):
        """ดึงข้อมูลไฟล์"""
        try:
            stat = os.stat(filepath)
            return {
                'path': filepath,
                'size': stat.st_size,
                'name': os.path.basename(filepath),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
            }
        except (OSError, IOError) as e:
            print(f"Error getting info for {filepath}: {e}")
            return None
    
    def name_similarity(self, name1, name2):
        """คำนวณความคล้ายกันของชื่อไฟล์"""
        return SequenceMatcher(None, name1.lower(), name2.lower()).ratio()
    
    def scan_directory(self, directory, extensions=None, max_size=None, min_size=None):
        """สแกนไดเรกทอรีเพื่อหาไฟล์"""
        files = []
        directory = Path(directory)
        
        if not directory.exists():
            print(f"Directory not found: {directory}")
            return files
        
        print(f"กำลังสแกน: {directory}")
        
        for root, dirs, filenames in os.walk(directory):
            # ข้าม hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for filename in filenames:
                filepath = Path(root) / filename
                
                # ตรวจสอบ extension
                if extensions and filepath.suffix.lower() not in extensions:
                    continue
                
                # ตรวจสอบขนาดไฟล์
                try:
                    size = filepath.stat().st_size
                    if max_size and size > max_size:
                        continue
                    if min_size and size < min_size:
                        continue
                except OSError:
                    continue
                
                files.append(filepath)
        
        print(f"พบไฟล์ทั้งหมด: {len(files)} ไฟล์")
        return files
    
    def find_duplicates_by_hash(self, files):
        """หาไฟล์ที่ซ้ำกันโดยใช้ hash"""
        print("\nกำลังคำนวณ hash ของไฟล์...")
        hash_map = defaultdict(list)
        
        for i, filepath in enumerate(files, 1):
            if i % 100 == 0:
                print(f"  ประมวลผล: {i}/{len(files)}")
            
            file_hash = self.calculate_file_hash(filepath)
            if file_hash:
                hash_map[file_hash].append(str(filepath))
        
        # กรองเฉพาะกลุ่มที่มีไฟล์มากกว่า 1 ไฟล์
        duplicates = {h: paths for h, paths in hash_map.items() if len(paths) > 1}
        return duplicates
    
    def find_similar_by_size(self, files):
        """หาไฟล์ที่คล้ายกันโดยใช้ขนาด"""
        print("\nกำลังจัดกลุ่มตามขนาดไฟล์...")
        size_map = defaultdict(list)
        
        for filepath in files:
            try:
                size = filepath.stat().st_size
                size_map[size].append(str(filepath))
            except OSError:
                continue
        
        # กรองเฉพาะกลุ่มที่มีไฟล์มากกว่า 1 ไฟล์
        similar = {size: paths for size, paths in size_map.items() if len(paths) > 1}
        return similar
    
    def find_similar_by_name(self, files):
        """หาไฟล์ที่คล้ายกันโดยใช้ชื่อ"""
        print("\nกำลังเปรียบเทียบชื่อไฟล์...")
        similar_groups = []
        processed = set()
        
        file_list = [(str(f), os.path.basename(f)) for f in files]
        
        for i, (path1, name1) in enumerate(file_list):
            if path1 in processed:
                continue
            
            group = [path1]
            
            for path2, name2 in file_list[i+1:]:
                if path2 in processed:
                    continue
                
                similarity = self.name_similarity(name1, name2)
                if similarity >= self.min_similarity:
                    group.append(path2)
                    processed.add(path2)
            
            if len(group) > 1:
                similar_groups.append(group)
                processed.add(path1)
        
        return similar_groups
    
    def find_similar_files(self, directory, extensions=None, max_size=None, min_size=None):
        """หาไฟล์ที่คล้ายกัน/ซ้ำกัน"""
        print("=" * 60)
        print("โปรแกรมค้นหาไฟล์ที่คล้ายกัน/ซ้ำกัน")
        print("=" * 60)
        
        # สแกนไฟล์
        files = self.scan_directory(directory, extensions, max_size, min_size)
        
        if not files:
            print("ไม่พบไฟล์")
            return {}
        
        results = {
            'total_files': len(files),
            'duplicates_by_hash': {},
            'similar_by_size': {},
            'similar_by_name': []
        }
        
        # หาไฟล์ซ้ำกันด้วย hash
        if self.use_hash:
            duplicates = self.find_duplicates_by_hash(files)
            results['duplicates_by_hash'] = duplicates
            print(f"\nพบไฟล์ซ้ำกัน (hash): {len(duplicates)} กลุ่ม")
        
        # หาไฟล์คล้ายกันด้วยขนาด
        if self.use_size:
            similar_size = self.find_similar_by_size(files)
            results['similar_by_size'] = similar_size
            print(f"พบไฟล์ขนาดเดียวกัน: {len(similar_size)} กลุ่ม")
        
        # หาไฟล์คล้ายกันด้วยชื่อ
        if self.use_name:
            similar_name = self.find_similar_by_name(files)
            results['similar_by_name'] = similar_name
            print(f"พบไฟล์ชื่อคล้ายกัน: {len(similar_name)} กลุ่ม")
        
        return results
    
    def print_results(self, results):
        """แสดงผลลัพธ์"""
        print("\n" + "=" * 60)
        print("ผลลัพธ์")
        print("=" * 60)
        
        # ไฟล์ซ้ำกัน (hash)
        if results.get('duplicates_by_hash'):
            print("\n【ไฟล์ซ้ำกัน (Hash)】")
            for i, (file_hash, paths) in enumerate(results['duplicates_by_hash'].items(), 1):
                print(f"\nกลุ่มที่ {i} (Hash: {file_hash[:16]}...):")
                for path in paths:
                    size = os.path.getsize(path)
                    size_mb = size / (1024 * 1024)
                    print(f"  - {path} ({size_mb:.2f} MB)")
        
        # ไฟล์ขนาดเดียวกัน
        if results.get('similar_by_size'):
            print("\n【ไฟล์ขนาดเดียวกัน】")
            for i, (size, paths) in enumerate(list(results['similar_by_size'].items())[:20], 1):
                size_mb = size / (1024 * 1024)
                print(f"\nกลุ่มที่ {i} (ขนาด: {size_mb:.2f} MB):")
                for path in paths[:5]:  # แสดงแค่ 5 ไฟล์แรก
                    print(f"  - {path}")
                if len(paths) > 5:
                    print(f"  ... และอีก {len(paths) - 5} ไฟล์")
        
        # ไฟล์ชื่อคล้ายกัน
        if results.get('similar_by_name'):
            print("\n【ไฟล์ชื่อคล้ายกัน】")
            for i, group in enumerate(results['similar_by_name'][:20], 1):
                print(f"\nกลุ่มที่ {i}:")
                for path in group:
                    print(f"  - {path}")
        
        print("\n" + "=" * 60)
    
    def save_results(self, results, output_file):
        """บันทึกผลลัพธ์เป็น JSON"""
        # แปลง Path objects เป็น string
        json_results = {
            'total_files': results['total_files'],
            'duplicates_by_hash': {
                k: v for k, v in results['duplicates_by_hash'].items()
            },
            'similar_by_size': {
                str(k): v for k, v in results['similar_by_size'].items()
            },
            'similar_by_name': results['similar_by_name']
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(json_results, f, indent=2, ensure_ascii=False)
        
        print(f"\nบันทึกผลลัพธ์ไว้ที่: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='โปรแกรมสำหรับหาไฟล์ที่คล้ายกัน/ซ้ำกันบนเซิร์ฟเวอร์',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
ตัวอย่างการใช้งาน:
  # หาไฟล์ซ้ำกันทั้งหมด
  python find_similar_files.py "\\\\server\\share"
  
  # หาเฉพาะไฟล์ PDF
  python find_similar_files.py "C:\\Users" --extensions .pdf .doc
  
  # หาไฟล์ที่ใหญ่กว่า 1MB
  python find_similar_files.py "D:\\Files" --min-size 1048576
  
  # บันทึกผลลัพธ์เป็น JSON
  python find_similar_files.py "\\\\server\\share" --output results.json
        """
    )
    
    parser.add_argument('directory', help='ไดเรกทอรีที่ต้องการสแกน (เช่น \\\\server\\share หรือ C:\\Users)')
    parser.add_argument('--extensions', nargs='+', help='นามสกุลไฟล์ที่ต้องการ (เช่น .pdf .doc .jpg)')
    parser.add_argument('--min-size', type=int, help='ขนาดไฟล์ขั้นต่ำ (bytes)')
    parser.add_argument('--max-size', type=int, help='ขนาดไฟล์สูงสุด (bytes)')
    parser.add_argument('--min-similarity', type=float, default=0.8, 
                       help='ระดับความคล้ายกันของชื่อไฟล์ (0.0-1.0, default: 0.8)')
    parser.add_argument('--no-hash', action='store_true', help='ไม่ใช้ hash ในการตรวจสอบ')
    parser.add_argument('--no-size', action='store_true', help='ไม่ใช้ขนาดในการตรวจสอบ')
    parser.add_argument('--no-name', action='store_true', help='ไม่ใช้ชื่อในการตรวจสอบ')
    parser.add_argument('--output', '-o', help='บันทึกผลลัพธ์เป็นไฟล์ JSON')
    
    args = parser.parse_args()
    
    # สร้าง FileFinder
    finder = FileFinder(
        min_similarity=args.min_similarity,
        use_hash=not args.no_hash,
        use_size=not args.no_size,
        use_name=not args.no_name
    )
    
    # แปลง extensions
    extensions = None
    if args.extensions:
        extensions = [ext.lower() if ext.startswith('.') else f'.{ext.lower()}' 
                     for ext in args.extensions]
    
    # ค้นหาไฟล์
    results = finder.find_similar_files(
        args.directory,
        extensions=extensions,
        max_size=args.max_size,
        min_size=args.min_size
    )
    
    # แสดงผลลัพธ์
    finder.print_results(results)
    
    # บันทึกผลลัพธ์
    if args.output:
        finder.save_results(results, args.output)


if __name__ == '__main__':
    main()
