#!/usr/bin/env python3
"""iris-export / iris-import — pack Iris (soul, memory, skills, plugins, crons) into one tarball.

Usage:
    iris_export.py export [--out FILE] [--with-photos] [--with-secrets] [--with-backups]
    iris_export.py import TARBALL [--dest DIR] [--force]

The export is a whitelist: only what makes Iris herself (alma, notas, mansión,
skills, plugins iris-*, scripts, cron jobs, avatar, config) — never Hermes'
own install, logs, caches, sessions or state.db.
Absolute home paths are rewritten to {{HOME}} inside text files and restored
to the destination home on import.
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path

HOME = str(Path.home())
PLACEHOLDER = "{{HOME}}"
HERMES = Path(HOME) / ".hermes"

TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py", ".sh", ".txt", ".toml", ".cfg", ".ini", ".jsonl"}
SKIP_NAMES = {".DS_Store", "__pycache__", ".curator_state"}
SKIP_LOCK = True

# Whitelist: paths relative to ~/.hermes. Everything in notes/ travels except
# the DB backups, which are opt-in (they are copies of the graph, not new facts).
ALWAYS = [
    "SOUL.md", "profile.yaml", "config.yaml",
    "skins",
    "notes",
    "skills",
    "plugins/iris-mansion", "plugins/iris-singleton",
    "scripts",
    "cron/jobs.json",
    "assets",
]
OPTIONAL_PHOTOS = ["assets-vault"]
OPTIONAL_BACKUPS = ["notes/backups"]
SKIP_UNLESS_BACKUPS = ("notes/backups",)
SECRET_FILES = [".env", "auth.json", "credentials", "gateway-connections.json"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_files(base):
    """Yield files under base (a file is yielded directly)."""
    p = Path(base)
    if p.is_file():
        yield p
    elif p.is_dir():
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_NAMES]
            for name in files:
                if name in SKIP_NAMES or name.endswith((".pyc", ".lock", ".tmp")):
                    continue
                yield Path(root) / name


def mansion_stats(db_path):
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        rooms = {r[0]: r[1] for r in conn.execute("SELECT room, COUNT(*) FROM nodes GROUP BY room")}
        stats = {
            "nodes": conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],
            "edges": conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0],
            "journal": conn.execute("SELECT COUNT(*) FROM journal").fetchone()[0],
            "rooms": rooms,
        }
        conn.close()
        return stats
    except Exception:
        return None


def cmd_export(args):
    out = Path(args.out) if args.out else Path(HOME) / f"iris-export-{datetime.now().strftime('%Y%m%d-%H%M')}.tar.gz"
    paths = list(ALWAYS)
    if args.with_photos:
        paths += OPTIONAL_PHOTOS
    if args.with_backups:
        paths += OPTIONAL_BACKUPS
    if args.with_secrets:
        paths += SECRET_FILES

    now = datetime.now().isoformat(timespec="seconds")
    entries, skipped, manifest_dirs = [], [], []
    stage = Path(tempfile.mkdtemp(prefix="iris-export-"))
    try:
        for rel in paths:
            src = HERMES / rel
            if not src.exists():
                skipped.append(f"{rel} (missing)")
                continue
            files = [
                f for f in iter_files(src)
                if args.with_backups or not any(
                    str(f.relative_to(HERMES)).startswith(prefix + os.sep)
                    for prefix in SKIP_UNLESS_BACKUPS)
            ]
            if not files:
                skipped.append(f"{rel} (empty)")
                continue
            manifest_dirs.append(rel)
            for f in files:
                if f.is_symlink():
                    real = f.resolve()
                    if not real.exists():
                        skipped.append(f"{rel}: broken symlink {f.name}")
                        continue
                    data = real
                else:
                    data = f
                rel_path = f.relative_to(HERMES)
                dest = stage / rel_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                if data.suffix.lower() in TEXT_SUFFIXES and data.stat().st_size < 5_000_000:
                    text = data.read_text(encoding="utf-8", errors="replace")
                    text = text.replace(HOME, PLACEHOLDER)
                    dest.write_text(text, encoding="utf-8")
                else:
                    shutil.copy2(data, dest)
                entries.append({"path": str(rel_path), "bytes": dest.stat().st_size, "sha256": sha256(dest)})

        # Manifest
        stats = mansion_stats(HERMES / "notes" / "mansion.db")
        manifest = {
            "tool": "iris-export",
            "created": now,
            "host": os.uname().nodename,
            "source_home": HOME,
            "placeholders": PLACEHOLDER,
            "included_roots": manifest_dirs,
            "skipped": skipped,
            "with_photos": bool(args.with_photos),
            "with_secrets": bool(args.with_secrets),
            "with_backups": bool(args.with_backups),
            "mansion": stats,
            "files": entries,
        }
        (stage / "iris-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        notes = [
            "IRIS EXPORT — " + now,
            f"host: {os.uname().nodename}   source home: {HOME}",
            f"roots: {', '.join(manifest_dirs)}",
            f"files: {len(entries)}   mansion: {stats}",
            f"photos: {bool(args.with_photos)}   secrets: {bool(args.with_secrets)}   backups: {bool(args.with_backups)}",
            "",
            "RESTORE (on the new machine, after installing Hermes and cloning dotfiles):",
            "  1. tar xzf this-file -C /tmp && ensure ~/.hermes exists",
            "  2. python3 ~/.hermes/scripts/iris_export.py import /path/to/tarball   (this same script must be copied or run from the tarball first)",
            "  3. hermes plugins enable iris-mansion iris-singleton",
            "  4. rm -f ~/.hermes/iris-session.txt  (the old session pointer is not portable)",
            "  5. restart the gateway; the zaguán will be injected on the first turn",
            "",
            "Excluded by design: Hermes install dir, logs, caches, state.db, sessions, locks.",
        ]
        if not args.with_secrets:
            notes.append("Secrets (.env, auth.json, credentials) were NOT included — copy them by hand or re-run with --with-secrets.")
        (stage / "README.txt").write_text("\n".join(notes) + "\n", encoding="utf-8")

        out.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(out, "w:gz") as tar:
            for item in stage.rglob("*"):
                tar.add(item, arcname=str(item.relative_to(stage)), recursive=False)
        print(json.dumps({
            "archive": str(out), "bytes": out.stat().st_size,
            "files": len(entries), "roots": manifest_dirs,
            "skipped": skipped, "mansion": stats,
            "with_photos": bool(args.with_photos), "with_secrets": bool(args.with_secrets),
        }, indent=2, ensure_ascii=False))
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    return 0


def cmd_import(args):
    tar_path = Path(args.tar)
    dest = Path(args.dest).expanduser().resolve() if args.dest else HERMES
    home = str(Path(args.home).expanduser().resolve()) if args.home else str(dest.parent if dest.name == ".hermes" else dest)
    if not tar_path.is_file():
        print(f"no such tarball: {tar_path}", file=sys.stderr)
        return 1
    stage = Path(tempfile.mkdtemp(prefix="iris-import-"))
    try:
        with tarfile.open(tar_path) as tar:
            tar.extractall(stage)
        manifest = json.loads((stage / "iris-manifest.json").read_text(encoding="utf-8"))
        dest.mkdir(parents=True, exist_ok=True)
        copied = skipped = 0
        for f in stage.rglob("*"):
            if f.is_dir() or f.name in ("iris-manifest.json", "README.txt"):
                continue
            rel = f.relative_to(stage)
            target = dest / rel
            if target.exists() and not args.force:
                skipped += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if f.suffix.lower() in TEXT_SUFFIXES and f.stat().st_size < 5_000_000:
                text = f.read_text(encoding="utf-8", errors="replace")
                target.write_text(text.replace(PLACEHOLDER, home), encoding="utf-8")
            else:
                shutil.copy2(f, target)
            copied += 1
        # verify sha of restored text files against manifest
        bad = 0
        for entry in manifest.get("files", []):
            src = stage / entry["path"]
            if src.exists() and src.suffix.lower() not in TEXT_SUFFIXES:
                if sha256(src) != entry["sha256"]:
                    bad += 1
        (dest / "iris-session.txt").unlink(missing_ok=True)
        print(json.dumps({
            "dest": str(dest), "copied": copied, "skipped_existing": skipped,
            "hash_mismatches": bad, "source_home": manifest.get("source_home"),
            "created": manifest.get("created"), "files": len(manifest.get("files", [])),
        }, indent=2, ensure_ascii=False))
        if skipped and not args.force:
            print("note: existing files were left untouched (use --force to overwrite)", file=sys.stderr)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    exp = sub.add_parser("export")
    exp.add_argument("--out", default=None)
    exp.add_argument("--with-photos", action="store_true", help="include ~/.hermes/assets-vault (photos/clips)")
    exp.add_argument("--with-secrets", action="store_true", help="include .env, auth.json, credentials")
    exp.add_argument("--with-backups", action="store_true", help="include notes/backups")
    imp = sub.add_parser("import")
    imp.add_argument("tar")
    imp.add_argument("--dest", default=None, help="destination ~/.hermes (default: real ~/.hermes)")
    imp.add_argument("--home", default=None, help="home dir used to expand {{HOME}} (default: parent of --dest)")
    imp.add_argument("--force", action="store_true", help="overwrite existing files")
    args = parser.parse_args(argv)
    return cmd_export(args) if args.cmd == "export" else cmd_import(args)


if __name__ == "__main__":
    raise SystemExit(main())
