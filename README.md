# dotfiles

Configuration files managed with [GNU Stow](https://www.gnu.org/software/stow/).

## Quick start

```bash
git clone <repo-url> ~/dotfiles
cd ~/dotfiles
./install.sh
```

- Edit `config.json` (machine-local, created from `config.sample.json` on first run) to toggle steps or change terminal
- Use `./install.sh -i` to confirm each step interactively
- Use `./install.sh --just lazyvim` for a minimal install (only what lazyvim needs)

## Usage

### Install

```bash
./install.sh [options]
```

| Argument               | Description                                                                         |
| ---------------------- | ----------------------------------------------------------------------------------- |
| `-i`, `--interactive`  | Confirm each step before running                                                    |
| `--check`              | Validate config and show plan without making changes                                |
| `--just PKG [PKG ...]` | Only stow specified packages + dependencies + base. Skips unrelated pipeline steps. |

Examples:

```bash
# Full install (default)
./install.sh

# Confirm each step
./install.sh -i

# Minimal: only stow lazyvim + its deps (opencode, fonts, runtimes)
./install.sh --just lazyvim

# Single terminal package
./install.sh --just ghostty

# Dry-run check (validate config, no changes)
./install.sh --check
```

### Uninstall

```bash
./uninstall.sh [options]
```

| Argument               | Description                                            |
| ---------------------- | ------------------------------------------------------ |
| `-f`, `--force`        | Skip confirmation prompt                               |
| `-i`, `--interactive`  | Confirm each step before running                       |
| `--just PKG [PKG ...]` | Only unstow specified packages + restore their backups |

Example:

```bash
./uninstall.sh -f
```

## Prerequisites

<details>
<summary><b>macOS</b></summary>

| Component                   | Notes                                              |
| --------------------------- | -------------------------------------------------- |
| macOS 14+ (Sonoma)          | Recommended, but 13+ should work                   |
| Xcode Command Line Tools    | Installed automatically if missing by `install.sh` |
| [Homebrew](https://brew.sh) | Installed automatically if missing by `install.sh` |

The script (`1_setup.sh`) handles everything: Xcode CLT → Homebrew → `python@3 curl unzip stow`.

No manual steps needed — just clone and run.

</details>

<details>
<summary><b>Linux (apt / pacman / dnf)</b></summary>

| Component        | Notes                                              |
| ---------------- | -------------------------------------------------- |
| `git`            | To clone the repo (usually pre-installed)          |
| `curl` or `wget` | For downloading release assets                     |
| `sudo`           | Required for `apt`/`pacman`/`dnf` during bootstrap |

Everything else (`python3 curl unzip stow`) is installed automatically by `install.sh` via your distro's package manager.

> Distros tested: Ubuntu 24.04 (apt), Arch (pacman), Fedora (dnf). Others may work but are untested.

</details>

<details>
<summary><b>Windows (WSL2)</b></summary>

Since `install.sh` is a bash script, it needs a Linux environment. The supported path is **WSL2 + Ubuntu 24.04 + Windows Terminal**.

### Automated setup

Copy-paste the entire block below into **PowerShell as Administrator**. It handles all Windows prerequisites and prints the final commands to clone and install inside WSL.

```powershell
#Requires -RunAsAdministrator

$ErrorActionPreference = "Stop"

Write-Host "=== Setting up WSL2 + Windows Terminal for dotfiles ===" -ForegroundColor Cyan
Write-Host "(Safe to re-run — completed steps are skipped)" -ForegroundColor Gray
Write-Host ""

# --- 1. Enable WSL + VM features ---
Write-Host "[1/4] Enabling Windows Subsystem for Linux..." -ForegroundColor Yellow
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# --- 2. Check if restart is needed (dism returns 3010) ---
Write-Host "[2/4] Checking if restart is required..." -ForegroundColor Yellow
if ($LASTEXITCODE -eq 3010 -or (Test-Path "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\PendingFileRenameOperations")) {
    Write-Host "  -> Restart required. Reboot now, then re-run this script." -ForegroundColor Red
    Write-Host "     Already completed steps will be skipped automatically." -ForegroundColor Yellow
    pause
    exit
}

# --- 3. Install Ubuntu 24.04 ---
$ubuntuInstalled = wsl -l -v 2>$null | Select-String -Pattern "Ubuntu-24.04" -Quiet
if (-not $ubuntuInstalled) {
    Write-Host "[3/4] Setting WSL2 as default and installing Ubuntu 24.04..." -ForegroundColor Yellow
    wsl --set-default-version 2
    wsl --install -d Ubuntu-24.04

    Write-Host ""
    Write-Host "=== Ubuntu was installed. It will launch automatically to finish setup. ===" -ForegroundColor Cyan
    Write-Host "Create your Linux user/password when prompted, then close the Ubuntu window." -ForegroundColor Yellow
    pause
}
else {
    Write-Host "[3/4] Ubuntu 24.04 already installed — skipping." -ForegroundColor Green
}

# --- 4. Install Windows Terminal ---
if (-not (Get-Command wt.exe -ErrorAction SilentlyContinue)) {
    Write-Host "[4/4] Installing Windows Terminal..." -ForegroundColor Yellow
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install --id Microsoft.WindowsTerminal --accept-source-agreements
    } else {
        Write-Host "  -> winget not found. Install from: https://apps.microsoft.com/detail/9n0dx20hk701" -ForegroundColor Yellow
    }
}
else {
    Write-Host "[4/4] Windows Terminal already installed — skipping." -ForegroundColor Green
}

Write-Host ""
Write-Host "=== All done! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Now open Windows Terminal, select 'Ubuntu-24.04' from the tab dropdown, and run:" -ForegroundColor Cyan
Write-Host ""
Write-Host '  git clone https://github.com/Sarctiann/dotfiles.git ~/dotfiles' -ForegroundColor White
Write-Host '  cd ~/dotfiles' -ForegroundColor White
Write-Host '  ./install.sh' -ForegroundColor White
Write-Host ""
```

> If you prefer to do it manually instead, each step is detailed below.

### Manual steps

#### 1. Enable WSL2

```powershell
# Enable WSL feature (if `wsl` command is not found)
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
# Restart, then:
wsl --set-default-version 2
wsl --install -d Ubuntu-24.04
```

#### 2. Install Windows Terminal

```powershell
winget install --id Microsoft.WindowsTerminal --accept-source-agreements
```

#### 3. Clone and install (inside WSL)

```bash
wsl -d Ubuntu-24.04
git clone <repo-url> ~/dotfiles
cd ~/dotfiles
./install.sh
```

The installer detects WSL, uses `apt` for bootstrap packages, and sets up Windows Terminal config via `post_install.py`.

</details>

> **GitHub API rate limit**: The installer hits the GitHub API ~15 times for release assets.
> Set `GITHUB_PERSONAL_ACCESS_TOKEN` in your environment to raise the limit from 60/h to 5000/h:
>
> ```bash
> export GITHUB_PERSONAL_ACCESS_TOKEN=$(gh auth token)   # if gh is authenticated
> ```
>
> Falls back to `GITHUB_TOKEN` or `GH_TOKEN` for compatibility.

## Stack

```
┌─────────────────────────────────────────┐
│  Terminal: Ghostty (macOS/Linux)        │
│            Windows Terminal (WSL)       │
├─────────────────────────────────────────┤
│  Multiplexer: tmux + TPM                │
├─────────────────────────────────────────┤
│  Shell: zsh + custom plugins            │
├─────────────────────────────────────────┤
│  Editor: Neovim + LazyVim               │
│  (LSPs, formatters via Mason)           │
├─────────────────────────────────────────┤
│  Tools: ripgrep, fd, bat, fzf,          │
│  lazygit, lazydocker, lazysql,          │
│  yazi, gh, uv, bun, rust, nvm,          │
│  auggie, gemini-cli                     │
├─────────────────────────────────────────┤
│  AI: OpenCode + custom agents,          │
│  Augment (auggie) user-level +          │
│    work-profile (neovim-deployed),      │
│  Gemini CLI (stow-managed),             │
│  Hermes Agent / Iris (curated config),  │
│  Neovim MCP integration across clients  │
└─────────────────────────────────────────┘
```

## Terminal strategy

| OS          | Terminal         | Config flag                       |
| ----------- | ---------------- | --------------------------------- |
| macOS/Linux | Ghostty          | `stow.ghostty_or_windowsTerminal` |
| WSL         | Windows Terminal | `stow.ghostty_or_windowsTerminal` |
| macOS/Linux | Alacritty        | `stow.alacritty`                  |
| macOS/Linux | Wezterm          | `stow.wezterm`                    |

Multiple terminals can be enabled at once. The terminal font is set via `terminal_font` (default: `CodeNewRoman`), which also drives the Nerd Font installation. The full font name is assembled during install: `{base} Nerd Font Propo` for most terminals, `{base} Nerd Font` for Ghostty.

Shell (zsh), editor (lazyvim), multiplexer (tmux), and Git are shared across all three.

## Structure

```
dotfiles/
├── install.sh              ← entry point (delegates to tools_management/1_setup.sh)
├── uninstall.sh            ← entry point (delegates to tools_management/1_uninstall.sh)
├── stow-packages/          ← stow packages (one per program)
│   ├── lazyvim/            ← LazyVim config + plugins + opencode-neovim integration
│   ├── zsh/                ← .zshrc, aliases, env
│   ├── tmux/               ← .tmux.conf + TPM
│   ├── ghostty/            ← Ghostty config + GLSL shaders
│   ├── alacritty/          ← Alacritty config
│   ├── wezterm/            ← Wezterm config
│   ├── windows-terminal/   ← Windows Terminal settings.json (WSL)
│   ├── opencode/           ← OpenCode config (agents, skills, themes, quota, notifier)
│   ├── augment/            ← Augment user-level config (AGENTS.md, skills)
│   ├── gemini/             ← Gemini CLI config (policies, custom-skills)
│   ├── hermes/             ← Hermes Agent curated config, SOUL, iris skin, assets, scripts
│   ├── bat/                ← bat theme (.config/bat/config)
│   ├── lazygit/            ← lazygit config with tokyonight theme
│   ├── lazydocker/         ← lazydocker config with tokyonight theme
│   ├── yazi/               ← Yazi config (preview, tasks)
│   ├── local-bin/          ← local scripts (includes sync_git_config.py)
│   ├── mojo/               ← Mojo + Pixi config
│   └── ...
├── wsl-bin/                ← WSL-only scripts, linked to ~/.local/bin by post-install
├── testing/                ← container-based test suite
│   ├── test_pipeline.py   ← CLI orchestrator (linux/wsl/mac)
│   ├── test_containers/    ← Dockerfiles + pipeline script
│   └── TESTING.md          ← testing documentation
├── tools_management/       ← two-stage bootstrap + uninstall
│   ├── 1_setup.sh          ← Stage 1: bash bootstrap (python3 + base pkgs)
│   ├── 1_uninstall.sh      ← Stage 1: bash bootstrap (python3)
│   ├── 2_management.py     ← Stage 2: Python orchestrator (install/uninstall)
│   ├── config.sample.json  ← tracked defaults (optional runtimes like ruby off)
│   ├── config.json         ← your machine-local copy (gitignored)
│   ├── config.py           ← config loader
│   ├── core.py             ← OS/arch/WSL detection + utilities
│   ├── system_packages.py  ← Homebrew/apt/pacman/dnf
│   ├── gh_releases.py      ← GitHub release binary installer
│   ├── fonts.py            ← Nerd Font installer
│   ├── stow.py             ← symlink management
│   ├── hermes_setup.py     ← applies curated Hermes config (never symlinked)
│   ├── manifest.py         ← tracks installed vs pre-existing for safe uninstall
│   ├── cli_tools.py        ← CLI tools aggregator
│   ├── npm_packages.py     ← npm global packages (auggie, gemini-cli)
│   ├── runtimes.py         ← nvm/bun/rust/opencode/uv
│   ├── post_install.py     ← TPM, Windows Terminal, font overrides
│   └── verify.py           ← post-install verification
└── README.md
```

## How it works

The install runs in two stages:

**Stage 1** (`tools_management/1_setup.sh`) — minimal bash bootstrap:

1. **macOS**: Xcode Command Line Tools → Homebrew → `brew install python@3 curl unzip stow`
2. **Linux/WSL**: ensures `python3 curl unzip stow` via apt/pacman/dnf

Stage 1 handles the absolute minimum to get Python running. `stow`, `curl`, and `unzip` are installed here and not duplicated in Stage 2. 3. Hands off to Stage 2

**Stage 2** (`tools_management/2_management.py`) — Python orchestrator:

1.  **System packages** — brew/apt/pacman packages (tmux, git)
2.  **CLI tools** — neovim, ripgrep, fd, bat, lazygit, lazydocker, lazysql, gh, fzf, yazi
3.  **Fonts** — installs the Nerd Font specified by `terminal_font` in `config.json`
4.  **Stow** — creates symlinks for all stow packages
5.  **Hermes** — copies the curated Hermes config into `~/.hermes/` when Hermes is installed and `hermes.enabled` is true
6.  **Git config** — prompts for identity vars, generates `~/.gitconfig` via `sync_git_config.py`
7.  **Runtimes** — nvm + Node LTS, Bun, Rust (rustup), OpenCode, uv
8.  **NPM packages** — auggie, gemini-cli (via bun, fallback npm)
9.  **Post-install** — TPM, Windows Terminal sync (WSL), WSL-only scripts from `wsl-bin/`, terminal font overrides
10. **Verify** — checks essential commands are in PATH

`config.json` is gitignored so each machine keeps its own choices; `config.sample.json` is the tracked template. If `config.json` is missing, the installer warns and asks before creating it from the sample (without a terminal it warns and continues). New options added to the sample are not merged into an existing `config.json`: copy them over by hand.

All steps can be toggled on/off via `config.json`. Run with `-i` for interactive mode (confirms each step before proceeding). Use `--just PKG` to run only the steps needed by one or more stow packages (skips unrelated phases).

## Stow Packages

The core of this project. Each folder under `stow-packages/` mirrors part of `$HOME`:

```
stow-packages/lazyvim/.config/nvim/init.lua  →  $HOME/.config/nvim/init.lua
stow-packages/zsh/.zshrc                  →  $HOME/.zshrc
```

When `stow` runs, it creates symlinks from `$HOME` into the repo. Removing the symlink later is safe — the repo is the source of truth.

### Dependency resolution

Packages can declare dependencies in `config.json → stow.deps`. When you use `--just PKG`, the system computes a transitive closure:

```
--just ghostty → ghostty + tmux + zsh + lazyvim + opencode + mojo + local-bin
```

The resolver handles circular deps (lazyvim ↔ opencode) gracefully.

### Terminal selection

Configure which terminals to stow via boolean flags in `config.json → stow`:

| Flag                         | true (default) →                                |
| ---------------------------- | ----------------------------------------------- |
| `ghostty_or_windowsTerminal` | ghostty (Linux/macOS) or Windows Terminal (WSL) |
| `alacritty`                  | stow alacritty                                  |
| `wezterm`                    | stow wezterm                                    |

Multiple terminals can be active at once. The terminal font (`terminal_font` at the top level of `config.json`, e.g. `CodeNewRoman`) is written to local override files during post-install (ghostty: `local_config` → `~/.config/ghostty/local_config`, alacritty: `local.toml`, wezterm: `local.lua`, Windows Terminal: patched during copy). The full font name is assembled as `{base} Nerd Font Propo` for most terminals, `{base} Nerd Font` for Ghostty. On macOS, Ghostty's background blur intensity is set from `ghostty_background_blur` (a regular blur, not the macOS glass effect, which changes appearance when the window loses focus).

Ghostty uses a two-file config split: `config` (tracked in git) holds all shared settings, while `local_config` (gitignored, created by installer) holds machine-specific overrides. The `config-file` directive in `config` loads `local_config` after all shared settings, so overrides take precedence.

### Base packages

`stow.base` (default: `["local-bin"]`) always gets stowed regardless of `--just`.

### Base steps (always run)

Regardless of `--just`, these steps always execute:

- **System packages** — tmux, git
- **Fonts** — Nerd Font from `terminal_font`
- **Stow** — symlink creation

### Conditional steps (skipped if not needed)

| Pipeline step | Needed by                                           |
| ------------- | --------------------------------------------------- |
| CLI tools     | lazyvim, bat                                        |
| Hermes        | hermes                                              |
| NPM packages  | lazyvim, zsh                                        |
| Runtimes      | lazyvim, opencode, zsh                              |
| Post-install  | tmux, ghostty, alacritty, wezterm, windows-terminal |

### Backup and restore

Before stow overwrites an existing file, `stow.py` copies it to `~/.local/share/dotfiles/backups/`. On uninstall, backups are restored and symlinks removed.

### Stowignore

`.stowignore` contains glob patterns for files stow should never touch:

```
**/.gitkeep
.DS_Store
**/.playwright-mcp
.config/ghostty/local_config     # gitignored, created by installer
```

## Adding a new stow package

1. Create a directory: `stow-packages/my-app/.config/my-app/config`
2. Add files with paths relative to `$HOME`
3. If it needs other packages, add deps to `config.json → stow.deps`:

   ```json
   "my-app": ["lazyvim"]
   ```

4. If it needs specific pipeline steps (CLI tools, runtimes, etc.), update `should_skip_step()` in `2_management.py`
5. Run `./install.sh` — the new package is auto-discovered

## Manual stow commands

```bash
# Stow a single package (create symlinks)
stow -R -t $HOME lazyvim

# Remove symlinks for a package
stow -D -t $HOME lazyvim
```

## Uninstall

```bash
./uninstall.sh              # removes symlinks, restores backups, removes tools
./uninstall.sh -f           # skip confirmation prompt
./uninstall.sh -i           # confirm before each step
```

What gets removed:

- **Stow symlinks** — deleted, original files restored from backup
- **CLI tools** — only those installed by the script (not pre-existing ones)
- **NPM packages** — auggie, gemini-cli (only if not pre-existing)
- **Runtimes** — nvm, Bun, Rust, OpenCode, uv (only if not pre-existing)
- **Fonts** — Nerd Font files (derived from `terminal_font`)
- **Post-install** — TPM, Windows Terminal symlink, `wsl-bin/` script links (WSL)

System packages (stow, tmux, git via brew/apt) are **not** removed.

## Testing

The install/uninstall pipeline is tested inside Docker containers for Linux and WSL,
plus a read-only check for macOS.

```bash
# Test all platforms (parallel Docker + local mac)
./testing/test_pipeline.py

# Test a single platform
./testing/test_pipeline.py linux
./testing/test_pipeline.py wsl
./testing/test_pipeline.py mac

# Dry-run check directly (no containers needed)
./install.sh --check
```

See [`testing/TESTING.md`](testing/TESTING.md) for details.

## Neovim (LazyVim)

- Distribution: [LazyVim](https://www.lazyvim.org/)
- Completion: blink.cmp with emoji support
- Picker: snacks.nvim (dashboard, files, grep)
- AI integration: OpenCode CLI + custom Neovim utils (server management, tunnel, session browser)
- Plugin extras: copilot, formatting (black, prettier), language support (Python, Rust, TypeScript, Zig, Docker, SQL, TOML, YAML, Markdown, Tailwind, Mojo, V)
- Custom plugins: cli-integration.nvim, cursor-agent.nvim, blamer.nvim

### Ruby (optional, per machine)

Ruby is off the shared config: `lazyvim.json` does not enable it. Set `"ruby": { "enabled": true }` in `config.json` and the installer will:

- install [mise](https://mise.jdx.dev) (`~/.local/bin/mise`) and the Ruby from `ruby.version`, with the gems in `ruby.gems` (`~/.default-gems`, so every Ruby version mise installs gets them) and the build libraries in `ruby.system_packages`;
- generate `lua/extras-local/ruby.lua` in the lazyvim package (gitignored). `config/lazy.lua` imports that directory only if it exists, so other machines are unaffected. It enables the `lang.ruby` extra with tools resolved from `PATH` (mise) instead of Mason, and formats on save with the project's own RuboCop (through ruby-lsp) when its `Gemfile.lock` includes it, falling back to the RuboCop on `PATH` (mise) otherwise.

Per-directory Ruby switching comes from `mise activate zsh` in `.zshrc`, which reads `.ruby-version`, `.tool-versions` and `mise.toml`. Set `"enabled": false` and re-run to stop managing it; `uninstall` removes mise and the generated file (`~/.default-gems` is kept).

## Git

`~/.gitconfig` is **generated** from environment variables by
[`sync_git_config.py`](stow-packages/local-bin/.local/bin/sync_git_config.py),
which is called automatically during `install.sh` (the "Git config" step).

Define these in `~/.config/zsh/.credentials` (see [Credentials docs](stow-packages/zsh/.config/zsh/README.md)):

| Variable            | Purpose                                |
| ------------------- | -------------------------------------- |
| `GIT_NAME`          | Personal `[user] name`                 |
| `GIT_EMAIL`         | Personal `[user] email`                |
| `COMPANY_GIT_NAME`  | Work identity (for `includeIf`)        |
| `COMPANY_GIT_EMAIL` | Work email (for `includeIf`)           |
| `COMPANY_DIR`       | Path under which work identity applies |

To regenerate manually:

```bash
source ~/.config/zsh/.credentials
sync_git_config.py
```

## Tmux

- `tmux-help` — show keymaps in shell (runs `bat` on help file)
- `prefix + H` — show keymaps in a new tmux window
- Keymaps auto-display on new session creation

### Bindings

| Keys              | Action                      |
| ----------------- | --------------------------- |
| `Ctrl+Alt+w`      | Create window               |
| `Alt+w`           | Kill window / session       |
| `Alt+,` / `Alt+.` | Previous / next window      |
| `Alt+1..9`        | Select window 1-9           |
| `Ctrl+Alt+s`      | Create session              |
| `Alt+s`           | Kill current session        |
| `Ctrl+Alt+r`      | Rename session              |
| `Alt+Shift+←/→`   | Previous / next session     |
| `Ctrl+b Ctrl+s`   | Save session (resurrect)    |
| `Ctrl+b Ctrl+r`   | Restore session (resurrect) |

## WSL scripts

Scripts in `wsl-bin/` only make sense under WSL, so they are not part of the `local-bin` stow package:
post-install links them into `~/.local/bin` only when it detects WSL (and uninstall removes those links).

`wsl-fix-net` restores WSL's internet access when `wsl-vpnkit` breaks and leaves
`eth0` without a default route (`Network is unreachable`). It stops `wsl-vpnkit`,
adds a default route through the Windows host (the first IP of `eth0`'s subnet)
and checks ping, DNS and HTTPS. It re-runs itself with `sudo`; `--disable-vpnkit`
also stops the service from starting with WSL, and `--iface` picks another interface.

`wsl-reclaim-mem` frees memory inside the WSL VM so `autoMemoryReclaim` can hand it back to Windows. It drops
the page cache (`--deep` also drops dentries/inodes), compacts memory (Windows only takes back free 2 MB
blocks) and recycles swap when there is enough free RAM to absorb it (`--no-swap` skips it, `--swap-margin`
sets the free RAM to keep, default 2048 MB). It re-runs itself with `sudo`.

## OpenCode / AI Clients

### OpenCode

- Config sourced from [Sarctiann/opencode-config](https://github.com/Sarctiann/opencode-config)
- Custom agents: better, expert, free, teach
- MCP servers: Playwright, Augment Context Engine, Neovim
- Plugins: opencode-quota (toast + TUI), opencode-notifier, superpowers
- Agent notifications (Linux, WSL, macOS; any terminal): a client subscribes through
  `~/.local/bin/agent-notify emit --source NAME --event EVENT` (with `--project DIR` and
  `--title` when it runs detached from the agent's terminal). It finds the agent's tmux
  pane. When you are watching it (the pane is active in the window on screen of a focused
  terminal — tmux `focus-events on` — and, inside a Neovim `:terminal`, that terminal is the
  current buffer), it starts a silent green visit of the alert instead of ringing. Otherwise
  it marks the window
  with `@agent_alert` (gold `󰂚 session:window` next to the date and a gold window
  tab) and notifies every tmux client, in any session, the
  way its terminal supports: Ghostty gets an OSC 9 desktop notification plus the bell,
  Alacritty the bell plus `notify-send`/`osascript`, anything else (Windows Terminal) the
  bell. Outside tmux it writes the OSC 9 / bell to the agent's terminal and the terminal
  decides. Programs that only ring their bell (Auggie `notificationMode: "bell"`, Gemini)
  go through tmux: `bell-action other` rings and marks windows that aren't on screen and
  the `alert-bell` hook (`agent-notify alert`) rings clients on other sessions
  (`visual-bell` stays off: on, it prints "Bell in window N" over the status bar). Nothing
  launches `powershell.exe` from WSL (it raised malware alerts with the company's IT
  security).
- Alert visits: the status bar lists pending alerts newest first, from the edge away from the
  date. Entering a window with an alert, or an agent finishing while you watch it, starts a
  visit (`agent-notify sync`; the watched case is silent): the alert turns green and goes to
  the end of the queue, so `Alt+Shift+Up` leaves it for last. Stay 1.5 s and the alert is gone;
  leave earlier and it stays there, gold.
- OpenCode: `post-install` writes a machine-local `~/.config/opencode/opencode-notifier.json`
  whose `command` hook runs `agent-notify emit --source opencode` (the plugin's own
  `bell` writes to a stdout that doesn't reach OpenCode's terminal). `suppressWhenFocused`
  is off: the plugin would skip the hook whenever the terminal emulator has focus, even
  for an OpenCode in a tmux window you aren't looking at. The plugin runs inside
  `opencode serve --service`, a daemon shared by every OpenCode TUI and detached from any
  terminal; its `TMUX_PANE` is the pane of whichever TUI started it, not the one that
  triggered the event. The config therefore sets `showFullPath` (so `{projectName}` is the
  session's project directory) and passes `--project` and `--title`: agent-notify targets
  the pane running OpenCode in that directory, and when several TUIs share it, the session
  title that OpenCode puts on the terminal title (`OC | ...`) tells them apart. It falls
  back to the daemon's `TMUX_PANE` only when no pane (or several) match.
- Claude Code: `.zshrc` starts `claude_notify_watcher.py` wherever `claude` is installed
  (it holds a lock, so one instance). It tails the session transcripts of `~/.claude`,
  `$COMPANY_DIR/.claude_work_profile` and `$CLAUDE_CONFIG_DIR` and runs `agent-notify emit`
  for the claude running in that session's cwd as soon as a turn ends, Claude asks
  something, or a tool waits for permission, because the work org policy disables Claude
  hooks and Claude's own notification waits ~60s after a turn ends. In Claude's `auto`
  permission mode the transcript only gets the `tool_use` once the prompt is answered, so
  permission prompts also come from Claude itself: `preferredNotifChannel: "iterm2"` sends
  an OSC 9, which Neovim catches from its `:terminal` (`TermRequest`,
  `lua/config/agent_notify.lua`) and forwards to `agent-notify emit`; its 60s "waiting for
  your input" reminder is dropped, and `agent-notify` drops the same event of the same
  agent within 15s (the watcher and Claude can both report one prompt). Tunables: `CLAUDE_NOTIFY_DELAY`
  (permission wait, 2s), `CLAUDE_NOTIFY_SLOW_DELAY` (MCP/web/ToolSearch, 6s). Each
  transcript is matched to the claude that writes it (it keeps
  `<tmp>/claude-<uid>/<project>/<session id>/` open), falling back to every claude in the
  session's starting cwd. Decisions are logged to `~/.local/state/agent-notify.log`.
- Ghostty plays `sounds/Tink.wav` on the bell by default (`bell-audio-path` in the tracked
  `config`). `sounds/woodblock.wav` and `sounds/Purr.wav` are also available; to use another
  sound on one machine without changing the shared config, set `bell-audio-path` in
  `local_config` (gitignored, loaded after `config`).
- Windows Terminal plays `woodblock.wav` on the bell (`bellStyle`/`bellSound`). The sound
  lives in `stow-packages/windows-terminal/woodblock.wav`; copy it to
  `C:\Users\<you>\AppData\Local\wt-sounds\` (the path in `settings.json`).
- Skills: agent-model-audit, agent-sync-neovim, architecture-design, cross-file-analysis,
  execution-verification, free-disk-space, heavy-refactor, precision-implementation,
  quick-answers
- Session picker: reads the OpenCode SQLite DB, so `sqlite3` is installed with the
  `opencode`/`lazyvim` stow packages (`conditional_system_packages`)
- Theme: custom tokyonight

### Augment (auggie)

- **User-level** (`~/.augment/`): `AGENTS.md` + skills stow-managed via `stow-packages/augment/`
- **Work-profile** (`<project>/.augment_work_profile/`): `AGENTS.md` + skills deployed by Neovim
  from `nvim/lua/utils/augment-work-profile/` on every `on_open_auggie` hook

### Gemini CLI

- **Policy** (`~/.gemini/policies/default.md`): stow-managed, loaded via `gemini --policy ...`
- **Skills** (`~/.gemini/custom-skills/`): stow-managed via `stow-packages/gemini/`, linked
  to `~/.gemini/skills/` via `gemini skills link`

### Hermes Agent (Iris)

- **Config** (`~/.hermes/config.yaml`): curated copy from
  `stow-packages/hermes/.hermes/config.yaml`, applied by `tools_management/hermes_setup.py`.
  It is copied rather than stow-symlinked because Hermes rewrites its config at runtime.
  If the destination already exists and differs, the installer backs it up to
  `~/.local/share/dotfiles/backups/hermes/` and records it in the manifest; uninstall
  restores it. The step is gated by `hermes.enabled` in `config.json` and skipped with a
  notice when `~/.hermes` is absent (Hermes not installed).
- **Read-only identity files** (`~/.hermes/SOUL.md`, `profile.yaml`, `skins/iris.yaml`,
  `assets/`, `scripts/`): stow-symlinked via `stow-packages/hermes/`.
- **Skills** (`~/.hermes/skills/`): local-only, never tracked and never stowed
  (ignored via `.stowignore`).
- **Secrets and state** (`~/.hermes/.env`, `auth.json`, `state.db`, sessions, logs, caches)
  are never tracked or copied.
- **Commands**: a `hermes` shell function makes the bare command open stock Hermes
  (classic prompt_toolkit CLI with the `default` skin): it runs
  `hermes --cli --skin default` for `hermes` / `hermes chat ...` and passes every
  other subcommand through unchanged. The `iris` alias launches the personalized
  Ink TUI (`hermes --tui --skin iris`); `voice.start_enabled: true` in the curated
  config makes TUI sessions start with `/voice on` already active.
  The `--skin` flag and `voice.start_enabled` are local patches on the
  `~/.hermes/hermes-agent` checkout (`5ca87be7d8` and `c82460b2d5`).

### Multi-Client Skill Synchronization

The three Neovim MCP skills (`using-neovim`, `using-neovim-lsp`, `using-quickfix`) in
`nvim/lua/utils/opencode-neovim/skills/` are **shared across all AI clients**:

| Client         | Location                                     | Method                                |
| -------------- | -------------------------------------------- | ------------------------------------- |
| OpenCode       | `.../opencode-neovim/skills/<name>/SKILL.md` | Native (source of truth)              |
| Augment (user) | `~/.augment/skills/<name>.md`                | Stow symlink                          |
| Augment (work) | `<work-profile>/skills/<name>.md`            | Neovim-deployed symlink               |
| Gemini         | `~/.gemini/custom-skills/<name>/SKILL.md`    | Stow symlink (+ `gemini skills link`) |

**Changes to any skill MUST be replicated to all four destinations** (opencode source,
augment user-level, augment work-profile, gemini). The content is identical except for
client-specific details (prerequisites section, connection instructions).

## Supported OS

- macOS (Homebrew)
- Linux (apt, pacman, dnf)
- WSL2 (apt)
