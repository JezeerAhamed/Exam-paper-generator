import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import pymupdf
import pytest
from PIL import Image, ImageDraw
from PySide6.QtWidgets import QApplication

from src.backend.handout_layout import HandoutLayoutEngine
from src.backend.project import ProjectManager
from src.utils.converter import PDFToImageConverter as Converter
from src.utils.exporter import PDFExporter


@pytest.fixture(scope="session", autouse=True)
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    yield
    Converter.close_cache()


@pytest.mark.parametrize("manifest", ["{", "[]", '{"iconic_exam_maker":true,"version":"x"}', "{}"])
def test_invalid_manifest(tmp_path, manifest):
    path = tmp_path / "project.json"
    path.write_text(manifest)
    pm = ProjectManager()
    assert pm.load_project(str(tmp_path)) is None
    assert not pm.get_recents()
    assert path.read_text() == manifest


def test_preserve_existing_project(tmp_path):
    pm = ProjectManager()
    pm.create_project("Pilot", str(tmp_path))
    path = Path("Pilot/project.json")
    before = path.read_bytes()
    assert not pm.create_project("Pilot", str(tmp_path))
    assert path.read_bytes() == before


def test_orphan_metadata(tmp_path):
    pm = ProjectManager()
    pm.create_project("Pilot", str(tmp_path))
    folder = Path("Pilot/questions/sample")
    folder.mkdir()
    original = folder / "Q001.json"
    original.write_text("{}")
    assert pm.save_question("sample", {}, Image.new("RGB", (80, 40))) == (True, "Q002")
    assert original.read_text() == "{}"


def test_cache_after_failed_import():
    with pymupdf.open() as doc:
        doc.new_page()
        doc.save("input.pdf")
    assert Converter.convert_page("input.pdf", 0, 72)
    assert Converter.convert_page("missing.pdf", 0) is None
    assert Converter.convert_page("input.pdf", 0, 72)


@pytest.mark.parametrize("handout", [False, True])
def test_missing_question_preserves_previous_export(handout):
    output = Path("existing.pdf")
    output.write_bytes(b"old")
    export = HandoutLayoutEngine().generate_handout if handout else PDFExporter.generate_exam_pdf
    with pytest.raises(FileNotFoundError):
        export([{"img_path": "missing.png"}], str(output))
    assert output.read_bytes() == b"old"


def test_gui_crop_bank_and_pdfs(tmp_path, app, monkeypatch):
    from main import ensure_app_folders, validate_environment, MainWindow
    from PySide6.QtCore import QRectF
    from PySide6.QtWidgets import QMessageBox
    from src.utils.styles import load_stylesheet

    def unexpected(*args):
        pytest.fail(str(args[1:3]))

    for method in ("critical", "warning", "information", "question"):
        monkeypatch.setattr(QMessageBox, method, unexpected)
    assert not validate_environment()
    ensure_app_folders()
    app.setStyleSheet(load_stylesheet())
    window = MainWindow()
    assert window._load_version() == (Path(__file__).resolve().parents[1] / "iconic_exam_maker" / "VERSION").read_text().strip()
    window.show()
    app.processEvents()
    assert not window.importer.chk_auto_crop.isChecked()
    assert not window.builder.btn_export_docx.isEnabled()
    assert not window.builder.btn_export_key.isEnabled()
    project = window.pm.create_project("பயிற்சி", str(tmp_path))
    window.on_project_opened(project)
    with pymupdf.open() as doc:
        page = doc.new_page(width=300, height=200)
        page.insert_text((15, 24), "What is the SI unit of force?")
        doc.save("sample.pdf")
    window.importer.add_files([str(tmp_path / "sample.pdf")])
    window.importer.start_processing()
    assert window.editor.total_pages == 1
    window.editor.on_crop_defined(QRectF(0, 0, 800, 180))
    window.editor.edit_topic.setText("விசை")
    window.editor.save_crop()
    assert not hasattr(window.editor, "current_crop_pix")
    bank = Path(project["path"]) / "questions"
    path, = bank.rglob("Q001.json")
    question = json.loads(path.read_text(encoding="utf8"))
    assert question["topic"] == "விசை"
    image = path.with_suffix(".png")
    with Image.open(image) as im:
        assert im.convert("L").getextrema()[0] < 80
    window.browser.refresh_grid()
    assert window.browser.grid_layout.count() == 1
    window.browser._select_card(window.browser.grid_layout.itemAt(0).widget())
    window.browser.add_selected_question()
    questions = window.builder.get_questions_in_order()
    assert len(questions) == 1
    assert PDFExporter.generate_exam_pdf(questions, "exam.pdf")
    # An unbranded exam should have no empty grey logo panel.
    proof = Converter.convert_page("exam.pdf", 0, 72)
    assert proof.getpixel((proof.width // 2, 60)) == (255, 255, 255)
    for white in (True, False):
        output = f"unit-{white}.pdf"
        assert HandoutLayoutEngine().generate_handout(questions, output, {"white_background": white})
        assert Converter.get_page_count(output) == 1
    assert Converter.get_page_count("exam.pdf") == 1
    assert window.pm.load_project(project["path"])
    window.builder.refresh_live_preview(force=True)
    assert window.builder._live_preview_total == 1
    window.builder.refresh_live_preview(force=True)
    assert window.builder._live_preview_total == 1
    window.close()
    assert not Path(window.builder._tmp_dir).exists()


def test_config_recovery():
    from main import validate_config
    path = Path("config.json")
    Path("config.json.corrupted").write_text("first")
    path.write_text("[]")
    assert not validate_config(str(path))
    assert Path("config.json.corrupted").read_text() == "first"
    assert Path("config.json.corrupted.1").read_text() == "[]"


def test_worker_writes_unicode(tmp_path):
    from src.utils.io_worker import JsonWriteWorker
    path = tmp_path / "state.json"
    data = {"subject": "விசை"}
    worker = JsonWriteWorker(str(path), data)
    worker.start()
    assert worker.wait(5000)
    assert json.loads(path.read_text(encoding="utf8")) == data


def test_atomic_pdf_failure(monkeypatch):
    from src.utils.pdf_output import save_pages
    Path("out.pdf").write_bytes(b"original")

    def fail(self, path, *args, **kwargs):
        path.write_bytes(b"partial")
        raise OSError("disk full")

    monkeypatch.setattr(Image.Image, "save", fail)
    with pytest.raises(OSError):
        save_pages([Image.new("RGB", (40, 40))], "out.pdf")
    assert Path("out.pdf").read_bytes() == b"original"
    assert len(list(Path.cwd().glob("*.pdf"))) == 1


def test_numbering(monkeypatch):
    labels = []
    original = ImageDraw.ImageDraw.text

    def record(self, xy, text, *args, **kwargs):
        labels.append(text)
        return original(self, xy, text, *args, **kwargs)

    monkeypatch.setattr(ImageDraw.ImageDraw, "text", record)
    Image.new("RGB", (120, 60)).save("crop.png")
    rows = [{"img_path": "crop.png", "show_number": flag} for flag in (True, False, True)]
    assert PDFExporter.generate_exam_pdf(rows, "numbers.pdf", config={
        "start_question_number": 7, "question_number_style": "q_prefix"})
    assert [s for s in labels if s.startswith("Q") and s.endswith(".")] == ["Q7.", "Q8."]


def test_sample(tmp_path):
    from sample import create_sample
    project = create_sample(tmp_path)
    assert len(list(project.rglob("*.png"))) == 3
    with pytest.raises(FileExistsError):
        create_sample(tmp_path)


@pytest.mark.parametrize("handout", [False, True])
def test_tall_crop_keeps_bottom_marker(handout):
    image = Image.new("RGB", (600, 5000), "white")
    ImageDraw.Draw(image).rectangle((0, 4800, 599, 4999), fill="red")
    image.save("tall.png")
    export = HandoutLayoutEngine().generate_handout if handout else PDFExporter.generate_exam_pdf
    assert export([{"img_path": "tall.png"}], "paper.pdf")
    page = Converter.convert_page("paper.pdf", Converter.get_page_count("paper.pdf") - 1, 36)
    assert any(r > 200 and g < 50 and b < 50 for r, g, b in page.get_flattened_data())


def test_rejects_non_pdf_and_oversized_page(tmp_path):
    Image.new("RGB", (30, 30)).save("picture.png")
    assert Converter.get_page_count("picture.png") == 0
    assert Converter.convert_page("picture.png", 0) is None
    Path("bad.pdf").write_bytes(b"not a PDF")
    assert Converter.get_page_count("bad.pdf") == 0
    with pymupdf.open() as doc:
        doc.new_page(width=1440, height=1800)
        doc.save("poster.pdf")
    assert Converter.convert_page("poster.pdf", 0, 300) is None
    assert Converter.convert_page("poster.pdf", 0, 72)


def test_only_open_pdf_exports(monkeypatch):
    from src.utils import platform_utils
    calls = []
    monkeypatch.setattr(platform_utils.os, "startfile", calls.append, raising=False)
    Path("notes.txt").write_text("notes")
    assert not platform_utils.open_path("notes.txt")
    assert calls == []


def test_bank_in_folder_with_json_in_name(tmp_path):
    from src.ui.browser import QuestionBankBrowser
    pm = ProjectManager()
    pm.create_project("class.json.copy", str(tmp_path))
    assert pm.save_question("source", {}, Image.new("RGB", (60, 60)))[0]
    browser = QuestionBankBrowser(pm)
    browser.refresh_grid()
    assert browser.grid_layout.count() == 1
    browser.close()


def test_bank_boundary_and_legacy_project(tmp_path):
    from src.backend.project import in_question_bank
    pm = ProjectManager()
    project = pm.load_project(str(tmp_path))
    assert in_question_bank(project, tmp_path / "questions" / "lesson" / "Q001.png")
    assert not in_question_bank(project, tmp_path / "questions" / ".." / "other.png")
    assert not in_question_bank(project, tmp_path / "questions2" / "other.png")


def test_malformed_history_and_config(tmp_path, app):
    from main import ensure_app_folders, MainWindow
    ensure_app_folders()
    Path("config/export_history.json").write_text('[null,{"path":"notes.txt"}]')
    window = MainWindow()
    assert window.builder.export_history == []
    window.close()
