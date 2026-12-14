"""Create a small local project with original practice questions."""
from pathlib import Path

import pymupdf

from src.backend.project import ProjectManager
from src.utils.converter import PDFToImageConverter as Converter


def create_sample(parent):
    manager = ProjectManager(str(parent / "config"))
    project = manager.create_project("Practice", str(parent))
    if not project:
        raise FileExistsError("Practice already exists. Open it or choose another parent.")
    folder = Path(project["path"])
    source = folder / "pdfs" / "practice.pdf"
    with pymupdf.open() as doc:
        page = doc.new_page(width=420, height=300)
        page.insert_text((24, 40), "State the SI unit of force.")
        page.insert_text((24, 112), "A 2 kg cart accelerates at 3 m/s². Find the net force.")
        page.insert_text((24, 184), "Sketch the velocity-time graph for constant positive acceleration.")
        doc.save(str(source))
    try:
        image = Converter.convert_page(str(source), 0, dpi=216)
        if image is None:
            raise RuntimeError("Unable to render practice page")
        for i, topic in enumerate(("Units", "Dynamics", "Motion")):
            top = i * 216
            crop = image.crop((36, top + 60, 1224, top + 168))
            data = dict(topic=topic, marks=i+1, page=1, source_pdf=source.name, source_pdf_path=str(source))
            if not manager.save_question(source.name, data, crop)[0]:
                raise OSError("Could not save practice question")
    finally:
        Converter.close_cache()
    return folder


if __name__ == "__main__":
    print(create_sample(Path.cwd()))
