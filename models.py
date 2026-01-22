import os
from utils import FrontmatterParser, FileSystemHandler

class ConfigModel:
    def __init__(self):
        self.home = os.path.expanduser("~")
        self.root_path = os.path.join(self.home, ".claude")
        self.ensure_root()

    def ensure_root(self):
        """기본 디렉토리 구조 생성"""
        for subdir in ["skills", "agents"]:
            path = os.path.join(self.root_path, subdir)
            os.makedirs(path, exist_ok=True)

class FileModel:
    def __init__(self, filepath):
        self.filepath = filepath
        self.filename = os.path.basename(filepath)
        self.last_mtime = 0
        self.raw_content = ""
        self.metadata = {}
        self.body = ""
        self.raw_fm = ""
        self.is_dirty = False

    def load(self):
        """파일 로드 및 파싱"""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError
        
        self.last_mtime = FileSystemHandler.get_file_mtime(self.filepath)
        with open(self.filepath, 'r', encoding='utf-8') as f:
            self.raw_content = f.read()
            
        self.metadata, self.body, self.raw_fm = FrontmatterParser.parse(self.raw_content)
        self.is_dirty = False

    def check_conflict(self):
        """외부 수정 여부 확인"""
        current_mtime = FileSystemHandler.get_file_mtime(self.filepath)
        return current_mtime != self.last_mtime

    def save(self, new_metadata, new_body, from_raw=False, raw_text=None):
        """
        저장 로직.
        from_raw=True이면 raw_text를 그대로 저장.
        False이면 metadata와 body를 병합하여 저장.
        """
        if from_raw:
            final_content = raw_text
            # 파싱 데이터 갱신
            self.metadata, self.body, self.raw_fm = FrontmatterParser.parse(final_content)
        else:
            final_content = FrontmatterParser.merge_to_string(self.raw_fm, new_metadata, new_body)
            # 메타데이터/바디 갱신
            self.metadata = new_metadata
            self.body = new_body
            
        FileSystemHandler.atomic_save(self.filepath, final_content)
        
        # 상태 업데이트
        self.raw_content = final_content
        self.last_mtime = FileSystemHandler.get_file_mtime(self.filepath)
        self.is_dirty = False