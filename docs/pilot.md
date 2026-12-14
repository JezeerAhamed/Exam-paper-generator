# Windows pilot and release checklist

## 1.1.0-beta.1 · Windows source candidate

Fresh installs use generic teacher details, local fonts and manual cropping. The practice generator creates three original questions. Invalid manifests and duplicate project names are rejected. Exam and handout exports check for missing files and replace the destination only after encoding. Word and answer key placeholders are disabled. The version follows the previous internal 1.0.1. No binary installer is included.

## Moving from an older checkout

Before switching branches, back up the installation including both config and assets directories, projects, models and original PDFs outside Git. Switching branches can remove previously tracked assets and state. Use a fresh checkout and a copied project. Re-enter branding in the new settings. Check source paths, project reopening, numbering, margins and header spacing against a known paper. Keep the previous installation until you approve a printed comparison.

Manifest-free legacy folders remain readable. Use unique snapshot names. Restoration fills missing PNGs in the current bank only. Settings, recents, builder state and snapshots are shared within one checkout. Avoid concurrent sessions and check the builder before changing projects.

## Five-minute demonstration

Open Practice and show the original page. Crop one question and tag it. Select two questions in the bank, add each once and reverse their order. Switch one number off. Export an exam, then a handout for the same topic. Compare the diagrams, spacing and item count against the source. Close and reopen the project.

## Feedback and support

Use [issues](https://github.com/JezeerAhamed/Exam-paper-generator/issues) for ordinary bugs and feature requests. Include the Windows version, Python version and revision. Use the synthetic sample. For a pilot, record voluntary answers without names.

1. What subject and script did you test? Could you install without help?
2. Could you save a crop, find it again and export both documents? Where did you stop?
3. Did the order, numbering, margins or characters change on screen or paper?
4. Which step took the most time? Would you reuse this for another assessment?

## Manual checks before release

- Test a clean install on a second Windows machine. Check display scaling. Reopen a copied legacy project and verify original files are unchanged.
- Inspect Tamil vowel signs and Sinhala conjuncts with a fluent reader. Print at actual size. Test a long paper, tall diagram, locked destination and missing font.
- In a disposable practice copy interrupt a save and inspect recovery. Test a named snapshot, moved source PDF and a second project in the same session.
- If separately licensed weights are available, use a trusted local model in an isolated environment. Compare detections with a manually counted sample and test fallback without a model.

## Roadmap

Review historical assets separately, validate teacher workflows and address lost or clipped content first. Then separate subject-specific header settings, improve project portability and measure memory use. Consider a Windows build after reviewing third-party notices, testing on a clean machine and obtaining release approval.
