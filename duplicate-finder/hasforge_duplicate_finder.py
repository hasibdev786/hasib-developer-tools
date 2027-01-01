#!/usr/bin/env python3
"""HASFORGE Duplicate Finder — find identical files, reclaim space safely.

Cross-platform (Windows / macOS / Linux), Python 3.9+, no dependencies.

Safety rules (built in, not optional):
  * Scanning is read-only. Nothing is changed by a scan.
  * Files are only MOVED to a quarantine folder, never silently deleted.
  * Moving requires explicit confirmation (type YES, or click Confirm).
  * One copy of every duplicate group is always kept.
  * Every move is logged to a JSON manifest so it can be undone.

Usage:
  python hasforge_duplicate_finder.py                 # open the app window
  python hasforge_duplicate_finder.py scan FOLDER     # scan and report
  python hasforge_duplicate_finder.py scan FOLDER --json report.json
  python hasforge_duplicate_finder.py clean FOLDER    # scan, then ask before moving
  python hasforge_duplicate_finder.py undo MANIFEST   # put quarantined files back
"""
import argparse, hashlib, json, os, shutil, sys, time
from collections import defaultdict
from pathlib import Path

CHUNK = 1024 * 1024
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".Trash", "$RECYCLE.BIN",
             "System Volume Information", ".hasforge-quarantine"}


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024 or unit == "TB":
            return f"{n:.2f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024.0


def file_hash(path, quick=False):
    """SHA-256 of a file. quick=True hashes head+middle+tail (fast pre-check)."""
    h = hashlib.sha256()
    size = path.stat().st_size
    with open(path, "rb") as f:
        if quick and size > CHUNK * 3:
            for offset in (0, size // 2 - CHUNK // 2, size - CHUNK):
                f.seek(offset)
                h.update(f.read(CHUNK))
        else:
            while True:
                block = f.read(CHUNK)
                if not block:
                    break
                h.update(block)
    return h.hexdigest()


def scan(root, min_size=1, progress=None):
    """Return (stats, groups). groups = list of dicts, biggest waste first."""
    root = Path(root).expanduser().resolve()
    by_size = defaultdict(list)
    scanned = 0
    total_bytes = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            try:
                if p.is_symlink():
                    continue
                size = p.stat().st_size
            except OSError:
                continue
            if size < min_size:
                continue
            scanned += 1
            total_bytes += size
            by_size[size].append(p)
    # Only same-size files can be duplicates: hash those (quick, then full).
    groups = []
    candidates = [ps for ps in by_size.values() if len(ps) > 1]
    done = 0
    total_candidates = sum(len(ps) for ps in candidates)
    for paths in candidates:
        by_quick = defaultdict(list)
        for p in paths:
            try:
                by_quick[file_hash(p, quick=True)].append(p)
            except OSError:
                pass
            done += 1
            if progress:
                progress(done, total_candidates)
        for quick_group in by_quick.values():
            if len(quick_group) < 2:
                continue
            by_full = defaultdict(list)
            for p in quick_group:
                try:
                    by_full[file_hash(p)].append(p)
                except OSError:
                    pass
            for digest, ps in by_full.items():
                if len(ps) > 1:
                    ps = sorted(ps, key=lambda p: (len(str(p)), str(p)))
                    size = ps[0].stat().st_size
                    groups.append({
                        "hash": digest, "size": size, "files": [str(p) for p in ps],
                        "keep": str(ps[0]), "copies": len(ps),
                        "wasted": size * (len(ps) - 1),
                    })
    groups.sort(key=lambda g: -g["wasted"])
    stats = {
        "folder": str(root), "files_scanned": scanned,
        "total_bytes": total_bytes, "duplicate_groups": len(groups),
        "duplicate_files": sum(g["copies"] - 1 for g in groups),
        "reclaimable_bytes": sum(g["wasted"] for g in groups),
    }
    return stats, groups


def print_report(stats, groups, limit=20):
    print(f"\nFolder scanned : {stats['folder']}")
    print(f"Files scanned  : {stats['files_scanned']:,}")
    print(f"Total size     : {human(stats['total_bytes'])}")
    print(f"Duplicate sets : {stats['duplicate_groups']:,}")
    print(f"Extra copies   : {stats['duplicate_files']:,}")
    print(f"SPACE YOU CAN RECLAIM: {human(stats['reclaimable_bytes'])}\n")
    for i, g in enumerate(groups[:limit], 1):
        print(f"[{i}] {g['copies']} copies x {human(g['size'])}"
              f"  ->  waste {human(g['wasted'])}")
        for f in g["files"]:
            mark = "KEEP " if f == g["keep"] else "extra"
            print(f"      {mark}  {f}")
    if len(groups) > limit:
        print(f"      ... and {len(groups) - limit} more sets")


def quarantine(groups, root):
    """Move every extra copy into <root>/.hasforge-quarantine/<timestamp>/.
    Returns manifest path. Never deletes; undo() reverses it."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    qdir = Path(root) / ".hasforge-quarantine" / stamp
    qdir.mkdir(parents=True, exist_ok=True)
    moves = []
    for g in groups:
        for f in g["files"]:
            if f == g["keep"]:
                continue
            src = Path(f)
            dest = qdir / src.name
            n = 1
            while dest.exists():
                dest = qdir / f"{src.stem} ({n}){src.suffix}"
                n += 1
            shutil.move(str(src), str(dest))
            moves.append({"from": str(src), "to": str(dest), "size": g["size"]})
    manifest = qdir / "manifest.json"
    manifest.write_text(json.dumps(
        {"created": stamp, "folder": str(root), "moves": moves}, indent=2))
    return manifest, moves


def undo(manifest_path):
    data = json.loads(Path(manifest_path).read_text())
    restored = 0
    for m in data["moves"]:
        src, dest = Path(m["to"]), Path(m["from"])
        if src.exists() and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            restored += 1
    return restored


# ---------------------------------------------------------------- GUI ----
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    BG, PANEL, GOLD, TEXT, MUTED = "#0a0c14", "#141828", "#f0be46", "#ffffff", "#9aa3b8"
    root = tk.Tk()
    root.title("HASFORGE Duplicate Finder")
    root.geometry("980x640")
    root.configure(bg=BG)
    state = {"stats": None, "groups": [], "folder": ""}

    tk.Label(root, text="HASFORGE  DUPLICATE FINDER", bg=BG, fg=GOLD,
             font=("DejaVu Sans", 20, "bold")).pack(anchor="w", padx=24, pady=(18, 2))
    tk.Label(root, text="Find identical files. Reclaim space. Nothing is ever deleted silently.",
             bg=BG, fg=MUTED, font=("DejaVu Sans", 11)).pack(anchor="w", padx=24)

    bar = tk.Frame(root, bg=BG); bar.pack(fill="x", padx=24, pady=16)
    folder_var = tk.StringVar(value="Choose a folder to scan…")
    tk.Entry(bar, textvariable=folder_var, bg=PANEL, fg=TEXT, relief="flat",
             font=("DejaVu Sans", 11)).pack(side="left", fill="x", expand=True, ipady=8)

    stats_var = tk.StringVar(value="Files scanned: –     Duplicate sets: –     Space you can reclaim: –")
    tk.Label(root, textvariable=stats_var, bg=PANEL, fg=TEXT,
             font=("DejaVu Sans", 13, "bold")).pack(fill="x", padx=24, ipady=10)

    tree = ttk.Treeview(root, columns=("copies", "size", "waste", "file"),
                        show="headings", height=14)
    for col, title, w in [("copies", "Copies", 90), ("size", "Each", 120),
                          ("waste", "Wasted", 120), ("file", "File (first copy is kept)", 600)]:
        tree.heading(col, text=title); tree.column(col, width=w)
    tree.pack(fill="both", expand=True, padx=24, pady=14)

    def do_scan():
        folder = filedialog.askdirectory() if not state["folder"] else state["folder"]
        if not folder:
            return
        state["folder"] = folder
        folder_var.set(folder)
        stats, groups = scan(folder)
        state.update(stats=stats, groups=groups)
        stats_var.set(f"Files scanned: {stats['files_scanned']:,}     "
                      f"Duplicate sets: {stats['duplicate_groups']:,}     "
                      f"Space you can reclaim: {human(stats['reclaimable_bytes'])}")
        tree.delete(*tree.get_children())
        for g in groups:
            for f in g["files"]:
                tree.insert("", "end", values=(g["copies"], human(g["size"]),
                            human(g["wasted"]),
                            ("KEEP  " if f == g["keep"] else "extra  ") + f))

    def do_clean():
        if not state["groups"]:
            messagebox.showinfo("Nothing to do", "Scan a folder first.")
            return
        ok = messagebox.askyesno(
            "Confirm",
            f"Move {state['stats']['duplicate_files']} extra copies "
            f"({human(state['stats']['reclaimable_bytes'])}) to quarantine?\n\n"
            "One copy of each file is kept. Nothing is deleted, and you can undo.")
        if not ok:
            return
        manifest, moves = quarantine(state["groups"], state["folder"])
        messagebox.showinfo("Done", f"Moved {len(moves)} files to quarantine.\n"
                                    f"Undo manifest:\n{manifest}")
        state["groups"] = []
        do_scan()

    btns = tk.Frame(root, bg=BG); btns.pack(fill="x", padx=24, pady=(0, 20))
    for label, cmd, bg, fg in [("1  CHOOSE FOLDER & SCAN", do_scan, GOLD, "#111111"),
                               ("2  MOVE EXTRAS TO QUARANTINE", do_clean, PANEL, TEXT)]:
        tk.Button(btns, text=label, command=cmd, bg=bg, fg=fg, relief="flat",
                  font=("DejaVu Sans", 12, "bold"), padx=18, pady=10).pack(side="left", padx=(0, 12))
    root.mainloop()


def main(argv=None):
    ap = argparse.ArgumentParser(description="HASFORGE Duplicate Finder")
    sub = ap.add_subparsers(dest="cmd")
    for name in ("scan", "clean"):
        p = sub.add_parser(name)
        p.add_argument("folder")
        p.add_argument("--min-size", type=int, default=1,
                       help="ignore files smaller than this many bytes")
        p.add_argument("--json", help="also write a JSON report to this path")
    p = sub.add_parser("undo"); p.add_argument("manifest")
    args = ap.parse_args(argv)

    if args.cmd is None:
        run_gui(); return 0
    if args.cmd == "undo":
        print(f"Restored {undo(args.manifest)} files."); return 0

    stats, groups = scan(args.folder, min_size=args.min_size)
    print_report(stats, groups)
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"stats": stats, "groups": groups}, indent=2))
        print(f"JSON report written: {args.json}")
    if args.cmd == "clean":
        if not groups:
            print("No duplicates. Nothing to move."); return 0
        answer = input(f"\nMove {stats['duplicate_files']} extra copies "
                       f"({human(stats['reclaimable_bytes'])}) to quarantine? "
                       "One copy of each is kept, nothing is deleted. "
                       "Type YES to confirm: ")
        if answer.strip() != "YES":
            print("Cancelled. Nothing was moved."); return 0
        manifest, moves = quarantine(groups, stats["folder"])
        print(f"\nMoved {len(moves)} files to quarantine.")
        print(f"Space reclaimed from the folder: {human(stats['reclaimable_bytes'])}")
        print(f"Undo any time:  python {Path(__file__).name} undo \"{manifest}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
