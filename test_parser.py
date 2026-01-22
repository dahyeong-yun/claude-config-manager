import unittest
from utils import FrontmatterParser

class TestFrontmatterParser(unittest.TestCase):
    
    def test_basic_parse(self):
        """기본적인 Frontmatter와 Body 분리 테스트"""
        text = """---
name: Test Agent
version: 1.0
---
# Hello
World
"""
        meta, body, raw_fm = FrontmatterParser.parse(text)
        self.assertEqual(meta['name'], 'Test Agent')
        self.assertEqual(meta['version'], '1.0')
        self.assertEqual(body.strip(), '# Hello\nWorld')

    def test_parse_quotes(self):
        """따옴표가 포함된 값 파싱 테스트"""
        text = """---
description: "Hello: World"
single_quote: 'Simple Value'
---
"""
        meta, _, _ = FrontmatterParser.parse(text)
        self.assertEqual(meta['description'], 'Hello: World')
        self.assertEqual(meta['single_quote'], 'Simple Value')

    def test_merge_preserves_comments(self):
        """값 수정 시 기존 주석이 유지되는지 테스트 (핵심)"""
        original_raw_fm = """name: Old Name # Do not touch
description: Old Desc
version: 1.0"""
        
        new_meta = {
            "name": "New Name",
            "description": "New Desc",
            "version": "1.0"
        }
        
        # Merge 실행 (Body는 빈 문자열 가정)
        result = FrontmatterParser.merge_to_string(original_raw_fm, new_meta, "Body")
        
        # 검증
        self.assertIn('name: "New Name" # Do not touch', result) # 값은 바뀌고 주석은 유지
        self.assertIn('description: "New Desc"', result)

    def test_merge_adds_new_keys(self):
        """새로운 키 추가 테스트"""
        original_raw_fm = "name: Existing"
        new_meta = {"name": "Existing", "new_key": "New Value"}
        
        result = FrontmatterParser.merge_to_string(original_raw_fm, new_meta, "")
        self.assertIn("new_key: New Value", result)

    def test_no_frontmatter(self):
        """Frontmatter가 없는 일반 텍스트 테스트"""
        text = "# Just Markdown"
        meta, body, raw = FrontmatterParser.parse(text)
        self.assertEqual(meta, {})
        self.assertEqual(body, text)

    def test_colon_in_value(self):
        """값 안에 콜론(:)이 있을 때 따옴표 처리 테스트"""
        original_fm = "desc: old"
        new_meta = {"desc": "Project: Alpha"} # 콜론 포함
        
        result = FrontmatterParser.merge_to_string(original_fm, new_meta, "")
        self.assertIn('desc: "Project: Alpha"', result) # 자동으로 따옴표가 붙어야 함

if __name__ == '__main__':
    unittest.main()