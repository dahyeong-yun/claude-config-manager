import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import tkinter.font as tkfont
import os  # <--- 이 부분이 추가되었습니다.

class Sidebar(ttk.Frame):
    def __init__(self, parent, root_path, on_file_select, on_action):
        super().__init__(parent)
        self.root_path = root_path
        self.on_file_select = on_file_select
        self.on_action = on_action # (action_type, path)

        # 레이아웃
        self.pack(fill=tk.BOTH, expand=True)
        
        # 상단 레이블
        ttk.Label(self, text="Explorer", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=5, pady=5)

        # 트리뷰
        self.tree = ttk.Treeview(self, show="tree")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(self.tree, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # 이벤트 바인딩
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.bind("<Button-3>", self._show_context_menu) # 우클릭

        # 컨텍스트 메뉴
        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="New File", command=lambda: self._trigger_action("new"))
        self.context_menu.add_command(label="Rename", command=lambda: self._trigger_action("rename"))
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Delete", command=lambda: self._trigger_action("delete"))
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Refresh", command=self.refresh)

        self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        self._populate_tree("", self.root_path)

    def _populate_tree(self, parent, path):
        try:
            # os 모듈 사용 (누락되었던 부분 수정됨)
            for item in os.listdir(path):
                # 숨김 파일(.으로 시작하는 파일)은 제외
                if item.startswith('.'):
                    continue
                    
                abspath = os.path.join(path, item)
                isdir = os.path.isdir(abspath)
                
                # 폴더 아이콘과 파일 아이콘 구분 (텍스트로 간단히 표현하거나 생략)
                display_text = f"📁 {item}" if isdir else f"📄 {item}"
                
                oid = self.tree.insert(parent, "end", text=display_text, open=False, values=[abspath])
                if isdir:
                    self._populate_tree(oid, abspath)
        except PermissionError:
            pass
        except FileNotFoundError:
            pass

    def _on_select(self, event):
        item = self.tree.selection()
        if not item: return
        path = self.tree.item(item[0], "values")[0]
        if os.path.isfile(path):
            self.on_file_select(path)

    def _show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def _trigger_action(self, action):
        item = self.tree.selection()
        if not item: return
        path = self.tree.item(item[0], "values")[0]
        self.on_action(action, path)

class EditorTabs(ttk.Notebook):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.on_save = on_save
        self.current_model = None

        # 1. Form Tab
        self.form_frame = ttk.Frame(self)
        self.add(self.form_frame, text="  Form  ")
        self._init_form_ui()

        # 2. Raw Tab
        self.raw_frame = ttk.Frame(self)
        self.add(self.raw_frame, text="  Raw  ")
        self.raw_text = tk.Text(self.raw_frame, undo=True, font=("Consolas", 10))
        self.raw_text.pack(fill=tk.BOTH, expand=True)

        # 3. Preview Tab
        self.preview_frame = ttk.Frame(self)
        self.add(self.preview_frame, text="  Preview  ")
        self.preview_text = tk.Text(self.preview_frame, state="disabled", font=("Segoe UI", 10))
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        self._setup_preview_tags()

        # 탭 변경 이벤트
        self.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _init_form_ui(self):
        # 상단 필드 (Frontmatter)
        fm_container = ttk.LabelFrame(self.form_frame, text="Metadata", padding=10)
        fm_container.pack(fill=tk.X, padx=10, pady=5)

        self.entries = {}
        fields = ["name", "description"] # 주요 필드
        
        for i, field in enumerate(fields):
            ttk.Label(fm_container, text=field.capitalize() + ":").grid(row=i, column=0, sticky="e", padx=5, pady=2)
            entry = ttk.Entry(fm_container)
            entry.grid(row=i, column=1, sticky="ew", padx=5, pady=2)
            fm_container.columnconfigure(1, weight=1)
            self.entries[field] = entry

        # 본문 영역
        ttk.Label(self.form_frame, text="Body (Markdown):").pack(anchor="w", padx=10)
        self.body_text = tk.Text(self.form_frame, font=("Consolas", 10))
        self.body_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # 저장 버튼
        btn_frame = ttk.Frame(self.form_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(btn_frame, text="Save Changes", command=self.on_save).pack(side="right")

    def _setup_preview_tags(self):
        # 간단한 마크다운 스타일링
        self.preview_text.tag_config("h1", font=("Segoe UI", 16, "bold"), spacing3=10)
        self.preview_text.tag_config("h2", font=("Segoe UI", 14, "bold"), spacing3=5)
        self.preview_text.tag_config("bold", font=("Segoe UI", 10, "bold"))
        self.preview_text.tag_config("code", font=("Consolas", 10), background="#f0f0f0")

    def load_model(self, model):
        self.current_model = model
        
        # Form 채우기
        for key, entry in self.entries.items():
            entry.delete(0, tk.END)
            entry.insert(0, model.metadata.get(key, ""))
        self.body_text.delete("1.0", tk.END)
        self.body_text.insert("1.0", model.body)

        # Raw 채우기
        self.raw_text.delete("1.0", tk.END)
        self.raw_text.insert("1.0", model.raw_content)

        # Preview 초기화 (탭 전환시 렌더링)
        self.select(0) # 기본 Form 보기

    def get_data_from_active_tab(self):
        """현재 활성화된 탭에 따라 데이터 반환"""
        tab_idx = self.index(self.select())
        
        if tab_idx == 1: # Raw Tab
            return {"type": "raw", "content": self.raw_text.get("1.0", tk.END).strip()}
        else: # Form Tab (Preview는 편집 불가하므로 Form 데이터 기준)
            meta = {}
            for key, entry in self.entries.items():
                meta[key] = entry.get()
            body = self.body_text.get("1.0", tk.END).rstrip()
            return {"type": "form", "metadata": meta, "body": body}

    def _on_tab_changed(self, event):
        if not self.current_model: return
        
        target_tab = self.index(self.select())
        
        if target_tab == 2: # Preview
            self._render_preview()

    def _render_preview(self):
        data = self.get_data_from_active_tab()
        content = ""
        if data["type"] == "raw":
            content = data["content"] # 전체 텍스트
        else:
            # Form 데이터로 미리보기 조합 (약식)
            content = f"# {data['metadata'].get('name', 'Untitled')}\n\n"
            content += f"> {data['metadata'].get('description', '')}\n\n---\n"
            content += data["body"]

        self.preview_text.config(state="normal")
        self.preview_text.delete("1.0", tk.END)
        
        # 라인 단위로 읽어서 간단한 태그 적용
        for line in content.split("\n"):
            tags = []
            if line.startswith("# "):
                tags.append("h1")
                line = line[2:]
            elif line.startswith("## "):
                tags.append("h2")
                line = line[3:]
            
            self.preview_text.insert(tk.END, line + "\n", tuple(tags))
            
        self.preview_text.config(state="disabled")