# Changelog

## 1.1.0-beta.1 · Windows source candidate

First teacher pilot built on the existing 1.0.1 desktop application. This is a prerelease for testing on copies.

- Set up the three-question Practice project and try manual PDF cropping without a model.
- Personalise the exam and handout using local settings and installed fonts. No institutional artwork, Windows fonts or session records ship in this tree.
- Keep tall question images within the page. Check small text after scaling. Export to a temporary PDF first and preserve the old file on failure.
- Reject duplicate project names, unreadable manifests and missing images. Preserve existing question records and restrict file operations to the bank.
- Restrict PDF rendering to unlocked PDF pages of up to 32 million pixels at the requested resolution. Use smaller pages for the editor, which works at 300 dpi.
- Use AGPL-3.0-only for this source. See the root licence and third-party notices.

**Migration** — back up projects, settings and branding before switching from the earlier tree. Install separately. Word and answer-key placeholders are disabled. Read the [pilot checklist](../docs/pilot.md) before using original work.

## 1.0.1
- UI polish and animations
- Builder thumbnails + ordering controls
- Export preview + test export
- Advanced settings dialog with live preview
- Crash logging and session restore
