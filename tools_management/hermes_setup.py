"""Hermes Agent configuration step.

Hermes Agent installs itself under ~/.hermes/ (a ~6 GB checkout) and is not
tracked by dotfiles.  Only the portable identity/configuration is reproduced
here:

- Skills are local-only (``~/.hermes/skills/``): they are learned and edited on
  this machine, never tracked in dotfiles and never stowed (excluded via
  ``.stowignore``).
- ``~/.hermes/SOUL.md``, ``profile.yaml``, ``skins/iris.yaml``, ``assets/``,
  ``scripts/`` and ``config.yaml`` are read-only identity/configuration, so
  they are symlinked by GNU Stow from ``stow-packages/hermes/.hermes/`` (same
  pattern as the other stow packages).  The tracked copy of ``config.yaml`` is
  the single source of truth.
- If ``~/.hermes/config.yaml`` already exists as a regular file, ``stow.py``
  backs it up to ``~/.local/share/dotfiles/backups/hermes/`` and replaces it
  with the Stow symlink.
- Secrets and state (``.env``, ``auth.json``, ``state.db``, sessions, logs,
  caches) are never tracked and never touched.

This module only verifies the Stow symlink and clears legacy manifest entries
from when ``config.yaml`` was copied instead of symlinked.
"""

from pathlib import Path

import manifest as mf
from core import STOW_DIR

HERMES_HOME = Path.home() / ".hermes"
CONFIG_REL = Path(".hermes/config.yaml")
CONFIG_SOURCE = STOW_DIR / "hermes" / CONFIG_REL
CONFIG_TARGET = Path.home() / CONFIG_REL


def hermes_enabled(config: dict) -> bool:
    """Whether the optional Hermes setup is enabled in config.json."""
    return bool(config.get("hermes", {}).get("enabled", False))


def _prerequisites_ok(config: dict) -> bool:
    if not hermes_enabled(config):
        print("🛰  Hermes: skipped (hermes.enabled is false)")
        return False
    if not HERMES_HOME.is_dir():
        print("🛰  Hermes: skipped (~/.hermes not found; install Hermes Agent first)")
        return False
    if not CONFIG_SOURCE.is_file():
        print(f"   ⚠  Hermes config source not found: {CONFIG_SOURCE}")
        return False
    return True


def _is_linked() -> bool:
    return (
        CONFIG_TARGET.is_symlink()
        and CONFIG_TARGET.resolve() == CONFIG_SOURCE.resolve()
    )


def _clear_legacy_manifest() -> None:
    """Drop manifest entries from the old config-copy implementation."""
    manifest = mf.load()
    section = manifest.setdefault("hermes", {})
    applied = list(section.get("applied", []))
    backups = dict(section.get("backups", {}))
    rel_key = CONFIG_REL.as_posix()
    changed = False
    if rel_key in applied:
        applied.remove(rel_key)
        changed = True
    if rel_key in backups:
        backups.pop(rel_key)
        changed = True
    if changed:
        section["applied"] = applied
        section["backups"] = backups
        mf.save(manifest)


def _check(config: dict) -> None:
    if not _prerequisites_ok(config):
        return
    print(f"   {'✅' if _is_linked() else '⬜'} ~/.hermes/config.yaml (stow symlink)")


def _install_config(config: dict) -> None:
    if not _prerequisites_ok(config):
        return

    _clear_legacy_manifest()
    if _is_linked():
        print("   ✓ ~/.hermes/config.yaml is stow-symlinked")
        return
    if CONFIG_TARGET.is_dir() and not CONFIG_TARGET.is_symlink():
        print("   ⚠  ~/.hermes/config.yaml is a directory — skipping")
        return
    print("   ⚠  ~/.hermes/config.yaml is not stow-symlinked; run the Stow step")


def _uninstall_hermes(_: dict) -> None:
    manifest = mf.saved_version()
    if not manifest:
        print("⚠️  No manifest found. Nothing to uninstall.")
        return

    section = manifest.get("hermes") or {}
    rel_key = CONFIG_REL.as_posix()
    applied = list(section.get("applied", []))
    backups = dict(section.get("backups", {}))
    if rel_key not in applied and rel_key not in backups:
        print("   (nothing to uninstall for Hermes)")
        return

    manifest["hermes"] = {"applied": [], "backups": {}}
    mf.save(manifest)
    print("   (cleared legacy Hermes config entries; stow restores the backup)")


def run_hermes_setup(config: dict, mode: str = "install") -> None:
    if mode == "check":
        _check(config)
        return
    if mode == "uninstall":
        _uninstall_hermes(config)
        return
    _install_config(config)
