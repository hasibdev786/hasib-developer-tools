# Plan / map — HASFORGE Duplicate Finder (video 02)

## Problem
Downloads, backups and "final (1)" copies quietly eat gigabytes. Paid
cleaner apps charge monthly for what is a simple, provable job.

## Design
- One Python file, zero dependencies, Windows/macOS/Linux.
- Two faces, one engine: app window (tkinter) + terminal commands
  (`scan`, `clean`, `undo`).
- Speed trick: group by size first, quick-hash second, full SHA-256 last.
- Safety: read-only scan, confirmation before any move, quarantine instead
  of delete, manifest + undo, always keep one copy.

## Test record (real, 2027-01-01)
Sample folder: 16 files, 2.62 GB, with planted duplicates:
- holiday-trip.mp4 — 3 copies x 420 MB (840 MB wasted)
- camera-backup.zip — 3 copies x 180 MB (360 MB wasted)
- family-event.mp4 — 2 copies x 260 MB (260 MB wasted)
- project-archive.zip — 2 copies x 95 MB (95 MB wasted)
- 6 unique files + 2 same-size different-content files (must not flag)

Result: 4 duplicate sets, 6 extra copies, **1.52 GB reclaimable** — exact.
Clean moved 6 files to quarantine after YES; undo restored all 6;
same-size different files were not flagged. PASS.
