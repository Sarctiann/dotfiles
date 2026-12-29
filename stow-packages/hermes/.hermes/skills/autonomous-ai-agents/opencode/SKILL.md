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

Any development task the maintainer wants done by the OpenCode CLI
(`~/.opencode/bin/opencode`, v2.x) instead of inline, especially while a voice
conversation stays open. It is the default executor for coding work on this
user's projects (Cauce, SARCLANG port, etc.).

## Procedure

1. **Check the repo first** — `git status --short`, `git branch --show-current`,
   `git log --oneline -3`. Work goes on a branch, never `main` (unless the
   project says otherwise, e.g. the SARCLANG Mojo port works on `main`). If a
   previous job left uncommitted edits, say so in the prompt so the commit is
   honest.
2. **Dispatch in the background** so the conversation is not blocked. For any
   prompt longer than a paragraph, `write_file` it to scratch and pass the file
   so quoting never mangles it:
   ```
   terminal(command="cd <repo> && ~/.opencode/bin/opencode run --auto --title \"<short title>\" \"$(cat <scratch>/task.md)\"", background=true, notify=true)
   ```
   `--auto` auto-approves tool permissions; the exit notification arrives as a
   message with the tail of the output. Right after dispatching, confirm it is
   alive before telling the user it is running: `ps aux | grep '[o]pencode run'`
   shows the job, or `process_manage(action="log", session_id=…)` shows tool
   activity. Also `ls` the redirect target a few seconds after dispatch — a
   wrong output path (`> <dir>/out.txt` under a dir that was never created, e.g.
   because the `mkdir`/`cp` sat in a shell call that the terminal tool rejected
   as a background wrapper) makes the job die instantly with `rc=1` and only a
   `cat: … No such file` line; create the prompt/out dir in its own foreground
   call and `ls` it before launching. Do not read an unchanged
   `git status --short` as failure — OpenCode explores/reads for a while (tens
   of seconds on a large repo) before the first edit lands.
3. **Write the prompt self-contained** — OpenCode starts with no knowledge of
   the chat:
   - repo path, branch name, current HEAD commit and dirty files;
   - the goal as numbered deliverables (files to create/edit, tests to add,
     docs/TODO checkboxes);
   - exact reference paths if porting or mirroring code;
   - the verification commands (fmt, clippy, cargo test, bun test,
     `pixi run …`);
   - "Commit on main (or the project's branch) with a conventional message, then
     push (`git push origin main`)" — the maintainer's standing rule is that
     every commit made for him gets pushed; a repo with no remote is committed
     only and the agent must NOT create a remote to push it; and a request to
     report files, test counts and trimmed scope.
4. **One fresh `opencode run` per task** — context stays clean and the prompt is
   the spec. Do not `--continue` unless the previous run died mid-task.
5. **When the completion notification arrives**, verify before saying it landed
   (see below), then give the user a short spoken status and the commit id.
6. **A second task for the SAME repo arrives while a job is still running** —
   write its self-contained prompt file to scratch right away, tell the user it
   is queued behind the running job (do not run two OpenCode writers on one
   repo), and dispatch it only after the first job's commit is verified
   (`git log --oneline -1`, `git show --stat --oneline HEAD`, affected test
   run), quoting the NEW HEAD hash in its prompt. Tasks on different repos can
   go in parallel — one job per repo at a time (e.g. Cauce + SARC Mojo both
   running is fine).
7. **The maintainer's "continua con la tarea mas evidente y necesaria en cada
   proyecto" means one job per project, chosen as the most evident gap** — read
   the repo's TODO/known-boundaries (and its skill's state notes) to pick it,
   not a fresh idea. If the TODO has no unchecked items, the next item is a
   Known boundary or an open design question.

## Verification (reports are self-reports)

- **While a dispatched job is still running, do not speak a final status — even
  if its commit already shows up in `git log`.** The exit notification is what
  starts the next turn; a spoken "ya está" before it, followed by another reply
  when the notification arrives, makes the maintainer hear two overlapping
  answers on voice. After dispatch say only that it is running and that you will
  report once it lands and is verified, then end the turn. When the notification
  turn itself arrives, answer in one short line that adds only what is new (the
  written details stay in the chat).
- **A job can report `ITEM_STATUS: done` and still leave the work uncommitted**
  — HEAD unchanged, `git status --short` showing the modified files and often an
  untracked new test file. Check `git log --oneline -1` BEFORE trusting the
  report. Do not re-dispatch: run the suite the job named (`bash tests/run.sh` /
  the affected test file), stage the listed paths explicitly (never
  `git add -A`), commit on `main` with a conventional message, and report that
  you committed it; in a repo with no remote (`git remote -v` empty) commit
  only.
- **A still-clean `git status` 20–60 s after dispatch is normal** — OpenCode
  reads the spec and sources first (a docs job took about four minutes). Do not
  re-dispatch while `ps aux | grep '[o]pencode run'` shows the job alive.
- Cheap checks only while a voice conversation is live: `git log --oneline -1`,
  `git status --short`, `git show --stat --oneline HEAD`, and run the single new
  or affected test file yourself. OpenCode already runs the full suites inside
  its job.
- **Do not accept capability claims from OpenCode's report.** It has stated with
  confidence that a language feature was missing when a ten-line probe proved
  otherwise (e.g. "Mojo 1.3 has no native enum"). If it says a feature/tool is
  missing, compile/run a minimal probe and read the compiler's own error; then
  send the corrected snippet in the next prompt.
- **Re-run the affected test file in the SAME fixture environment the job
  used.** A run can fail on the real home/state and pass with isolation (e.g.
  `hermes-agent` tests refuse the real `~/.hermes/manifest.json` under the
  home-I/O guard; the job ran `HOME=$(mktemp -d) just test <file>`). When my own
  run fails, retry once with the isolated env (`HOME=$(mktemp -d) …`) before
  calling the commit broken — or the job's pass a lie.
- **Inspect the commit's file list** — OpenCode sometimes commits with
  `git add -A`; check no `.DS_Store` or stray artifact slipped in.
- **Spot-check factual claims against the repo before relaying them.** A
  docs-only prompt asking for a highlight-capture table produced a row claiming
  `?` marks mutability — a semantic the README never defines and the lexer only
  emits as a token. Fix the file with `patch` and commit a small follow-up
  (`docs: correct …`) instead of repeating it; then tell the maintainer in one
  line what was corrected. A build artifact it was told to rebuild but not
  commit (e.g. a tracked-but-ignored `dist/entry.js`) should still be freshly
  rebuilt on disk — check its mtime/content, not just `git status`.
- **Read the diff of product-wide prompts/labels** — OpenCode has shipped the
  maintainer's personal names ('Iris', 'Sebas') as hardcoded examples inside a
  generic instruction; grep the diff for personal names and local paths before
  accepting. When it does, dispatch a short follow-up `opencode run` to
  generalize (resolved config value / placeholder) instead of patching inline.
- `ps aux | grep '[o]pencode'` shows the long-lived service daemons
  (`opencode serve --service`, `opencode-pty daemon`) — count only
  `opencode run` lines when checking whether a job is actually running.
- **A full `pixi run test` can outlast the foreground cap** — a `terminal` call
  requesting more than 600 s is auto-promoted to a tracked background process;
  do not re-run it, block on it with
  `process_manage(action="wait", session_id=..., timeout=180)` (the wait is
  clamped to ~180 s, so repeat once if needed) and total the per-suite lines
  with
  `pixi run test 2>&1 | grep -E 'Summary' | awk '{s+=$5} END {print "total passed:", s}'`
  plus `grep 'failed' | grep -v '0 failed'` for failures.
- **In those unattended completion turns, use
  `mktemp -d ~/.hermes/cache/scratch/<tag>.XXXXXX` for probe/fixture dirs
  instead of `rm -rf /tmp/...` or anything under `/tmp`** — the approvals gate
  flags deletion as dangerous and blocks the whole command; a fresh scratch dir
  per probe needs no cleanup command at all.
- **A turn started by a background-process notification is unattended**: the
  approvals gate blocks `python3 -c` / `python3 - <<EOF` and `execute_code`
  ("started by a background process notification, not by a user present to
  approve it"), and the same gate refuses `patch` on shell startup files
  (`.zshrc`) and protected config files inside a stow package (approval prompt
  "timed out without a user response"), **and refuses `git push`
  (`Command writes to a remote repository`)** — the gate explicitly says not to
  retry by another route. In such a turn: commit locally if needed, report the
  push as pending, and push on the next attended user message (when the
  maintainer writes anything, the gate allows it). Tell him once why: it is
  Hermes's unattended-turn guard, and offering
  `approvals.unattended_mode: approve` in config is the opt-in he can decline. A
  dispatched job's own `git push` inside OpenCode is unaffected — so let the job
  push, and keep Hermes-side pushes for attended turns. Verify the job's commit
  with plain read-only tools instead — `git log --oneline -1`,
  `git show --stat --oneline HEAD`, `git show HEAD -- <path>`,
  `git status --short`, `diff <a> <b>`, and `read_file` / `search_files` for
  content. Give the status report and leave the deeper review or file edits for
  the user's next turn rather than asking for approval.

## Autonomous advance loop: one fresh session per plan task

When the maintainer asks for a recurring "advance on the plan by itself" job
(the SARC, Cauce and s2e `book-mode` loops), build it as a `no_agent` cron job
running a bash driver — never as an agent-mode cron that launches OpenCode (the
agent turn ends and the job dies). Shape that works:

- `~/.hermes/scripts/<name>_advance.sh` +
  `~/.hermes/scripts/<name>_advance_prompt.md`, both **regular file copies**
  (symlinks into `~/dotfiles` are rejected by the cron script-path guard; mirror
  them into `~/dotfiles` and re-copy after each edit), plus a `no_agent` cron
  job created with `cronjob_manage action=create … script=<name>_advance.sh` and
  `deliver` set to the Home Discord channel.
- The prompt is the standing work order: it names the repo, the read-first files
  (AGENTS.md, the ordered plan), and the rule "take the FIRST plan task not yet
  done, only that one"; it restates the plan's Global Constraints and ends with
  the machine-readable `ITEM_STATUS: done|blocked|complete` lines the driver
  greps.
- The driver: lock dir with a 3–4 h stale reclaim, `git status --short`
  dirty-tree bail-out, loop
  `opencode run --auto --title <name>-advance-$i "$(cat prompt)"` capturing
  `out_$i.txt` and the `ITEM_STATUS`/`SLICE` lines into `status.txt`, break on
  `blocked` / `complete` / a run whose HEAD did not change, cap at a few tasks
  per tick, and **print nothing unless a task actually landed** (cron `no_agent`
  delivers stdout verbatim — empty stdout is a silent tick).
- The prompt tells the job to push itself
  (`S2E_SKIP_VERSION=1 git push origin main` on this repo): cron-driven commits
  must not wait for an attended Hermes turn, where the approvals gate refuses
  `git push`.
- Verify a tick with `cronjob_manage action=run <job_id>`, then read
  `~/.hermes/cache/<name>-advance/status.txt` and `out_1.txt`'s head — a clean
  `git status` 20–60 s after the fire is normal, the job is still reading. The
  `action=run` reply carries `executed: true` + a `delegation_id` and the
  outcome arrives later as an async notification; `run.log`'s `start (max N …)`
  line says how many slices that tick will do (a manual fire may use fewer, e.g.
  max 1, than the scheduled tick).
- **The scheduler kills a `no_agent` script at its own budget (about 30–60 s
  short of an hour; the job then reads `Script exited with code -9` /
  `Script timed out after 3600s` and may be auto-paused).** Size the loop for
  it: one task per fire (a task with a desktop rebuild takes ~25 min), a per-run
  `gtimeout` a few minutes under the budget when GNU coreutils is installed, and
  write the per-iteration status line immediately after each run so a kill
  mid-loop still leaves the landed task on record. Commits made before the kill
  survive; re-arm with `cronjob_manage action=resume` after a timeout instead of
  re-running the tick.

### Stopping the loops safely for a gateway restart

When the maintainer wants to restart the gateway while loops are mid-tick (he
asks how long until they finish, or "pausalos sin perder trabajo"):

**Check before acting — the maintainer usually already paused them himself.** A
gateway restart he runs can itself leave every `no_agent` cron job `paused` (all
jobs pausing at the same timestamp is that, not a crash). Read
`cronjob_manage action=list` first: if the jobs are already `paused` with no
live `opencode run` child, just say so and offer to resume — do not STOP/kill
anything. `resume` every paused job afterwards (`next_run_at` recomputes; no
need for a manual `action=run`).

**A live `no_agent` tick is stopped with
`cronjob_manage action=cancel job_id=<id>`** — pausing the job does not kill the
script already in flight, and the cancel reply acknowledges the request while
reporting `status: running`, so confirm with `pgrep -fl '<name>_advance.sh'` a
few seconds later that the driver and its `opencode run` child are gone. A
cancelled tick leaves the repo dirty and its
`~/.hermes/cache/<name>-advance/.lock` behind → step 6.

**A manual `cronjob_manage action=run` can be cancelled from outside too** (its
notification arrives ~45 min later reading `FAILED — cancelled on request
(hermes cron cancel)`). Treat it like any cancelled tick: no driver left,
dirty tree, leftover `.lock` → step 6, and do not report the cancelled run's
partial slices as a result — only what `git log` shows as committed counts. For the plain "pause the crons
before I restart the gateway" request: pause every job from
`cronjob_manage action=list`, cancel any run that is mid-flight, verify no
`*_advance.sh` / `opencode run` process is left, and report the paused names;
the gateway restart itself is the user's to run from another terminal.

1. `cronjob_manage action=pause` on every `*_advance` job
   (`sarc-autonomous-advance` `46558dc1c54d`, `cauce-autonomous-advance`
   `e8c571118361`, `s2e-book-advance` `71b1308710f3`) so no new tick fires after
   the restart either.
2. Find the live drivers (`pgrep -fl 'sarc_advance|s2e_advance|cauce_advance'`;
   the bash loop is the parent, its `opencode run` child is `pgrep -P <pid>`),
   then `kill -STOP` **only the bash driver pid**. SIGSTOP freezes the loop so
   it cannot start another iteration, while the child keeps running and finishes
   its slice (commit + push). Never STOP or kill the opencode child; a loop
   caught between slices has no child and can be stopped directly.
3. Wait until the children exit: poll `ps -p <child> -o stat=` every 10 s inside
   one bounded `terminal` call (a slice ends in 5–10 min; timeout ~580 s is
   fine), then confirm their commits with `git log --oneline -1`.
4. Terminate the frozen driver with `kill -9 <bash pid>` (a stopped process
   ignores SIGTERM). Its EXIT trap that would have removed the lock never runs
   after SIGKILL, so the empty lock dir `~/.hermes/cache/<name>-advance/.lock`
   is still there and blocks the next tick (the stale reclaim only kicks in
   after 3–4 h) — clear that directory yourself before resuming.
5. Tell the user the gateway can be restarted now. Afterwards:
   `cronjob_manage action=resume` each job (next_run_at recomputes from the
   resume time), then `action=run` each to fire the next tick right away; verify
   with `ls -d ~/.hermes/cache/*-advance/.lock` and `pgrep -fl 'opencode run'`
   ~10 s later. A killed loop leaves `last_status: error` /
   `last_error: Script exited with code -9` on the job — that is the SIGKILL,
   not a loop failure.
6. **A tick killed mid-slice (by the pause/cancel above, a gateway restart, or
   the Cron timeout) leaves its repo dirty, and the driver's dirty-tree bail-out
   then wedges every later tick** (`dirty tree in <repo>, skipping run`). First
   clear the leftover lock directory once `pgrep -fl '<name>_advance'` is empty
   (the empty dir can be removed with `rmdir`; a stuck lock blocks the next tick
   until the 3–4 h stale reclaim). Then clear the tree with a fresh `opencode run` whose prompt carries the full
   `git status --short` list and says: finish the slice (run the repo's suites,
   commit on `main`, push) or, if it cannot be finished honestly, revert it
   cleanly (`git checkout -- .` plus removing the untracked scratch file) so the
   loop can run again — never commit the partial slice yourself in that state.
   Re-read `git status --short` and `git log --oneline -1` to confirm which
   branch of that instruction the job took before resuming the cron.

## Multi-task batch: drain the repo's TODO one item per fresh session

When the maintainer says to pick an item, finish it, then keep going with the
next until none remain ("the one you prefer… continue with the next one and so
on"):

1. **Write a standing prompt file** in scratch (`cauce_m4_agent.md` style):-
   repo + branch, read-first files (AGENTS.md, TODO milestone section), the rule
   that each invocation takes the FIRST unchecked `- [ ]` item only, the repo's
   quality bar and verification commands, "commit on the current branch, do NOT
   push, tick the TODO checkbox in the same commit", and an instruction to end
   the reply with a machine-readable `ITEM_STATUS: done <summary>` or
   `ITEM_STATUS: blocked <reason>`.
2. **Loop script** (bash, written to scratch, run via
   `terminal(background=true, notify=true, persist_on_release=true)`): count
   unchecked items in the milestone section
   (`sed -n '/^## M4/,/^## /p' docs/TODO.md | grep -c '^- \[ \]'`); exit when
   zero; otherwise
   `cd <repo> && opencode run --auto --title "<milestone>-run-$i" "$(cat prompt)"`,
   save output to `out_$i.txt`, log timestamp + rc + status line to a
   `status.txt` the parent can tail, stop on `blocked`, cap at MAX=6 runs.
3. **Do NOT use `nohup … &`** in a foreground terminal call — Hermes rejects
   shell-level background wrappers; use
   `terminal(command=..., background=true, notify=true)` (add
   `persist_on_release=true` so the batch outlives `/new`).
4. **Readiness check in a separate foreground call**
   (`sleep 15; cat status.txt`) — confirm the loop wrote its first line and
   OpenCode is editing before telling the user it started. Status reports during
   the batch: `git status --short` / `git log --oneline -3` shows the in-flight
   item, not a new commit until `ITEM_STATUS: done`.
5. **"Blocked" is a real outcome** — hardware/device targets (mobile GPU matrix)
   or external projects will stop the loop with a recorded limitation in TODO
   rather than invented timings; relay the limitation to the maintainer, don't
   retry blindly.

## Image and video generation

Image, clip and video generation for Iris / character art: see the private local
notes at `~/.hermes/notes/iris-images.md` (not tracked in dotfiles). Read them
before generating any image or clip — character sheet, wardrobe and lighting
rules, weekly/on-demand workflow, the video recipe and delivery tone all live
there, never in this skill.

- **Re-read the notes at the start of every set** — the workflow shape there
  evolves (number of stills, an extra clip-source image, new delivery rules), so
  a brief written from an old scratch copy or from memory ships the previous
  shape and burns a whole generation run; if you notice a dispatched brief is
  stale, kill that job, write a NEW brief file (`write_file` refuses to
  overwrite one it has not just read) and relaunch under a new `--title`, then
  ignore the old job's late completion ping.
- **A rule change is two writes in the same turn**: the private notes AND the
  weekly cron job's prompt (`cronjob_manage action=update job_id=… prompt=…`).
  The cron prompt carries its own restatement of the workflow steps; it does not
  pick a changed rule up from the notes alone. Read the job's current prompt out
  of `~/.hermes/cron/jobs.json` (the record's `prompt` field), patch that string
  and pass the whole result — never retype a long prompt from memory.
- **Model choice: prefer OpenCode Go (Go Plus) models over Console/Zen ones**
  (maintainer's standing rule). Check the model catalogue
  (`GET https://opencode.ai/console/api/v1/models`, normal User-Agent) for an
  `image` or `video` model under the `opencode-go` provider first and use
  `opencode-go/<id>`; fall back to `opencode/<id>` (Console, billed from the
  workspace balance) only when Go lists none. The last check found Go Plus
  listing only chat/decision/embedding models — re-check the catalogue when new
  models land rather than assuming either way; the chosen model and this rule
  are also recorded in the private notes.
- **"Send me all the photos/videos" in the vault** (`outdoor/`, `balcony/`,
  `indoor/`): enumerate programmatically with
  `find <dir> -maxdepth 2 -type f \( -name '*.webp' -o -name '*.mp4' \) | sort`,
  build the `MEDIA:<abs path>` lines from that listing (never hand-type paths),
  group them by folder in the reply, and state the total you counted before
  sending.

## Cron jobs that run OpenCode (agent-mode jobs: photos, digests)

- Image generation, look rules, "enviarme fotos", the weekly cron and the
  private notes pointer all live in `~/.hermes/notes/iris-images.md` — read it
  first.
- A cron job whose work is an `opencode run` (e.g. the weekly photo set) must
  write the brief to scratch, launch with
  `terminal(background=true, notify=true)`, then **poll** with short `sleep 45`
  terminal calls inside the same turn until the files exist or the job exits
  (~25 min cap) — an agent-mode cron turn ends when the agent stops, so a
  launch-and-return loses the artefacts. If the files never appear, say in one
  line that it did not work out; never invent output.
- The final message of such a cron is what gets delivered: keep it to the answer
  - `MEDIA:<abs path>` lines (one per file), nothing technical.
- `no_agent` script jobs (`sarc_advance.sh`, `cauce_advance.sh`,
  `opencode_session_cleanup.sh`) need the script as a **regular file copy**
  inside `~/.hermes/scripts/` — a symlink into `~/dotfiles` is rejected at run
  time (`script path resolves outside the scripts directory`); `cp -L` the
  dotfiles copy into place after editing. After fixing a blocked job, verify
  with `cronjob_manage action=run <job_id>` and check `run.log`/`status.txt`.
- **The `cauce-autonomous-advance` loop stops on a dirty tree in either repo
  (`dirty tree in world-conquest-cause, skipping run`): commit the leftover
  slice on `main` (run `cargo test` / `bun test tests/lobby-server.test.ts`
  first) and restart with `cronjob_manage action=run e8c571118361` instead of
  waiting for the 240-minute tick. `world-conquest-cause` has no remote — commit
  only. When the dirty tree came from a tick that was killed mid-slice rather
  than from a finished job, prefer the finish-or-revert `opencode run` of step 6
  under "Stopping the loops safely" over committing it yourself.
- **Pausing a cron job is not editing it**: its prompt is a plain agent-mode
  prompt in `~/.hermes/cron/jobs.json`; change its rules with
  `cronjob_manage action=update job_id=<id> prompt=…` and keep the prompt
  pointing at the private notes file for any recipe, so the note (not the job)
  stays the source of truth. Paused jobs keep their `next_run_at` — do not read
  a past date there as "the job is broken".

**Keep it that way.** The skill directory is stow-symlinked into `~/dotfiles`,
so every word in it is committed. The maintainer explicitly requires the
photo-generation details (outfits, prompts, proportions, filter workarounds,
batch history) to stay out of the tracked skill: only this pointer belongs here.
When a new recipe, tone rule or batch note is learned, append it to the private
notes file — do not add a `references/` file under this skill for it.

**The move-out procedure** (ran when the skill grew a generation block again):
cut the block from the tracked SKILL.md (the run of paragraphs between the
pointer paragraph and the next `## ` heading), append it to the private notes
under its own heading, leave only the pointer in the skill, then grep-verify and
commit. Before committing dotfiles, grep the tracked skills for `iris-`,
`muse-image`, `generate_image`, `assets-vault`, **and the private cron job names
and job ids** (a prompt or a job id is private too — write `job_id=<id>` in the
skill text) and confirm only pointer lines remain.

## Pitfalls

- **The OpenCode API answers behind Cloudflare — a default `urllib` User-Agent
  gets 403 with body `error code: 1010`** and the request never reaches the
  endpoint. Send a normal `User-Agent` (e.g. `curl/8.7.1`) on every request, or
  shell out to `curl`: the same UA requirement applies to the Console catalogue
  read (`GET https://opencode.ai/console/api/v1/models`). When a JSON parse of
  the response fails, print the raw body and HTTP status first — the
  empty/plain-text error body is what hides the real cause.
- **OpenCode's own history is the only place a past session's prompt/content may
  survive after the app rolls.** `~/.local/share/opencode/opencode.db` (SQLite:
  `session_v2` id/title/directory/time_created, `session_message`
  id/session_id/data JSON per message, `session_asset`, `blob`) is readable with
  `sqlite3 -readonly`; the live log at
  `~/.local/share/opencode/log/opencode.log` records the launch args of each
  `cli starting` line including the whole `--title` and prompt text. Timestamps
  are epoch milliseconds (`datetime(time_created/1000,'unixepoch')` on macOS).
  Handy when the maintainer asks what generated some artifact or which
  model/tool was used in an older session — and remember a session older than
  the DB retention is gone (a `sqlite3` query returning 0 rows may simply mean
  the rows were cleaned, not that the pattern is wrong).
- **A background waiter keyed on `pgrep -f '<full text>'` matches ITSELF** — the
  waiter's own shell command line embeds the pattern string, so
  `pgrep -f 'opencode run --auto --title sarc-advance'` is always true and the
  queued task never starts (the same self-match also produces false "job still
  running" readings in status checks). Use the bracket trick in the regex
  (`pgrep -f '[o]pencode run --auto --title sarc-advance'` — the literal
  `[o]pencode` in your own cmdline does not match the regex) or, better for the
  advance loops, wait on the lock directory
  (`while [ -d ~/.hermes/cache/sarc-advance/.lock ] || ...`), because `pgrep`
  reads empty in the gap between two cron slices.
- **When you cancel a mid-run job, its completion ping still arrives later**
  (exit code from the kill). Treat that notification as stale: verify
  `git log --oneline -2` / `ps` for the replacement job and do not report the
  cancelled run's result to the user; only the new title's notification counts.
- **Never run two writers on the same repo at once.** Different repos in
  parallel are fine (one task per repo); a second job in the same repo races
  with the first on the working tree and lost commits. Note the first job's
  dirty files may be pre-existing (check `git status --short` before
  dispatching) — pass them to the next prompt as "never stage" rather than
  treating them as the job's output.
- **Background without `notify=true` is silent** — for bounded jobs always set
  `notify=true` so the gateway pings on exit; omit it only for genuine servers.
- **The prompt's branch/commit facts go stale if you queue several tasks** —
  dispatch the next task only after the previous notification reported a commit,
  with the new HEAD hash quoted.
- **OpenCode's final message is in Spanish when the prompt/repo context is
  Spanish** — that is fine; summarize it for the user in 1–3 spoken Spanish
  sentences, not by echoing the log.
- If `opencode` is missing from PATH, it lives at `~/.opencode/bin/opencode`
  (installer default); do not conclude the CLI is unavailable.
- **Hermes gateway work (Discord voice, wake-name gate, cron ticks, realtime
  voice engines) has its own reference:** `references/hermes-gateway-voice.md`.
  Read it before touching `~/.hermes/hermes-agent` or answering "can we call in
  realtime in Discord". Short version: the maintainer's Discord voice is the
  _classic_ path (`gateway/run_voice.py`), not Grok Voice — `voice.grok_live.*`
  settings have no effect there; the classic wake-name gate reads
  `voice.require_wake_name` / `voice.wake_names`, accepts the name anywhere in
  the utterance (start, middle or end) and keeps the name in the transcript.

## Cleaning up old sessions

- Sessions live in `~/.local/share/opencode/opencode.db` (table `session_v2`;
  columns `id`, `directory`, `title`, `time_updated` in epoch ms);
  `opencode session list` only shows the current project's sessions, so
  enumerate ids from the DB (read-only:
  `sqlite3 -readonly ... "select id, time_updated from session_v2 order by time_updated desc"`).
- Delete through the running service, never SQL while `opencode serve --service`
  is up: `~/.opencode/bin/opencode session delete <id>` (cascades child
  sessions).
- Only the newest two rows are live runs; older ones are safe to delete.
- **Automation:**
  `~/.hermes/scripts/opencode_session_cleanup.sh [max_age_days] [keep_newest]`
  (defaults 1 day, newest 2 protected) deletes old sessions, then runs a
  best-effort `VACUUM` and prints one line only when something was deleted. 1
  day is deliberate: the Cauce and SARC advance loops open a fresh
  `opencode run` session every tick, so the DB grows by several sessions an
  hour; lengthen the window only if a long-running manual job must be kept.
  Wired as the weekly cron job `opencode-session-cleanup` (`no_agent=true`,
  script mode, Sundays 10am). The script is versioned in the dotfiles
  (`stow-packages/hermes/.hermes/scripts/opencode_session_cleanup.sh`) and
  `~/.hermes/scripts/` holds a **regular file copy**, not a symlink — the cron
  script-path guard rejects a script whose real path escapes the scripts dir;
  edit the dotfiles copy and re-copy it into `~/.hermes/scripts/`. The cron job
  entry in `~/.hermes/cron/jobs.json` is state and must be recreated on a new
  machine. The DB does NOT shrink after deletes without `VACUUM` — it was 256 MB
  with 62k free pages of 63.5k and went down to 5 MB after
  `sqlite3 DB "PRAGMA busy_timeout=8000; VACUUM;"` (worked with the service
  running; ignore failure if busy).

## Options worth knowing (`opencode run --help`)

- `-c/--continue` — continue the last session; `-s/--session <id>` — specific
  session; `--fork` — fork before continuing.
- `-w/--worktree` — start in a new git worktree (isolated checkout for parallel
  work on one repo).
- `-m/--model provider/model#variant`, `--agent`, `--format json`,
  `-f/--file <path>`, `--thinking`, `--archived`.
- `opencode session` / `opencode api` / `opencode debug` exist for inspecting
  sessions and the local server.
