"""Hermes Agent configuration step.

Hermes Agent installs itself under ~/.hermes/ (a ~6 GB checkout) and is not
tracked by dotfiles.  Only the portable identity/configuration is reproduced
here:

- Skills are local-only (``~/.hermes/skills/``): they are learned and edited on
  this machine, never tracked in dotfiles and never stowed (excluded via
  ``.stowignore``).
- ``~/.hermes/SOUL.md``, ``profile.yaml``, ``skins/iris.yaml``, ``assets/`` and
  ``scripts/`` are read-only identity/configuration, so they are symlinked by
  GNU Stow from ``stow-packages/hermes/.hermes/`` (same pattern as the other
  stow packages).
- ``~/.hermes/config.yaml`` is intentionally excluded from Stow via
  ``.stowignore`` because Hermes rewrites it at runtime; this module applies a
  regular copy from ``stow-packages/hermes/.hermes/config.yaml`` instead, so
  Hermes never writes into the repo.
- Secrets and state (``.env``, ``auth.json``, ``state.db``, sessions, logs,
  caches) are never tracked and never touched.

Policy for existing files: if ``~/.hermes/config.yaml`` already exists with
different content, it is copied to ``~/.local/share/dotfiles/backups/hermes/``
(the same backup directory used by ``stow.py``), recorded in the manifest, and
replaced by the curated copy.  Identical files are left untouched.  On
uninstall the recorded backup is restored, or the applied file is removed when
there was no predecessor.
"""

import shutil
from pathlib import Path

import manifest as mf
from core import STOW_DIR
from stow import BACKUP_DIR

HERMES_HOME = Path.home() / ".hermes"
CONFIG_REL = Path(".hermes/config.yaml")
CONFIG_SOURCE = STOW_DIR / "hermes" / CONFIG_REL
CONFIG_TARGET = Path.home() / CONFIG_REL
HERMES_BACKUP_DIR = BACKUP_DIR / "hermes"
CONFIG_BACKUP = HERMES_BACKUP_DIR / CONFIG_REL


def hermes_enabled(config: dict) -> bool:
    """Whether the optional Hermes setup is enabled in config.json."""
    return bool(config.get("hermes", {}).get("enabled", False))


def _manifest_section(manifest: dict) -> dict:
    section = manifest.setdefault("hermes", {})
    section.setdefault("applied", [])
    section.setdefault("backups", {})
    return section


def _check(config: dict) -> None:
    if not hermes_enabled(config):
        print("🛰  Hermes: skipped (hermes.enabled is false)")
        return
    if not HERMES_HOME.is_dir():
        print("🛰  Hermes: skipped (~/.hermes not found; install Hermes Agent first)")
        return
    if not CONFIG_SOURCE.is_file():
        print(f"   ⚠  Hermes config source not found: {CONFIG_SOURCE}")
        return
    up_to_date = (
        CONFIG_TARGET.is_file()
        and not CONFIG_TARGET.is_symlink()
        and CONFIG_TARGET.read_bytes() == CONFIG_SOURCE.read_bytes()
    )
    print(f"   {'✅' if up_to_date else '⬜'} ~/.hermes/config.yaml")


def _install_config(config: dict) -> None:
    if not hermes_enabled(config):
        print("🛰  Hermes: skipped (hermes.enabled is false)")
        return
    if not HERMES_HOME.is_dir():
        print("🛰  Hermes: skipped (~/.hermes not found; install Hermes Agent first)")
        return
    if not CONFIG_SOURCE.is_file():
        print(f"   ⚠  Hermes config source not found: {CONFIG_SOURCE}")
        return

    manifest = mf.load()
    section = _manifest_section(manifest)
    rel_key = CONFIG_REL.as_posix()
    source_bytes = CONFIG_SOURCE.read_bytes()

    if CONFIG_TARGET.is_symlink() or CONFIG_TARGET.exists():
        if (
            CONFIG_TARGET.is_file()
            and not CONFIG_TARGET.is_symlink()
            and CONFIG_TARGET.read_bytes() == source_bytes
        ):
            print("   ✓ ~/.hermes/config.yaml already up to date")
            return
        if CONFIG_TARGET.is_dir() and not CONFIG_TARGET.is_symlink():
            print("   ⚠  ~/.hermes/config.yaml is a directory — skipping")
            return
        if CONFIG_TARGET.exists():
            CONFIG_BACKUP.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(CONFIG_TARGET, CONFIG_BACKUP)
            section["backups"][rel_key] = str(CONFIG_BACKUP)
            print("   (backed up ~/.hermes/config.yaml)")
        CONFIG_TARGET.unlink()

    CONFIG_TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CONFIG_SOURCE, CONFIG_TARGET)
    if rel_key not in section["applied"]:
        section["applied"].append(rel_key)
    mf.save(manifest)
    print("   ✓ applied ~/.hermes/config.yaml")


def _uninstall_hermes(_: dict) -> None:
    manifest = mf.saved_version()
    if not manifest:
        print("⚠️  No manifest found. Nothing to uninstall.")
        return

    section = manifest.get("hermes") or {}
    applied = list(section.get("applied", []))
    backups = dict(section.get("backups", {}))
    rel_paths = sorted(set(applied) | set(backups))
    if not rel_paths:
        print("   (nothing to uninstall for Hermes)")
        return

    print("🗑  Restoring Hermes config...")
    for rel in rel_paths:
        target = Path.home() / rel
        backup = Path(backups[rel]) if rel in backups else None
        if backup and backup.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.is_symlink() or target.is_file():
                target.unlink()
            shutil.copy2(backup, target)
            backup.unlink()
            print(f"   (restored {rel})")
        elif target.is_symlink() or target.is_file():
            target.unlink()
            print(f"   (removed ~/{rel})")
        else:
            print(f"   (nothing to remove for {rel})")

    for directory in (CONFIG_BACKUP.parent, HERMES_BACKUP_DIR):
        try:
            directory.rmdir()
        except OSError:
            pass

    manifest["hermes"] = {"applied": [], "backups": {}}
    mf.save(manifest)


def run_hermes_setup(config: dict, mode: str = "install") -> None:
    if mode == "check":
        _check(config)
        return
    if mode == "uninstall":
        _uninstall_hermes(config)
        return
    _install_config(config)
