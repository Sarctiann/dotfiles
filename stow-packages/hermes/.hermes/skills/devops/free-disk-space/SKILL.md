---
name: free-disk-space
description:
  Use when the user asks to reclaim disk space or clean caches and build outputs
  — "free space", "clean caches", "delete the targets", "disk is full",
  "limpia", "libera espacio", "borra los targets", "quedó poco disco", or after
  a long build session. Measures before deleting, separates rebuildable caches
  from user data, and asks before anything that needs a re-download or belongs
  to another app.
---

# Free Disk Space

Reclaim space from build outputs and package-manager caches without ever
touching the user's documents.

**Core principle:** measure, propose by tier, confirm, delete, verify. A cache
is disposable; a book, a project or a keychain entry is not. The only action
that is always safe is listing sizes.

## Rules

- **Never delete user data.** Books, `.S2E` projects, EPUBs, capture folders,
  transcripts, `~/Downloads`, `~/Documents`, dotfiles, `~/.ssh`, `~/.config`.
  That includes anything under `~/Documents/s2eProjects` and
  `~/Documents/s2eOutputs`.
- **Never delete a directory something is using.** A running `cargo`, `tauri`,
  `bun`, browser or editor holds locks and half-written files; kill or ask
  first. Check with `pgrep -fl 'cargo|tauri|bun|playwright'` when unsure.
- **Never empty another app's profile.** `~/Library/Caches/zen`,
  `~/Library/Caches/Google`, `~/Library/Caches/Mozilla` hold browser state;
  clearing them logs the user out of sites.
- **`~/.cache/opencode` belongs to the running session.** The skill and plugin
  cache lives there; skip it unless the user names it and the session can be
  restarted.
- **Ask before Tier 3.** Tier 1 needs no warning; Tier 2 costs a re-download;
  everything else is a decision for the user.
- **Report what was freed**, measured, not estimated: `df` before and after,
  plus the size of each deleted path.

## Tiers

| Tier | Meaning                                       | Confirm?                             |
| ---- | --------------------------------------------- | ------------------------------------ |
| 1    | Rebuildable offline, no network needed        | no                                   |
| 2    | Rebuildable, needs a re-download              | yes, one question for the whole tier |
| 3    | Another app's cache, or the running toolchain | yes, item by item                    |

## Inventory on this machine

Sizes are a snapshot; re-measure every run.

| Path                                          | What it is                                          | Rebuild cost              | Tier |
| --------------------------------------------- | --------------------------------------------------- | ------------------------- | ---- |
| `$HOME/.cache/cargo-target`                   | every Rust build artifact (shared, see below)       | full compile, minutes     | 1    |
| `<repo>/target`                               | per-project target when `CARGO_TARGET_DIR` is unset | full compile              | 1    |
| `<repo>/dist`                                 | packaged releases, staged bundles                   | re-run the packager       | 1    |
| `<repo>/.playwright-mcp`                      | screenshots taken by the browser tool               | ignore                    | 1    |
| `$HOME/Library/Developer/Xcode/DerivedData`   | Xcode build products                                | Xcode rebuild             | 1    |
| `$HOME/.cargo/registry/cache`, `.../src`      | downloaded crate sources                            | re-download on next build | 2    |
| `$HOME/.bun/install/cache`                    | bun's package tarballs                              | re-download               | 2    |
| `$HOME/.npm/_cacache`                         | npm's package tarballs                              | re-download               | 2    |
| `<repo>/node_modules`                         | installed JS deps                                   | `bun install` / `npm i`   | 2    |
| `$HOME/Library/Caches/ms-playwright*`         | browser binaries for Playwright                     | re-download               | 2    |
| `$HOME/Library/Caches/node-gyp`               | compiled node headers                               | re-download               | 2    |
| Browser profiles (`zen`, `Google`, `Mozilla`) | sessions, logins                                    | —                         | 3    |
| `$HOME/.cache/opencode`                       | opencode plugin/skill cache                         | restart session           | 3    |

**The Rust target dir is shared.** `~/.cargo/config.toml` sets
`build.target-dir = ~/.cache/cargo-target` for every Rust project on the
machine, so `cargo clean` inside _any_ repository wipes the builds of all of
them. Say so when proposing it: the next `cargo test` or `tauri build` pays a
full recompile, MuPDF included.

## Workflow

### 1. Measure

```bash
df -h /
bash ~/.config/opencode/skills/free-disk-space/scripts/report.sh
```

`report.sh` prints one line per known path (`size<TAB>tier<TAB>path`), then one
subtotal per tier (`t1`, `t2`, `t3`). It only reads: `du -sk` and nothing else.
Add ad-hoc paths with `du -sh` when the user names one.

### 2. Propose

Answer with a table: path, size, tier, and what the next build pays. Group by
tier and ask one question covering Tier 1 + Tier 2; list Tier 3 separately. When
the user already said "todo" or "sin preguntar", skip the question and delete
Tiers 1 and 2, then report.

### 3. Delete

```bash
# Tier 1
rm -rf "$HOME/.cache/cargo-target"
rm -rf target dist .playwright-mcp
rm -rf "$HOME/Library/Developer/Xcode/DerivedData"/*

# Tier 2
rm -rf "$HOME/.cargo/registry/cache" "$HOME/.cargo/registry/src"
rm -rf "$HOME/.bun/install/cache"
npm cache clean --force
rm -rf node_modules && bun install        # or the project's own package manager
rm -rf "$HOME/Library/Caches/ms-playwright"*
```

Prefer `rm -rf <path>` over `cargo clean`: it works when the workspace is
broken, and it names exactly what disappears. Keep `dist/ocr` if the user is
about to build the app — it is a 30 MB download, not a build artifact:

```bash
find dist -mindepth 1 -maxdepth 1 ! -name ocr -exec rm -rf {} +
```

### 4. Verify

```bash
df -h /
```

Report freed space as the difference, plus a one-line list of what was deleted
and what the next build will redo. If a restart is needed (browser binaries, JS
deps), say it in one line.

## Red flags

| Thought                                             | Reality                                                                      |
| --------------------------------------------------- | ---------------------------------------------------------------------------- |
| "I'll delete the whole cache, it's all regenerable" | `dist/ocr` and `dist/release` are not; check before wiping `dist`.           |
| "The user said clean everything"                    | They said disk space. Books, projects and outputs are still theirs.          |
| "Deleting the browser cache frees 2 GB fast"        | And logs them out of every site. Tier 3.                                     |
| "`cargo clean` is the tidy way"                     | Here it wipes the shared target dir of every Rust project; use it knowingly. |
| "No need to re-measure, I know it was 5 GB"         | Report what `df` shows, not what you expected.                               |
| "I'll skip the question, it's obviously cache"      | One question per tier is cheap; rebuilding MuPDF twice is not.               |

## Quick reference

```bash
df -h /                                    # before
du -sh <path>                              # any single path
bash .../scripts/report.sh                 # the known set, sized and tiered
rm -rf <tier 1 path>                       # no confirmation needed
df -h /                                    # after, report the delta
```
