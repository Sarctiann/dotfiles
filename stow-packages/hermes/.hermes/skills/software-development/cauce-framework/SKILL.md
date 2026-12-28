---
name: cauce-framework
description: Use when working in the Cauce Rust/wasm framework repo.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [rust, wasm, framework, cauce, bun]
    related_skills: []
---

# Cauce Framework Work

## When to Use

Any task touching the Cauce repo (`~/Documents/SARCTIANN/RUST/cauce`): adding or
changing a crate module, the JS/wasm host bridge, CLI, examples, tests, or the
design/TODO docs.

Repo: `~/Documents/SARCTIANN/RUST/cauce` (Rust app framework compiled to wasm +
Bun/JS host runtime, semantic DOM + 3D canvas). Everything persisted in the repo
is in **English** (code, comments, docs, commit messages); conversation with the
maintainer is in **Spanish**.

## Authority & workflow

- `AGENTS.md` at repo root is the source of truth for layout and commands
  (crates: `cauce`, `cauce-build`, `cauce-cli`, `cauce-renderer`; examples in
  `examples/*`).
- Design spec: `docs/superpowers/specs/2026-12-21-cauce-rebuild-design.md`
  (goals, milestones M0–M4, systems catalogue, decision log).
- Live task list: `docs/TODO.md` — milestone checkboxes. Mark completed items
  there as part of the change; do not bulk-clear.
- **Work directly on `main`** (maintainer decision 2026-12-23: no task branches
  or worktrees while the framework is still unusable; `AGENTS.md` says so).
  Commit straight to `main`; the autonomous loop usually leaves `main` a batch
  of commits ahead of `origin/main`, and pushing that batch does not need asking
  (standing rule: dirty tracked repos get committed and pushed).
  `feat/net-system` was merged and the branch is gone. When asked about progress
  or what is next, read `git log --oneline -10`, `git status --short` and
  `docs/TODO.md` at HEAD.
- Nothing in `docs/TODO.md` is left unchecked through M4, and the spec's §11
  open questions were decided in the loop's follow-up slices (server authoring
  boundary, system contract discovery, versioning coverage); what remains is the
  **Known boundaries** list (physical mobile hardware validation, Safari timing
  needs unlocked screen, `bunx`/tarball distribution path, Bun 1.5 AOT). Re-read
  `docs/TODO.md` and the decision log at HEAD rather than trusting this bullet —
  the loop keeps editing those boundary lines.
- **When a TODO is empty, the next work is the Known boundaries and the spec's
  open questions** — verify the boundary item in code and record the verified
  facts in the boundary line, rather than inventing new features. The
  `bunx`/tarball boundary is verified (see Distribution below); what remains is
  physical mobile hardware validation, Safari timing needing an unlocked screen,
  the private-GitHub `github:` forms, `bun create <org>/starter` (no starter
  package) and bare `bunx cauce` (deferred, needs npm registry).
- **Port project (started):** `~/Documents/SARCTIANN/RUST/world-conquest-cause`
  — the World Conquest game rebuilt on Cauce (domain in Rust, Cauce for
  UI/render/server, reference art/data imported as config JSON). Cauce and this
  port advance together: every gap the port hits becomes a Cauce item. Details,
  build commands and the shared work queue live in
  `references/world-conquest-port.md`. A `rust_board` port is still unstarted —
  do not create it unprompted.
- Reference projects for scale (paths in git-ignored `projects.local.toml`,
  created from `projects.local.example.toml`): World_Conquest at
  `~/Documents/SARCTIANN/TS/World_Conquest`, rust_board at
  `~/Documents/SARCTIANN/RUST/rust_board`. Cauce does not depend on them to
  build/test.

## Working style (maintainer workflow)

- OpenCode CLI is installed (`opencode run --auto --title "..." "prompt"`). For
  any development task, dispatch it to OpenCode in the background
  (`terminal(background=true, notify=true)`) from inside the repo instead of
  implementing inline; keep this conversation free for the maintainer and give a
  one-line voice status + results when the job completes.
- One fresh `opencode run` per task so its context stays clean; several
  tasks/projects can run in parallel.
- The maintainer talks by voice; replies must be short spoken Spanish, details
  in chat text.
- **Never put a comma before the addressed name in Spanish** (Argentine usage:
  "Gracias Sebas" not "Gracias, Sebas"). This held across spoken and written
  replies and he called it out more than once — check every reply before
  sending.
- **Gateway restarts are blocked from inside the agent process**
  (`hermes gateway restart` and `launchctl kickstart` both refuse because the
  restart would kill the caller). Don't retry them: tell the maintainer to type
  `/restart` in the chat or run the command in a separate terminal. The
  launchd-supervised gateway auto-restarts on crash, so a background job
  finishing is not a reason to restart at all. If the maintainer asks to restart
  and insists, do not work around the guard (no `launchctl kickstart`, no
  killing the PID from a subshell): state the two routes once and wait — they
  restarted it themselves via `/restart` and the session continues cleanly. The
  guard is a real safety net; bypassing it drops the in-flight turn and the
  background job's result.
- Verify OpenCode's report (git log, status, run the test suites yourself)
  before telling the maintainer it landed.
- Write the OpenCode prompt self-contained: the branch name, the exact files
  already edited, the target files/tests, the docs to update, and the
  verification commands — OpenCode starts with no knowledge of this
  conversation.
- The `opencode run` job is a background process; the gateway delivers its exit
  as a notification turn. Treat that turn as internal — reply with a short
  spoken status, never echo the raw log.
- Never run heavy tests yourself inline while the maintainer is in a voice
  channel: they see "Interrupting current task" and it breaks conversation.
  Verify OpenCode's report with cheap read-only checks (`git log -1`,
  `git status --short`, the single new test file) and let OpenCode run the full
  suites. Do not run `grep -ril` / `find` across `~/Documents` or `mdfind` to
  locate a project — those scans can hang for minutes; ask the maintainer for
  the path instead.

## Adding a system (engine ↔ browser bridge)

The pattern for every runtime capability (`audio`, `storage`, `input`, now
`net`):

1. **Rust module** `crates/cauce/src/<name>.rs` with typed public API (`verb`
   enum, ids, event enums). Keep it dependency-free; no new crates.
2. **Host imports** in `crates/cauce/src/web.rs`:
   - wasm block:
     `#[link(wasm_import_module = "cauce")] unsafe extern "C" { fn dom_<name>_... }`
   - wasm `imp` module: thin pub fns calling them (strings as `ptr, len`;
     buffers via `out_ptr, out_cap -> len`, `u32::MAX` = failure/missing)
   - native `imp` module: safe no-op stubs returning 0 / `None` / `Vec::new()` —
     required or native tests fail to compile
   - `pub use imp::{...}` re-export at the bottom of `web.rs`
3. **JS bridge** `crates/cauce-cli/runtime/cauce-imports.js`: matching
   `export function dom_<name>_...`; state in a module-level object reset in
   `configure({memory, root})`; read strings with `text(ptr, len)`; write to
   wasm memory with `new Uint8Array(memory.buffer, outPtr, cap)`. Events queued
   as frames and drained by a single `poll(outPtr, outCap)` import (query with
   `(0,0)` to get byte length).
4. **Tests**: Rust unit tests in the module + an integration test in
   `crates/cauce/tests/services.rs` asserting native no-ops (`services.rs`
   covers `asset`, `audio`, `storage`); JS tests in `crates/cauce-cli/tests/`
   (see `dom-imports.test.ts`, `net.test.ts`) using `fakeMemory()` from
   `fake-dom.ts` (it has only `buffer` and `write(text, offset)` — no allocator;
   pass a fixed offset for output buffers).
5. **Docs**: add the completed checkbox under the matching milestone
   (`## M3 — Systems`) in `docs/TODO.md`.

Decoded event wire format used by `net`:
`[kind u8][id u32 LE][status u16 LE][len u32 LE][utf8 payload]`, kinds
0=response (status<400 Ok, else Failed), 1=socket opened, 2=message, 3=closed
(status=close code, payload=reason). Decoder is total: truncated tail is
dropped, never panics. JS fetch failure maps to status 599; ws error to 1006.

## Positioning (how to explain it to the maintainer)

When the maintainer asks why bits are in Rust if Cauce is meant to be a
Bun-first package: Cauce is distributed Bun-first (CLI/dev server/build tooling,
embedded JS/CSS, no npm publish), while app code and runtime state are Rust
compiled to wasm in the browser (3D renderer, physics, input, typed net
messages, `Link` reconnection). Server routes/host bridge are TypeScript on Bun;
typed client APIs (`net`, `controls`) are Rust so apps stay in one authoring
language. Point to `docs/superpowers/specs/2026-12-21-cauce-rebuild-design.md`
§5 for the full architecture.

## Build & test commands

Bun 1.5.0 (AOT + argon2id server) lives at
`~/.hermes/tools/bun-1.5.0-darwin-arm64/bun`; system `bun` on PATH is 1.3.14
(the repo minimum — keep tests green on it). `scripts/test-aot-compile.sh` takes
`BUN15=...` or finds that path, prints SKIP without 1.5. CI `verify.yml` has an
`aot` job on Bun 1.5.0. `scripts/test-bunx-tarball.sh` verifies the
registry-free `bunx --package` shim paths (needs `--package` on 1.3.14; skips
private GitHub offline).

```bash
cargo fmt --all && cargo fmt --all --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test --workspace
cargo test -p bench --test benchmark
cargo check -p cauce-renderer --target wasm32-unknown-unknown
cargo check -p cauce --target wasm32-unknown-unknown
bun test crates/cauce-cli/tests/dev-server.test.ts crates/cauce-cli/tests/wasm_abi.test.ts crates/cauce-cli/tests/dom-imports.test.ts crates/cauce-cli/tests/net.test.ts crates/cauce-cli/tests/theme.test.ts crates/cauce-cli/tests/i18n.test.ts crates/cauce-cli/tests/config.test.ts crates/cauce-cli/tests/version.test.ts crates/cauce-cli/tests/prod-server.test.ts crates/cauce-cli/tests/boot-loader.test.ts
```

When verifying an OpenCode report from a voice turn, keep it cheap:
`git log --oneline -2`, `git status --short`, and run only the single
new/affected test file (e.g.
`bun test crates/cauce-cli/tests/prod-server.test.ts`); OpenCode already runs
the full suites inside its job. Also check the commit's file list
(`git show --stat --oneline HEAD`) because OpenCode sometimes uses `git add -A`
— make sure no `.DS_Store` or stray file slipped in.

## Autonomous advance loop (cron, no-agent)

Cron job `cauce-autonomous-advance` (id `e8c571118361`, every 240m, delivers to
Discord chat `1584676975270953104`) runs a **working copy** at
`~/.hermes/scripts/cauce_advance.sh` (a regular file, not a symlink — see the
cron pitfall below; the dotfiles copy at `stow-packages/hermes/.hermes/scripts/`
is the backup, edit both when changing it).

**Two lanes, one repo per slice:** `[cauce]` (close the framework gap the game
needs) and `[game]` (advance the playable game at `world-conquest-cause`). The
prompt `~/.hermes/scripts/cauce_advance_prompt.md` tells the session to
`tail -1` `~/.hermes/cache/cauce-advance/status.txt`, read the lane tag on the
previous `SLICE:` line and prefer the OTHER lane this run when it has an
unblocked item — that is the whole alternation mechanism (no state file beyond
status.txt). The driver snapshots `git rev-parse HEAD` of BOTH repos
before/after each run and treats “no commit in either repo” as the stop
condition; dirty tree in either repo skips the tick; the stdout report line
(only on `ITEM_STATUS: done`) is what gets delivered to Discord. Both loop
prompts (this one and the SARC one) tell the slice agent to **push after
committing** (`git push origin main`; standing maintainer rule) — so a normal
tick ends level with `origin/main`; a batch still ahead means the agent's push
failed (auth/private remote), check and push on the next attended turn. Per-lane
quality gates live in the prompt (game repo: `cargo fmt --all --check`,
`cargo clippy --workspace --all-targets -- -D warnings`,
`cargo test --workspace`, `cauce build`; cauce repo: the AGENTS.md gate). When
editing either file, re-copy to
`~/dotfiles/stow-packages/hermes/.hermes/scripts/` and `bash -n` the script.

Logs and per-slice output:
`~/.hermes/cache/cauce-advance/{run.log,status.txt,out_N.txt}`. When Sebas asks
how the autonomous work is going, read `status.txt` (one line per slice,
`[game]`/`[cauce]` prefix) plus `git log --oneline -10` in BOTH repos.

## Standalone slices (open the new repo from one prompt)

Starting a brand-new project on Cauce (or any big new slice outside the loop) is
one background OpenCode run with a self-contained prompt kept in
`~/.hermes/cache/scratch/<name>.md`, copied to `~/.hermes/cache/<run>/prompt.md`
first.

- The prompt MUST name the absolute paths (framework repo, target repo — it does
  not exist yet and the agent `git init`s it, the READ-ONLY reference), list the
  deliverables in order, forbid `git add -A`, require the quality gate to
  actually run, tell it to commit on `main` and **push when the repo has a
  remote** (standing maintainer rule: every commit made for him gets pushed; a
  brand-new repo with no remote is left unpushed), and require the
  `SLICE:`/`ITEM_STATUS:` trailer so the driver can read the outcome.
- Wrong-path pitfall: `cp` the prompt into the run dir in the SAME shell call,
  before `nohup`-free background start — a `cp` that comes after a failed
  background wrapper never runs. Check the file with `ls` before launching.
- Verify afterwards yourself: `git -C <target> log --oneline -3`,
  `git -C <target> status --short`,
  `git -C <target> show --stat HEAD | tail -3`, and grep the trailer lines from
  `out_1.txt` (`grep -E '^(SLICE|FILES|TESTS|ITEM_STATUS):'`).
- A new repo usually gets no upstream: leave it unpushed and say so; the
  standing git-push rule only applies to repos that have a remote. Before
  pushing a repo that has one (cauce, sarclang, dotfiles), run git status -sb
  and git log --oneline origin/main..HEAD | wc -l first; pushing the batch of
  loop commits is expected and does not need asking.

## Pitfalls

- **CI `Verify` can stay red for days without local gates noticing — check it after pushing.** `gh run list -L 5` and `gh run view <id> --log-failed` in the repo. Two CI-only traps have been seen: the `verify` job runs `cargo clippy --workspace --all-targets -- -D warnings` on CI's current stable (a newer clippy flags lints such as `clippy::needless_range_loop` in `examples/conquest/src/board.rs` that the local toolchain does not), and the `aot` job runs `scripts/test-aot-compile.sh` on GitHub runners where `TMPDIR` is unset (the script's `set -u` + `${TMPDIR%/}` dies with `TMPDIR: unbound variable`; default it to `/tmp`). A slice's `ITEM_STATUS: done` only means the slice's own gates passed, not that `.github/workflows/verify.yml` is green. When the failure is a lint or script bug, fix it on `main` with a normal commit + push, then confirm the next run is green.
- **A silent advance loop usually means a dirty tree in one of the two repos.**
  The driver skips the tick and logs `dirty tree in <repo>, skipping run` in
  `~/.hermes/cache/cauce-advance/run.log` (no status line lands) when either
  `cauce` or `world-conquest-cause` has uncommitted changes — it never commits
  someone else's edits. Before debugging the script, run
  `git -C ~/Documents/SARCTIANN/RUST/world-conquest-cause status --short` and
  `git -C ~/Documents/SARCTIANN/RUST/cauce status --short`; a half-landed edit
  left by an interrupted run is the usual cause. Commit it on `main` (with the
  repo's gates) or hand it back to the maintainer, and the next tick resumes.
  The dirty tree is often a **complete slice** left by a run that ended with
  `slice did not commit: run 1` (the driver then stops with
  `no commit in run 1; stopping`). Check `git diff --stat` plus the
  `README.md`/`docs/DECISIONS.md` diff for the feature, run its gates
  (`cargo test` in `world-conquest-cause`, `bun test tests/lobby-server.test.ts`),
  commit on `main` with a conventional message — that repo has no remote, so
  commit only — and restart the loop immediately with
  `cronjob_manage action=run job_id=e8c571118361` instead of waiting for the
  next 240-minute tick.
- **Ad-hoc OpenCode runs: launch with `terminal(background=true, notify=true)`,
  never `nohup … &`** — the terminal tool rejects shell-level background
  wrappers, and a rejected command discards the earlier `mkdir`/`cp` in the same
  string, so create the prompt dir/file in its own call and `ls` it before
  launching. Details in `references/world-conquest-port.md`.
  
- **Cron jobs run scripts by path and reject symlinks that escape
  `~/.hermes/scripts/`.** Hermes's scheduler resolves the `script` field and
  blocks it with `Blocked: script path resolves outside the scripts directory`
  if the real path is outside the scripts dir. So `~/.hermes/scripts/<job>.sh`
  must be a **regular file copy** (chmod +x), not a symlink into `~/dotfiles`;
  keep the dotfiles copy as the canonical backup and re-copy after editing. Same
  block hits both `cauce_advance.sh` and `sarc_advance.sh`, and the weekly
  `opencode_session_cleanup.sh` job hit it too. To verify a fix,
  `cronjob_manage action=run job_id=<id>` runs it in the background — check
  `run.log`/`status.txt` and `ps` for the spawned `opencode run` rather than
  trusting the tool's success alone.
- **The loop's stop-on-dirty rule is the usual reason `cauce-autonomous-advance`
  is silent**: `run.log` shows `dirty tree in world-conquest-cause, skipping run`
  and no status line. Fix: run the repo's gates (`cargo test`,
  `bun test tests/lobby-server.test.ts`), commit the leftover slice on `main`
  (that repo has no remote — commit only), then restart the loop with
  `cronjob_manage action=run e8c571118361` instead of waiting 240 min. After the
  restart the loop runs 3 slices by itself (one `[game]`, one `[cauce]`, one
  `[game]`) and closes the `PORT-GAPS` entry it targeted.
- **Never keep a cron prompt/script under `~/.hermes/cache/scratch/`** — that
  directory is reaped when entries are idle (`prune_scratch_dir`, 24h default),
  so a standing loop's prompt silently disappears. Standing prompts live in
  `~/.hermes/scripts/` next to the script (the SARC prompt was moved there for
  this reason).
- **"What's the progress on Cauce / SarcLang?" via voice** → answer from
  `git log --oneline -10` + `git status --short` + `git branch --show-current`
  in the repo and the latest commit subject/date; do NOT run
  `search_files`/`find` across `~/Documents` (it walks thousands of files and
  hangs). Uncommitted changes + recent commit date are the full answer.
- **wasm-only helper = clippy dead-code error.** A `pub(crate)` helper gated
  `#[cfg(not(target_arch = "wasm32"))]` that nothing calls fails
  `clippy -D warnings`; delete it rather than `#[allow]`. Same for native stubs
  as long as they are reachable through the re-exported `pub fn`.
- **Cargo target dir is NOT `target/`.** `.cargo/config.toml` redirects to
  `~/.cache/cargo-target`. The Bun `boot-loader.test.ts` / `wasm_abi.test.ts`
  expect `target/wasm32-unknown-unknown/release/hello.wasm` inside the repo and
  fail with ENOENT; after
  `cargo build --package hello --lib --release --target wasm32-unknown-unknown`,
  copy the wasm from the cache dir into
  `target/wasm32-unknown-unknown/release/`. (`**/target` is git-ignored, so this
  is safe.)
- **`cargo fmt --all` before tests** — the repo enforces `fmt --check` in CI;
  run it before committing.
- **Don't rename/expand by guess:** before adding a system field, grep both
  `web.rs` (wasm + native blocks + re-export) and `cauce-imports.js` — the three
  must stay in sync.
- **Dirty worktree check first:** `git status --short` and
  `git branch --show-current` before starting; work on `main`.
- **`write_file` refuses stale files:** read a file (every page, offset/limit)
  before overwriting; use `patch` for targeted edits. For the big
  `dev-server.ts` rewrite, `git show HEAD:path` plus a full read first.
- **Duplicate TS runtime files:** `dev-server.ts` is the single source included
  by `dev.rs` AND `build.rs`; don't keep a second `net-server.ts` copy — the
  build includes `dev-server.ts` directly into `dist/server.ts`.
- **OpenCode edits over a half-written file.** If you started an edit inline and
  it was interrupted, check `git diff --stat` before dispatching; OpenCode
  continues from the dirty tree, and a leftover uncommitted change becomes part
  of its commit — say so in the prompt so the commit message is honest.
- **`net::Link` on native host:** `net_open_ws` returns 0, so
  `Link::connect(...)` starts in `Retrying` with `next_retry_ms = 0`; the first
  `pump(0.0, &[])` fires `RetryScheduled{attempt:1}` immediately, so unit tests
  for backoff can run purely on the native host without a browser.

## Net system (M3, landed)

`cauce::net`: `Verb {Get,Post,Put,Patch,Delete}`, `RequestId`,
`request(verb, path, body) -> RequestId`, `connect(url) -> u32` (0 = refused),
`send(socket, text) -> bool`, `close(socket)`, `pump() -> Vec<NetEvent>` with
`NetEvent::Response { request, response }` (`Response::Ok {status, body}` /
`Response::Failed {status, error}`) and
`NetEvent::Socket(SocketEvent::{Opened, Message, Closed})`. Apps call `pump()`
once per tick. `net::Link` wraps a socket with exponential backoff:
`Link::connect(url).with_backoff(initial_ms, max_ms, max_attempts)`,
`state() -> LinkState`, `send`, `close`,
`pump(now_ms, events) -> Vec<LinkEvent>` (`Opened`, `Message`,
`Closed {will_retry}`, `RetryScheduled {attempt, delay_ms}`, `GaveUp`); code
1000 is a final clean close, other closes schedule a retry, budget exhaustion
emits `GaveUp`.

Server side: `crates/cauce-cli/runtime/dev-server.ts`
`startServer({root, port, http?, ws?, fallback?})` — `http` routes match
`path` + `method` (default GET) and get CORS; `ws` routes match a path for
`server.upgrade` and expose `open`/`message(socket, text)`/`close`;
`fallback(request)` runs before static files. `build.rs` emits this file into
`dist/server.ts`. Tests: `dev-server.test.ts` covers static, routes, and a real
`WebSocket` round-trip.

## Bun-first distribution & Bun versions

- **Bun-first, registry-free distribution (landed).** `scripts/bunx-cauce-shim/`
  is a launcher-only shim (`cauce.js`: finds a prebuilt binary via
  `CAUCE_BIN`/`CAUCE_CLI_MANIFEST` or runs the Rust CLI with Cargo; never embeds
  the framework runtime), mirrored by root `package.json` `bin.cauce`;
  `scripts/test-bunx-tarball.sh` runs offline on Bun 1.3.14 and exercises shim
  folder, npm-style shim tarball, self-hosted HTTP tarball and checkout
  `git archive` for `cauce --version`, `new` with `CAUCE_CRATE_PATH` and a
  renderer `build`. Bun 1.3.14 quirk: must use
  `bunx --package <folder|tarball|http-url> cauce …`; direct
  `bunx <tarball> <bin>` fails to infer the bin. `github:Sarctiann/cauce` and
  `#<ref>` forms need network plus GitHub auth while the repo is private.
- **Bun 1.5 AOT (`bun compile`) is a separate, newer binary.** System `bun` on
  PATH is 1.3.14 (the repo minimum, keep `bun dist/server.ts` and all existing
  Bun tests on it). Bun 1.5.0 is installed at
  `~/.hermes/tools/bun-1.5.0-darwin-arm64/bun`; `bun compile` (default AOT,
  `--no-aot` for plain bundle) only exists from 1.5.0. Against the old
  `dist/server.ts`, AOT failed type check
  `TS2304 Cannot find name 'ServerWebSocket'` and the compiled binary 404'd
  because `root: import.meta.dir` was baked and dist assets were not embedded;
  **that is fixed**: the emitted `dist/server.ts` carries ambient type
  declarations and `bun compile dist/server.ts --outfile server --asset dist`
  embeds the dist assets, so the standalone binary serves routes, static files
  and the `--data-dir` store from any cwd (`scripts/test-aot-compile.sh` checks
  it). AOT stays optional and needs Bun 1.5+; Bun 1.3.14 remains the minimum
  runtime and `bun dist/server.ts` the default.

## Themes (M3, landed)

`cauce::theme::Theme` is an id-backed preset struct
(`Theme::LIGHT/DARK/SEPIA/NORD/HIGH_CONTRAST`, `ALL`, `id()`, `from_id()`,
`toggle()` cycles through all five, `is_dark()`, `load()`, `save()`). Not an
enum anymore — `Theme::Light`/`Theme::Dark` no longer exist; template and
examples use `is_dark()` for the 3D palette. Theme persists as a string id
through `web::load_theme() -> Option<String>` / `web::save_theme(&str) -> bool`,
backed by JS `dom_load_theme(outPtr, outCap)` (length query with `(0,0)`) and
`dom_save_theme(idPtr, idLen)` (rejects unknown ids, returns 0/1; sets
`documentElement.dataset.theme`, key `cauce.theme`). CSS presets live in
`cauce.css` (`:root[data-theme="sepia|nord|high-contrast"]`). Tests: `theme.rs`
unit tests + `crates/cauce-cli/tests/theme.test.ts` (installs a fake
`document.documentElement.dataset` + localStorage Map).

M3 is complete: config/schema editor (`0e27919`: `Config`
`ControlKind`/`FieldDescriptor`/`Schema::descriptors()`, `App::change` +
`on_change` + `data-cauce-change`/`cauce_change` + `dom_read_value`, Settings
view in the template) and asset uploads (`012acf9`: `POST /api/assets` multipart
or raw with size limit/type allowlist/safe-name sanitization, `GET /api/assets`,
`/assets/<name>` static, `startServer({assetsDir, maxUploadBytes})`; Rust
`cauce::asset::{upload, upload_raw, UploadError}` + `net::request_bytes`). M4
(reference scale) is underway: `examples/bench` (workspace member; run
`cargo test -p bench --test benchmark`) builds the World-Conquest reference
workload (R regions × U units, default 1,000 × 50 = 50,000 instances) and prints
`frame_build_ms` for 1k/10k/50k (~0.46 ms at 50k); the regression test asserts
counts and a generous time budget and is registered in
`.github/workflows/verify.yml`. M4 status (all items landed and merged into
`main`): `MAX_INSTANCES` raised to 100,000 with byte-identical bulk
little-endian packing (`pack_instances`/`pack_matrix`); hardware browser matrix
measured on Chrome/Safari with WebGPU preferred when `navigator.gpu` yields an
adapter and explicit WebGL2 fallback (`?renderer=webgl2|webgpu`); per-system
Cargo features (`audio`, `storage`, `net`, `rooms`, `asset`, `i18n`, `theme`,
`controls`, `config`, `accounts`, `persist`, `shell`, `validate`, `version`)
with `dev-server.ts` marker stripping (`@cauce:if`) so disabled systems vanish
from wasm and server output; and `examples/conquest`, the World-Conquest-style
port measured against the harness budgets. Known boundaries left in
`docs/TODO.md`: physical mobile hardware validation (no physical device on this
Mac — record the limitation, never fabricate timings), Safari frame timing needs
an unlocked screen (rAF pauses when hidden), and the bare `bunx cauce` naming
channel is deferred.

Production server (M3, landed): the emitted `dist/server.ts` runs directly under
Bun (`bun dist/server.ts`) — `import.meta.main` entry reads `PORT`, `HOST` and
optional `CAUCE_DATA_DIR`, serves `dist/` statically with correct MIME types and
an opt-in SPA fallback to `index.html` for extensionless routes, wires
`FileStore` when `CAUCE_DATA_DIR` is set (else `MemoryStore`) and prints a start
line. `startServer({root, port, http, ws, fallback})` is unchanged for tests;
there is no `cauce serve` subcommand. Tests:
`crates/cauce-cli/tests/prod-server.test.ts` (registered in
`.github/workflows/verify.yml`) plus asserts in
`crates/cauce-cli/tests/build.rs`.

Persistence (M3, landed): `dev-server.ts` has a `Store` abstraction with
`MemoryStore` and `FileStore` (JSON, atomic temp+rename in `dataDir`, loaded on
start), `get/set/delete/list(prefix)`, exposed as `server.store` via
`startServer` options `store`/`dataDir`. Above it the loop added `/api/store`
routes (`GET`/`PUT`/`DELETE` + prefix listing, validated with the `validate`
schemas, gated on `persist`+`net`+`validate`), `--data-dir` plumbing for
`cauce dev` and the emitted dev/production entries plus `CAUCE_DATA_DIR`, and
optional `cauce::persist` client helpers
(`store_get`/`store_set`/`store_delete`/`store_list`) over `cauce::net`;
`FileStore` stays single-writer (documented, no cross-process lock). Rust side
`crates/cauce/src/persist.rs`: `RecordId`, versioned `Snapshot` JSON envelopes
(hand-rolled, dependency-free), `migrate` hook, save-slot helpers over
`cauce::storage` with native no-op fallback; tests in `persist.rs` and
`services.rs`.

## Request validation (M3, landed)

`crates/cauce-cli/runtime/dev-server.ts`: `validate(schema, value)`
(hand-written, no deps; flat object schema
`{field: {kind: 'string'|'number'|'boolean'|'object'|'array', required?, min?, max?, pattern?, enum?}}`
→ `{ok, errors}`) and `readJsonBody(request)`; an `http` route may declare
`body` schema and a bad body gets `400 {errors}` while a valid body is forwarded
intact. Rust mirror: `crates/cauce/src/validate.rs` (`Value`,
`validate_required/text/number/bool/choice/len/object/array`) exported as
`cauce::validate`. Trimmed on purpose: flat schema only, no nested schemas.

## Versioning (M3, landed)

`crates/cauce/src/version.rs`: `BuildInfo`, `Semver`, `compare_semver`,
`check_bundle`; `crates/cauce/build.rs` bakes the commit into
`CAUCE_BUILD_COMMIT`. Bridge `web::build_id` / `web::check_bundle` via
`dom_build_id` / `dom_check_bundle` (no native-op fallback).
`crates/cauce-cli/src/build.rs` emits `version.json`,
`<meta name="cauce-build">`, and includes the build id in the PWA precache and
cache name. `check_bundle` only compares against the id that was served — no
fetch, polling or async watcher.

## Accounts & roles (M3, landed)

`crates/cauce/src/accounts.rs`: `Role {Guest, User, Admin}` + `Capability`
checks, `Account`, `Session`, `AuthError`,
`Auth::{register, login, logout, verify, authorize}`. `dev-server.ts` adds
`Auth`, `authRoutes` (`/api/auth/register|login|logout|me`), `bearerToken`,
`requireRole`, `roleAllows`, `hasRole`, `publicAccount`; default role on HTTP
register is `User` (admin only via `Auth.register(..., "admin")` in code).
Server password hashing is **done**: `dev-server.ts` stores
`Bun.password.hashSync(password, { algorithm: "argon2id" })` and verifies with
`Bun.password.verifySync`; a stored hash not starting with `$argon2id$` (legacy
`fnv1a64$…`) throws `AuthError("invalid_credentials")` — there is no fallback to
the placeholder. The Rust `accounts.rs` FNV-1a mirror stays for in-wasm tests
(never real server passwords). Session tokens are signed `v1` HMAC-SHA256 tokens
(account id, role, issued-at, expiry, nonce) with tamper/expiry/revocation
tests, mirrored in the Rust `accounts.rs` — verify the code at HEAD before
describing the security model. Tests: `dev-server.test.ts` (salted argon2id
hashes, wrong password, legacy hash rejection) + Rust unit tests.

## Rooms / lobby (M3, landed)

Server side: `dev-server.ts` exposes a `Rooms` class (join, leave, broadcast to
all, broadcastOthers, members, rooms, auto-leave on socket close) via
`server.rooms` and `socket.data.rooms` so ws routes need no bookkeeping of their
own. Rust side: `crates/cauce/src/rooms.rs` (`RoomId`,
`RoomMessage::{Join, Leave, Members, Broadcast}`, JSON-lines encode/decode,
helpers over `cauce::net`, native no-ops). Tests: `dev-server.test.ts` covers
join, broadcast, leave-on-close, member listing and two-room isolation; Rust
unit tests in `rooms.rs`.

## i18n (M3, landed)

`cauce::i18n::Language` (`En`/`Es`, `ALL`, `code()`, `from_tag()` primary-subtag
parse, `negotiate()` over preferred tags, `toggle`, `load()`, `save() -> bool`)
plus `i18n::Text { en, es }::get(language)` for bilingual pairs. Bridge:
`web::load_language() -> Option<String>` via
`dom_load_language(outPtr, outCap) -> len` (length query with `(0,0)`),
`web::save_language(code) -> bool` via `dom_save_language(codePtr, codeLen)`
(rejects unknown codes, persists `cauce.language`, sets `documentElement.lang`,
returns 1/0); native no-ops. Tests: `i18n.rs` unit tests,
`crates/cauce-cli/tests/i18n.test.ts`, native no-op in `services.rs`. Build-time
`cauce-build::render_labels` generates `Labels::for_language` from `i18n/*.json`
(missing or unsupported catalog = build error). Bun tests must be registered in
`.github/workflows/verify.yml` — a new test file that is not listed there runs
only locally.

## Config & schema (M3, landed)

`cauce::config`: `Config`, `Schema`, `Field`, `FieldKind`, `Value`,
`ConfigError`; layering is defaults < stored < runtime patch, with validation
and `key=value` / JSON serialization. Persists `cauce.config` in localStorage
through `web::load_config` / `web::save_config` / `web::reset_config` backed by
JS `dom_load_config` / `dom_save_config` / `dom_reset_config` (same out-buffer
protocol as themes/i18n). Typed preferences cover theme id, language code, and
control overrides; `controls.rs` gained `Controls::from_raw` / `to_raw` plus key
validation. Tests: `config.rs` unit tests, native no-ops in `services.rs`,
`crates/cauce-cli/tests/config.test.ts` registered in
`.github/workflows/verify.yml`.

## Controls remapping (M3, landed)

`cauce::controls::Controls` — `load()`, `rebind(index, code) -> bool`
(persists), `reset()`, `get(index) -> Option<&'static str>`,
`resolve(InputMap<M>) -> InputMap<M>`. Storage key `cauce.controls`, format
`index=KeyCode;index=KeyCode`; codes must be in the `KNOWN` whitelist in
`controls.rs` (add new key codes there — `Input::Key` is `&'static str`, so
remaps can't carry owned strings). `InputMap::rebind_keyboard` is `pub(crate)`
and only rewrites `Input::Key` bindings. The generated app template wraps its
`input()` map in `Controls::load().resolve(...)`.
