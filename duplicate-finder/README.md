# HASFORGE Duplicate Finder

Find identical files on your computer and reclaim the space they waste —
safely. Built and tested live in HASFORGE video 02.

**Real test result:** a 2.62 GB sample folder (16 files) contained
4 duplicate sets and 6 extra copies wasting **1.52 GB**. The program found
all of them, moved the extras to quarantine after confirmation, and undo
restored every file. Two same-size but different files were correctly
*not* flagged.

## Safety first

- Scanning is **read-only** — a scan changes nothing.
- Nothing is ever silently deleted. Extra copies are **moved to a
  quarantine folder** only after you confirm.
- **One copy of every file is always kept.**
- Every move is written to a `manifest.json`, and `undo` puts everything back.
- Duplicates are proven by SHA-256 content hash, not by name or size alone.

## Run it

Requires Python 3.9+ (Windows, macOS, Linux). No dependencies to install.

```bash
# App window (choose folder, scan, confirm)
python hasforge_duplicate_finder.py

# Scan a folder and see the report (changes nothing)
python hasforge_duplicate_finder.py scan "C:\Users\You\Downloads"

# Scan, then ask before moving extras to quarantine
python hasforge_duplicate_finder.py clean "C:\Users\You\Downloads"

# Save a JSON report too
python hasforge_duplicate_finder.py scan ~/Downloads --json report.json

# Undo a quarantine move
python hasforge_duplicate_finder.py undo "path/to/manifest.json"
```

## How it works (the plan / map)

1. **Walk** the folder (skipping system folders and symlinks), recording
   every file's size.
2. **Group by size** — only same-size files can possibly be duplicates,
   so most files are never even opened. This is what makes it fast.
3. **Quick hash** the candidates (head + middle + tail, SHA-256).
4. **Full hash** the survivors — only byte-identical files are reported.
5. **Report** each set: copies, size, wasted space, which copy is kept.
6. **Quarantine** (only with your YES): extras move to
   `.hasforge-quarantine/<date-time>/` with a manifest for undo.

## Files

- `hasforge_duplicate_finder.py` — the whole program (app window + commands)
- `README.md` — this file
- `PLAN.md` — build plan and test record

Free tool from HASFORGE — one real program every day, tested live, given free.
