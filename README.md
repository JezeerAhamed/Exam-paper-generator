# Exam Paper Generator

[![Windows desktop checks](https://github.com/JezeerAhamed/Exam-paper-generator/actions/workflows/windows.yml/badge.svg?event=pull_request)](https://github.com/JezeerAhamed/Exam-paper-generator/actions/workflows/windows.yml)

Crop questions from PDFs you have permission to use, save them in a local question bank and assemble a numbered exam or unit handout. Crops keep diagrams, equations and multilingual text together without retyping.

**Windows 1.1.0-beta.1 · Python 3.11 · [AGPL-3.0-only](LICENSE)**
Maintained by [Jezeer Ahamed](https://github.com/JezeerAhamed), an A/L Physics teacher in Sri Lanka. Manual cropping runs locally without an account, model or paid service.

![Three practice questions in the Windows Question Bank with a motion question selected](docs/bank.png)

## Try three practice questions

Use a fresh writable folder separate from your teaching installation. You need 64-bit Python 3.11 with the Windows launcher and internet access for installation. Extract the source ZIP and open PowerShell in the folder containing this README. For a pre-release checkout with Git, run `git clone --depth 1 --branch development/open-source-readiness https://github.com/JezeerAhamed/Exam-paper-generator.git exam-preview` then `cd exam-preview`. Back up existing data before changing branches.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools
.\.venv\Scripts\python.exe -m pip install -r iconic_exam_maker/requirements.txt
.\.venv\Scripts\python.exe iconic_exam_maker/sample.py
.\.venv\Scripts\python.exe iconic_exam_maker/main.py
```

1. Choose **Open Existing Project** and select the generated **Practice** folder. The sample command refuses to overwrite it. Only the last command is needed on subsequent launches.
2. In **Question Bank**, select a question to preview it. Click **Add All** once. In **Paper Builder**, check the reverse-order option, numbering and spacing.
3. Choose **Export PDF**, review the teacher and subject fields and save outside the checkout. Check all three questions appear. Try **Handout PDF** with a unit title and the white background.
4. Drag `Practice/pdfs/practice.pdf` into **Import Projects**. Select **Start Cropping**, drag around a question, enter its topic and marks, then choose **Save Crop**. Find the new item in the bank.

For your own material choose **Create New Project** and a new folder name outside the checkout. The bank stores PNG crops with JSON metadata including source paths. Keep original PDFs in place for later edits. Treat projects, settings, snapshots and logs as private.

## Settings and troubleshooting

- On first launch the app creates `config/config.json`. With the app closed, edit the existing `institute` fields for name, lecturer, qualification and logo path. Keep a private backup. Adjust the header in the exam and handout dialogs.
- If prompted about fonts, choose **Later** to explore. Check Windows fonts for Times New Roman, Arial, Latha or Nirmala UI and Iskoola Pota. Only install fonts you have permission to use. Check Tamil and Sinhala headings and print a proof before teaching.
- Restore a missing PNG or remove the broken card. If saving fails, close the PDF reader and choose another writable location.
- Check the folder and manifest version if a project fails to open. Work on a copy. Damaged settings may be renamed to `config.json.corrupted` or a numbered variant.
- For import errors, install and launch with the same virtual environment. See [migration and support](docs/pilot.md).

## Scope and roadmap

Cropped text in raster PDFs is not searchable. Some headers and constants still reflect Sri Lankan science exams. Tall questions are scaled to fit. Verify legibility. At 300 dpi, pages over 32 million pixels and locked PDFs cannot be cropped. Word and answer key controls are disabled. Experimental AI detection requires trusted weights and Ultralytics, both excluded. macOS, Linux and packaged builds are unverified.

[Release notes](iconic_exam_maker/CHANGELOG.md) · [Contributing and tests](CONTRIBUTING.md) · [Security](SECURITY.md) · [Pilot, roadmap and change notes](docs/pilot.md)

## Licence

Copyright © 2026 Jezeer Ahamed. This project is free software under the [GNU Affero General Public License version 3 only](LICENSE), without warranty. See [third-party notices](THIRD_PARTY_NOTICES.md). The licence covers this project’s own material. It grants no rights to third-party papers, logos, fonts, model weights or personal records. Your own teaching content remains yours.
