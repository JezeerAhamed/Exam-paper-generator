from __future__ import annotations

import json
import os
from pathlib import Path
from datetime import datetime as _dt

CURRENT_PROJECT_VERSION = 1

def in_question_bank(project, path):
    """Keep bank operations under the selected project even through links."""
    if not project:
        return False
    try:
        bank = Path(project["path"]).resolve() / "questions"
        return Path(path).resolve().is_relative_to(bank)
    except (OSError, RuntimeError, ValueError):
        return False


class ProjectManager:
    """
    Manages project sessions and recent file history.
    """
    def __init__(self, settings_dir="config"):
        self.settings_dir = settings_dir
        self.recents_file = os.path.join(settings_dir, "recents.json")
        self.current_project = None
        self._ensure_config()

    def _ensure_config(self):
        os.makedirs(self.settings_dir, exist_ok=True)
        if not os.path.exists(self.recents_file):
            self._save_recents([])

    def _load_recents(self):
        try:
            with open(self.recents_file, 'r', encoding='utf-8') as f:
                items = json.load(f)
                if not isinstance(items, list):
                    return []
                return [item for item in items if isinstance(item, dict)
                        and all(isinstance(item.get(key), str) for key in ("name", "path"))]
        except (FileNotFoundError, PermissionError):
            return []
        except (ValueError, UnicodeError) as e:
            print(f"[project.py] Corrupted recents file: {e}")
            return []

    def _save_recents(self, recents):
        with open(self.recents_file, 'w') as f:
            json.dump(recents, f, indent=4)

    def get_recents(self) -> list[dict]:
        return self._load_recents()

    def get_recent_projects(self):
        return self._load_recents()

    def create_project(self, name: str, path: str) -> dict | None:
        """Creates a new project structure"""
        if not name.strip() or name in (".", "..") or any(c in name for c in "/\\:"):
            return None
        full_path = os.path.join(path, name)
        try:
            os.makedirs(full_path, exist_ok=False)
        except FileExistsError:
            return None

        # Subdirs
        os.makedirs(os.path.join(full_path, "pdfs"), exist_ok=True)
        os.makedirs(os.path.join(full_path, "questions"), exist_ok=True)
        os.makedirs(os.path.join(full_path, "papers"), exist_ok=True)

        # Write project.json manifest
        manifest = {
            "version": CURRENT_PROJECT_VERSION,
            "name": name,
            "created": _dt.now().isoformat(),
            "last_opened": _dt.now().isoformat(),
            "iconic_exam_maker": True,
        }
        manifest_path = os.path.join(full_path, "project.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)

        project_data = {
            "name": name,
            "path": full_path,
            "created": _dt.now().isoformat(),
            "last_opened": _dt.now().isoformat(),
            "files": []
        }

        self.current_project = project_data
        self._add_to_recents(project_data)
        return project_data

    def load_project(self, project_path: str) -> dict | None:
        if os.path.isdir(project_path):
            manifest_path = os.path.join(project_path, "project.json")
            if os.path.exists(manifest_path):
                try:
                    with open(manifest_path, encoding="utf-8") as f:
                        manifest = json.load(f)
                except (OSError, ValueError):
                    return None
                if not isinstance(manifest, dict) or manifest.get("iconic_exam_maker") is not True:
                    return None
                version = manifest.get("version", 1)
                if type(version) is not int or not 1 <= version <= CURRENT_PROJECT_VERSION:
                    return None
            # Keep legacy manifest-free folders readable. Recents track last_opened.
            name = os.path.basename(project_path)
            project_data = {
                "name": name,
                "path": project_path,
                "last_opened": _dt.now().isoformat()
            }
            self.current_project = project_data
            self._add_to_recents(project_data)
            return project_data
        return None

    def _add_to_recents(self, project_data):
        recents = self._load_recents()
        # Remove if exists (to bump to top)
        recents = [p for p in recents if p["path"] != project_data["path"]]
        recents.insert(0, {
            "name": project_data["name"],
            "path": project_data["path"],
            "last_opened": project_data["last_opened"]
        })
        self._save_recents(recents[:10]) # Keep top 10

    def remove_from_recents(self, path: str) -> None:
        """Remove a path from the recents list."""
        recents = self.get_recents()
        recents = [r for r in recents if r.get("path") != path]
        try:
            recents_file = os.path.join(self.settings_dir, "recents.json")
            with open(recents_file, "w", encoding="utf-8") as f:
                json.dump(recents, f, indent=2)
        except (OSError, PermissionError) as e:
            print(f"Could not update recents: {e}")

    def save_question(self, pdf_name: str, question_data: dict, image: object) -> tuple[bool, str | None]:
        """
        Saves a single question to the project directory with sequential numbering.
        'image' can be PIL Image or bytes.
        """
        if not self.current_project:
            return False, None

        # 1. Ensure PDF-specific subdirectory
        safe_pdf_name = "".join([c if c.isalnum() else "_" for c in pdf_name])
        q_root = os.path.join(self.current_project["path"], "questions", safe_pdf_name)
        if not in_question_bank(self.current_project, q_root):
            return False, None
        try:
            os.makedirs(q_root, exist_ok=True)
        except OSError:
            return False, None

        # 2. Get next sequential number
        q_num = self._get_next_q_number(q_root)
        q_id = f"Q{q_num:03d}"

        img_path = os.path.join(q_root, f"{q_id}.png")
        json_path = os.path.join(q_root, f"{q_id}.json")

        # Reserve both names exclusively. Roll back only files created here.
        created = []
        try:
            from PIL import Image
            metadata = dict(question_data, id=q_id, saved_at=_dt.now().isoformat())
            data = json.dumps(metadata, indent=4)
            with open(img_path, "xb") as f:
                created.append(img_path)
                if isinstance(image, Image.Image):
                    image.save(f, "PNG", dpi=(300, 300))
                else:
                    f.write(image)
            with open(json_path, "x", encoding="utf-8") as f:
                created.append(json_path)
                f.write(data)
            question_data.update(metadata)
            return True, q_id
        except (OSError, TypeError, ValueError):
            for path in created:
                try:
                    os.remove(path)
                except OSError:
                    pass
            return False, None

    def _get_next_q_number(self, q_dir):
        """Finds the next available QXXX index in the directory."""
        import re
        max_num = 0
        if not os.path.exists(q_dir):
            return 1

        for f in os.listdir(q_dir):
            if f.startswith("Q") and f.endswith((".png", ".json")):
                match = re.search(r"Q(\d+)", f)
                if match:
                    num = int(match.group(1))
                    if num > max_num:
                        max_num = num
        return max_num + 1
