import os
import re
import shutil
import time
from datetime import datetime

class FrontmatterParser:
    """
    PyYAML 없이 Frontmatter와 Body를 처리하는 파서.
    정규식을 사용하여 데이터 손실을 방지하고 주석을 최대한 보존하려 노력함.
    """
    # Frontmatter 분리 패턴 (--- 사이의 내용)
    FM_PATTERN = re.compile(r'^---\s*\n(.*?)\n---\s*\n(.*)', re.DOTALL)
    
    # Key-Value 파싱 패턴 (간단한 key: value 형식)
    KV_PATTERN = re.compile(r'^(\s*)([\w\-\.]+):\s*(.*)$')

    @staticmethod
    def parse(text):
        """텍스트를 파싱하여 메타데이터(dict), 본문(str), 원본 헤더(str) 반환"""
        match = FrontmatterParser.FM_PATTERN.match(text)
        if not match:
            # Frontmatter가 없는 경우
            return {}, text, ""
        
        raw_fm = match.group(1)
        body = match.group(2)
        metadata = {}

        for line in raw_fm.split('\n'):
            kv_match = FrontmatterParser.KV_PATTERN.match(line)
            if kv_match:
                key = kv_match.group(2)
                value = kv_match.group(3).strip()
                # 따옴표 제거 처리
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                metadata[key] = value
        
        return metadata, body, raw_fm

    @staticmethod
    def merge_to_string(original_raw_fm, new_metadata, new_body):
        """
        Form에서 수정된 데이터를 원본 raw text에 병합 (주석 보존 시도).
        완전한 YAML 파서가 아니므로, 기존에 있던 키는 라인 교체로 처리하고
        새로운 키는 끝에 추가함.
        """
        if not original_raw_fm and not new_metadata:
            return new_body

        lines = original_raw_fm.split('\n') if original_raw_fm else []
        new_lines = []
        processed_keys = set()

        # 기존 라인 순회하며 값 업데이트
        for line in lines:
            kv_match = FrontmatterParser.KV_PATTERN.match(line)
            if kv_match:
                prefix = kv_match.group(1)
                key = kv_match.group(2)
                if key in new_metadata:
                    # 주석(#)이 있다면 보존
                    val_part = line[len(prefix)+len(key)+1:] # : 뒤 부분
                    comment_idx = val_part.find('#')
                    comment = ""
                    if comment_idx != -1:
                        comment = val_part[comment_idx:]
                    
                    new_val = str(new_metadata[key])
                    # 간단한 이스케이프 처리
                    if ":" in new_val and not new_val.startswith('"'):
                        new_val = f'"{new_val}"'
                        
                    new_line = f"{prefix}{key}: {new_val}"
                    if comment:
                        new_line += f" {comment}"
                    new_lines.append(new_line)
                    processed_keys.add(key)
                else:
                    new_lines.append(line)
            else:
                new_lines.append(line)

        # 새로운 키 추가
        for key, value in new_metadata.items():
            if key not in processed_keys and value:
                new_lines.append(f"{key}: {value}")

        header = "\n".join(new_lines)
        return f"---\n{header}\n---\n{new_body}"

class FileSystemHandler:
    @staticmethod
    def atomic_save(filepath, content):
        """안전한 저장을 위한 원자적 쓰기 프로세스"""
        dirname, filename = os.path.split(filepath)
        
        # 1. 백업 생성
        if os.path.exists(filepath):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            bak_name = f"{filename}.{timestamp}.bak"
            shutil.copy2(filepath, os.path.join(dirname, bak_name))

        # 2. 임시 파일 작성
        tmp_path = filepath + ".tmp"
        with open(tmp_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 3. 원자적 교체 (OS 레벨)
        os.replace(tmp_path, filepath)

    @staticmethod
    def get_file_mtime(filepath):
        try:
            return os.stat(filepath).st_mtime
        except FileNotFoundError:
            return 0