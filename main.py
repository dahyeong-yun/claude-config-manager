import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import os
import sys
import logging
import traceback

# 모듈 임포트
from models import ConfigModel, FileModel
from views import Sidebar, EditorTabs

# 1. 로깅 설정
def setup_logging():
    log_file = os.path.join(os.path.expanduser("~"), ".claude_manager.log")
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(module)s - %(message)s',
        encoding='utf-8'
    )
    # 콘솔 출력도 추가 (개발용)
    console = logging.StreamHandler()
    console.setLevel(logging.ERROR)
    logging.getLogger('').addHandler(console)
    return log_file

class AppController:
    def __init__(self, root):
        self.root = root
        self.root.title("Claude Config Manager")
        self.root.geometry("1000x700")
        
        try:
            self.config = ConfigModel()
            self.current_file_model = None
            
            # 스타일
            style = ttk.Style()
            style.theme_use('clam')

            # 레이아웃
            self.paned = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
            self.paned.pack(fill=tk.BOTH, expand=True)

            self.sidebar = Sidebar(self.paned, self.config.root_path, self.on_file_select, self.on_sidebar_action)
            self.paned.add(self.sidebar, weight=1)

            self.editor = EditorTabs(self.paned, self.on_save)
            self.paned.add(self.editor, weight=4)
            
            logging.info("Application initialized successfully.")

        except Exception as e:
            logging.critical(f"Initialization failed: {e}\n{traceback.format_exc()}")
            messagebox.showerror("Critical Error", f"Failed to initialize app: {e}")
            sys.exit(1)

    def on_file_select(self, filepath):
        # 변경사항 체크
        if self.current_file_model and self.current_file_model.is_dirty:
            if not messagebox.askyesno("Unsaved Changes", "Save changes before switching?"):
                return 

        try:
            logging.info(f"Opening file: {filepath}")
            self.current_file_model = FileModel(filepath)
            self.current_file_model.load()
            self.editor.load_model(self.current_file_model)
            self.root.title(f"Claude Config Manager - {os.path.basename(filepath)}")
        except PermissionError:
            logging.error(f"Permission denied: {filepath}")
            messagebox.showerror("Permission Error", "You do not have permission to read this file.")
        except Exception as e:
            logging.error(f"Error loading file {filepath}: {e}\n{traceback.format_exc()}")
            messagebox.showerror("Load Error", f"Failed to load file: {e}")

    def on_save(self):
        if not self.current_file_model: return

        try:
            # 충돌 검사
            if self.current_file_model.check_conflict():
                logging.warning(f"File conflict detected: {self.current_file_model.filepath}")
                if not messagebox.askyesno("Conflict", "File modified externally. Overwrite?"):
                    return

            data = self.editor.get_data_from_active_tab()
            
            if data["type"] == "raw":
                self.current_file_model.save(None, None, from_raw=True, raw_text=data["content"])
            else:
                self.current_file_model.save(data["metadata"], data["body"])
            
            logging.info(f"File saved: {self.current_file_model.filepath}")
            messagebox.showinfo("Success", "File saved successfully.")
            
        except PermissionError:
            logging.error(f"Permission denied on save: {self.current_file_model.filepath}")
            messagebox.showerror("Permission Error", "Cannot save file. Permission denied.")
        except Exception as e:
            logging.error(f"Save failed: {e}\n{traceback.format_exc()}")
            messagebox.showerror("Save Error", f"An error occurred while saving: {e}")

    def on_sidebar_action(self, action, path):
        try:
            if action == "new":
                self._create_file(path)
            elif action == "delete":
                self._delete_file(path)
            elif action == "rename":
                self._rename_file(path)
        except Exception as e:
            logging.error(f"Action '{action}' failed on {path}: {e}\n{traceback.format_exc()}")
            messagebox.showerror("Action Failed", str(e))

    def _create_file(self, path):
        target_dir = path if os.path.isdir(path) else os.path.dirname(path)
        name = simpledialog.askstring("New File", "Enter filename (without .md):")
        if not name: return
        
        new_path = os.path.join(target_dir, f"{name}.md")
        if os.path.exists(new_path):
            messagebox.showerror("Error", "File already exists.")
            return

        template = f"---\nname: {name}\ndescription: New Item\n---\n# {name}\n\nWrite content here."
        try:
            with open(new_path, 'w', encoding='utf-8') as f:
                f.write(template)
            logging.info(f"Created file: {new_path}")
            self.sidebar.refresh()
        except OSError as e:
            raise Exception(f"OS Error: {e}")

    def _delete_file(self, path):
        if messagebox.askyesno("Confirm", f"Delete {os.path.basename(path)}?"):
            os.remove(path)
            logging.info(f"Deleted file: {path}")
            self.sidebar.refresh()

    def _rename_file(self, path):
        new_name = simpledialog.askstring("Rename", "New filename:", initialvalue=os.path.basename(path))
        if new_name:
            dir_name = os.path.dirname(path)
            new_path = os.path.join(dir_name, new_name)
            os.rename(path, new_path)
            logging.info(f"Renamed {path} to {new_path}")
            self.sidebar.refresh()

if __name__ == "__main__":
    log_path = setup_logging()
    print(f"Logging to: {log_path}")
    
    root = tk.Tk()
    # 전역 예외 처리 (Tkinter 메인루프 내 에러)
    def report_callback_exception(self, exc, val, tb):
        logging.error(f"Uncaught exception: {val}\n{traceback.format_exc()}")
        messagebox.showerror("Error", f"An unexpected error occurred: {val}")
    
    tk.Tk.report_callback_exception = report_callback_exception
    
    app = AppController(root)
    root.mainloop()