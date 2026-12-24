---
name: opencode
description: Delegate coding to the OpenCode CLI in background.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [opencode, delegation, background, coding, cli]
    related_skills: [claude-code, codex]
---

# OpenCode CLI Delegation

## When to Use

Any development task the maintainer wants done by the OpenCode CLI (`~/.opencode/bin/opencode`, v2.x) instead of inline, especially while a voice conversation stays open. It is the default executor for coding work on this user's projects (Cauce, SARCLANG port, etc.).

## Procedure

1. **Check the repo first** — `git status --short`, `git branch --show-current`, `git log --oneline -3`. Work goes on a branch, never `main` (unless the project says otherwise, e.g. the SARCLANG Mojo port works on `main`). If a previous job left uncommitted edits, say so in the prompt so the commit is honest.
2. **Dispatch in the background** so the conversation is not blocked. For any prompt longer than a paragraph, `write_file` it to scratch and pass the file so quoting never mangles it:
   ```
   terminal(command="cd <repo> && ~/.opencode/bin/opencode run --auto --title \"<short title>\" \"$(cat <scratch>/task.md)\"", background=true, notify=true)
   ```
   `--auto` auto-approves tool permissions; the exit notification arrives as a message with the tail of the output. Right after dispatching, confirm it is alive before telling the user it is running: `ps aux | grep '[o]pencode run'` shows the job, or `process_manage(action="log", session_id=…)` shows tool activity. Do not read an unchanged `git status --short` as failure — OpenCode explores/reads for a while (tens of seconds on a large repo) before the first edit lands.
3. **Write the prompt self-contained** — OpenCode starts with no knowledge of the chat:
   - repo path, branch name, current HEAD commit and dirty files;
   - the goal as numbered deliverables (files to create/edit, tests to add, docs/TODO checkboxes);
   - exact reference paths if porting or mirroring code;
   - the verification commands (fmt, clippy, cargo test, bun test, `pixi run …`);
   - "Commit on the current branch with a conventional message. Do not push." and a request to report files, test counts and trimmed scope.
4. **One fresh `opencode run` per task** — context stays clean and the prompt is the spec. Do not `--continue` unless the previous run died mid-task.
5. **When the completion notification arrives**, verify before saying it landed (see below), then give the user a short spoken status and the commit id.
6. **A second task for the SAME repo arrives while a job is still running** — write its self-contained prompt file to scratch right away, tell the user it is queued behind the running job (do not run two OpenCode writers on one repo), and dispatch it only after the first job's commit is verified (`git log --oneline -1`, `git show --stat --oneline HEAD`, affected test run), quoting the NEW HEAD hash in its prompt. Tasks on different repos can go in parallel — one job per repo at a time (e.g. Cauce + SARC Mojo both running is fine).
7. **The maintainer's "continua con la tarea mas evidente y necesaria en cada proyecto" means one job per project, chosen as the most evident gap** — read the repo's TODO/known-boundaries (and its skill's state notes) to pick it, not a fresh idea. If the TODO has no unchecked items, the next item is a Known boundary or an open design question.

## Verification (reports are self-reports)

- Cheap checks only while a voice conversation is live: `git log --oneline -1`, `git status --short`, `git show --stat --oneline HEAD`, and run the single new or affected test file yourself. OpenCode already runs the full suites inside its job.
- **Do not accept capability claims from OpenCode's report.** It has stated with confidence that a language feature was missing when a ten-line probe proved otherwise (e.g. "Mojo 1.3 has no native enum"). If it says a feature/tool is missing, compile/run a minimal probe and read the compiler's own error; then send the corrected snippet in the next prompt.
- **Re-run the affected test file in the SAME fixture environment the job used.** A run can fail on the real home/state and pass with isolation (e.g. `hermes-agent` tests refuse the real `~/.hermes/manifest.json` under the home-I/O guard; the job ran `HOME=$(mktemp -d) just test <file>`). When my own run fails, retry once with the isolated env (`HOME=$(mktemp -d) …`) before calling the commit broken — or the job's pass a lie.
- **Inspect the commit's file list** — OpenCode sometimes commits with `git add -A`; check no `.DS_Store` or stray artifact slipped in. A build artifact it was told to rebuild but not commit (e.g. a tracked-but-ignored `dist/entry.js`) should still be freshly rebuilt on disk — check its mtime/content, not just `git status`.
- **Read the diff of product-wide prompts/labels** — OpenCode has shipped the maintainer's personal names ('Iris', 'Sebas') as hardcoded examples inside a generic instruction; grep the diff for personal names and local paths before accepting. When it does, dispatch a short follow-up `opencode run` to generalize (resolved config value / placeholder) instead of patching inline.
- `ps aux | grep '[o]pencode'` shows the long-lived service daemons (`opencode serve --service`, `opencode-pty daemon`) — count only `opencode run` lines when checking whether a job is actually running.
- **A turn started by a background-process notification is unattended**: the approvals gate blocks `python3 -c` / `python3 - <<EOF` and `execute_code` ("started by a background process notification, not by a user present to approve it"), and the same gate refuses `patch` on shell startup files (`.zshrc`) and protected config files inside a stow package (approval prompt "timed out without a user response"). Verify the job's commit with plain read-only tools instead — `git log --oneline -1`, `git show --stat --oneline HEAD`, `git show HEAD -- <path>`, `git status --short`, `diff <a> <b>`, and `read_file` / `search_files` for content. Give the status report and leave the deeper review or file edits for the user's next turn rather than asking for approval.

## Multi-task batch: drain the repo's TODO one item per fresh session

When the maintainer says to pick an item, finish it, then keep going with the next until none remain ("the one you prefer… continue with the next one and so on"):

1. **Write a standing prompt file** in scratch (`cauce_m4_agent.md` style):- repo + branch, read-first files (AGENTS.md, TODO milestone section), the rule that each invocation takes the FIRST unchecked `- [ ]` item only, the repo's quality bar and verification commands, "commit on the current branch, do NOT push, tick the TODO checkbox in the same commit", and an instruction to end the reply with a machine-readable `ITEM_STATUS: done <summary>` or `ITEM_STATUS: blocked <reason>`.
2. **Loop script** (bash, written to scratch, run via `terminal(background=true, notify=true, persist_on_release=true)`): count unchecked items in the milestone section (`sed -n '/^## M4/,/^## /p' docs/TODO.md | grep -c '^- \[ \]'`); exit when zero; otherwise `cd <repo> && opencode run --auto --title "<milestone>-run-$i" "$(cat prompt)"`, save output to `out_$i.txt`, log timestamp + rc + status line to a `status.txt` the parent can tail, stop on `blocked`, cap at MAX=6 runs.
3. **Do NOT use `nohup … &`** in a foreground terminal call — Hermes rejects shell-level background wrappers; use `terminal(command=..., background=true, notify=true)` (add `persist_on_release=true` so the batch outlives `/new`).
4. **Readiness check in a separate foreground call** (`sleep 15; cat status.txt`) — confirm the loop wrote its first line and OpenCode is editing before telling the user it started. Status reports during the batch: `git status --short` / `git log --oneline -3` shows the in-flight item, not a new commit until `ITEM_STATUS: done`.
5. **"Blocked" is a real outcome** — hardware/device targets (mobile GPU matrix) or external projects will stop the loop with a recorded limitation in TODO rather than invented timings; relay the limitation to the maintainer, don't retry blindly.

## Pitfalls

- **Never run two writers on the same repo at once.** Different repos in parallel are fine (one task per repo); a second job in the same repo races with the first on the working tree and lost commits. Note the first job's dirty files may be pre-existing (check `git status --short` before dispatching) — pass them to the next prompt as "never stage" rather than treating them as the job's output.
- **Background without `notify=true` is silent** — for bounded jobs always set `notify=true` so the gateway pings on exit; omit it only for genuine servers.
- **The prompt's branch/commit facts go stale if you queue several tasks** — dispatch the next task only after the previous notification reported a commit, with the new HEAD hash quoted.
- **OpenCode's final message is in Spanish when the prompt/repo context is Spanish** — that is fine; summarize it for the user in 1–3 spoken Spanish sentences, not by echoing the log.
- If `opencode` is missing from PATH, it lives at `~/.opencode/bin/opencode` (installer default); do not conclude the CLI is unavailable.

## Cleaning up old sessions

- Sessions live in `~/.local/share/opencode/opencode.db` (table `session_v2`); `opencode session list` only shows the current project's sessions, so enumerate ids from the DB.
- Delete through the running service, never SQL while `opencode serve --service` is up: `~/.opencode/bin/opencode session delete <id>` (cascades child sessions).
- Only the newest two rows are live runs; older ones are safe to delete.

## Options worth knowing (`opencode run --help`)

- `-c/--continue` — continue the last session; `-s/--session <id>` — specific session; `--fork` — fork before continuing.
- `-w/--worktree` — start in a new git worktree (isolated checkout for parallel work on one repo).
- `-m/--model provider/model#variant`, `--agent`, `--format json`, `-f/--file <path>`, `--thinking`, `--archived`.
- `opencode session` / `opencode api` / `opencode debug` exist for inspecting sessions and the local server.
