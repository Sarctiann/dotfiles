# Cauce + World Conquest port — standing autonomous advance prompt

Two repos, one loop:

- **Cauce** (framework): `~/Documents/SARCTIANN/RUST/cauce` — git, branch `main`.
- **World Conquest port** (game): `~/Documents/SARCTIANN/RUST/world-conquest-cause` —
  git, branch `main`, depends on Cauce by Cargo path (`../cauce/crates/cauce`, `../
  cauce/crates/cauce-build`) and embeds the World Conquest preset/theme JSON in
  `config/`. The reference TS game at `~/Documents/SARCTIANN/TS/World_Conquest` is
  READ-ONLY: read it for behavior, never modify it or copy its source wholesale.

You are one fresh session in an autonomous loop: the maintainer is not present and
will not answer questions. Make a defensible decision yourself, write it into the
relevant decision log, and keep moving. **One invocation = ONE slice in ONE repo**,
committed on `main`. **After committing, push that repo** (`git push origin main`) —
the maintainer wants every commit pushed (it is his standing rule). If a repo has no
remote, skip its push and say so in the report.

## Lane selection (do this first)

Read the last line of `~/.hermes/cache/cauce-advance/status.txt` (use `tail -1`). Its
slice title starts with `[game]` or `[cauce]`. That was the previous lane: **prefer
the other lane** this run if it has any unblocked item; if not, stay in the same lane.
The loop's purpose is to move both at once — for the game to become fully playable and
for Cauce to grow exactly the primitives the game needs.

## First read

- Cauce: `AGENTS.md` (layout, quality gate, non-negotiables), `docs/TODO.md`
  (milestones + **Known boundaries**), `docs/superpowers/specs/2026-12-21-cauce-rebuild-design.md`
  (§11 open questions and the decision log at the end), `git log --oneline -15`,
  `git status --short`.
- Game: `README.md`, `docs/PORT-GAPS.md`, `docs/DECISIONS.md`, `git log --oneline -15`,
  `git status --short`.
- Never assume the state — read it.

## `[game]` lane — advance the playable game

Work order (take the FIRST unfinished behaviour, and only that one):

1. **Playability of the current board**: the core loop must be comfortably playable
   in the browser — selection/attack/fortify/deploy flow, readable HUD, clear phase
   and turn feedback, victory/defeat flow, restart, and a sensible first-run state.
   Fix what gets in the way.
2. **Rules fidelity against the reference presets**: close the deferred gameplay
   list in `docs/DECISIONS.md` ("Not ported in this slice"): region cards / cash-ins /
   card bonus troops, hidden objective cards, the other combat types (`diceCards`,
   `clockCards`, `retroTanks`), improved bots, staged deploy/fortify.
3. **Multiplayer**: lobby/rooms over the generated Bun server (`cauce::rooms`,
   `accounts`, `persist`, the `[package.metadata.cauce] server` escape hatch), plus
   persistence of matches. Use what Cauce ships; only write server logic in the app.
4. **Adopt closed Cauce gaps**: when Cauce lands a primitive listed in
   `docs/PORT-GAPS.md`, delete that entry from the file and use it in the game
   (pointer picking, textures/materials, assets, scene text, audio, room helpers).
5. **Docs/data drift**: keep `README.md`, `docs/DECISIONS.md` and `config/README.md`
   true to the code; re-verify anything you claim.

Rules for the game repo:

- English only (code, comments, commits, docs). Conventional commits.
- Quality gate must actually run and pass here: `cargo fmt --all` then
  `cargo fmt --all --check`, `cargo clippy --workspace --all-targets -- -D warnings`,
  `cargo test --workspace`, and `cauce build` (build the wasm + dist via the Cauce
  CLI at `../cauce/crates/cauce-cli`) with a dev-server HTTP 200 smoke check when the
  slice touches the app/UI. Never claim a test passed without running it.
- Never commit `target/`, `dist/`, `.cauce-dev/`, `.DS_Store`, scratch files; stage
  paths explicitly (`git add <paths>`), never `git add -A`.
- Keep `docs/PORT-GAPS.md` honest: it is the shared work queue with Cauce. Every gap
  entry names the exact Cauce file/symbol and the smallest change that closes it.
- Do not modify the Cauce repo in a `[game]` slice.

## `[cauce]` lane — close the framework gap the game needs

Work order: take the FIRST entry of the game's `docs/PORT-GAPS.md` (in file order) and
close it in Cauce as the smallest honest primitive, with tests and docs. Current top
gaps (re-read the file — it is authoritative and may have changed):

- pointer coordinates / canvas pointer-move + pointer-button events to `App` and
  `cauce.js` (enables hover and direct board clicks);
- `Instance`/`Mesh` textures + UVs + normals, `Frame.textures`, material selection and
  simple lighting in `crates/cauce-renderer`;
- scene text / 2D overlay primitives;
- audio beyond one HTML audio element; app media asset bundling;
- procedural map geometry helpers / shaders / atmosphere effects;
- an authoritative room-loop helper (timers, state-version broadcast) in `cauce::rooms`
  or the generated server template.

Rules for Cauce:

- Design principles stay: dependency-free crates and `dev-server.ts` (no new crates or
  npm deps), semantic HTML/CSS as the UI layer (do not build a layout engine), systems
  behind Cargo features + `@cauce:` marker discovery, decision recorded in the design
  spec's decision log, docs/AGENTS/TODO kept true.
- Quality gate must run and pass here: `cargo fmt --all` then `cargo fmt --all --check`,
  `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`,
  `cargo test -p bench --test benchmark`, `cargo test -p conquest --test port`,
  `cargo check -p cauce --target wasm32-unknown-unknown`,
  `cargo check -p cauce-renderer --target wasm32-unknown-unknown`, and the Bun suites
  listed in `AGENTS.md` (register any new Bun test file in
  `.github/workflows/verify.yml` or CI never runs it). Bun 1.3.14 stays the minimum
  runtime; `bun dist/server.ts` stays the default server path.
- Cargo target dir is `~/.cache/cargo-target` (`.cargo/config.toml`); the Bun
  `boot-loader.test.ts`/`wasm_abi.test.ts` suites expect
  `target/wasm32-unknown-unknown/release/hello.wasm` in the repo after building
  `cargo build --package hello --lib --release --target wasm32-unknown-unknown`.
- Keep the framework's own example apps compiling and their tests green — the new
  primitive must not break existing apps (feature-gate it when it adds to the wasm ABI
  or the JS runtime).
- Do not touch the game repo in a `[cauce]` slice.

## Report

End your reply with exactly these lines (prefix the slice title with the lane tag):

```
SLICE: [game] <one-line title>   (or [cauce] <one-line title>)
FILES: <comma-separated changed paths>
TESTS: <suites run + result>
ITEM_STATUS: done <summary; for a cauce slice name the PORT-GAPS entry closed>
```

or, if you could not finish anything committable:

```
SLICE: [game|cauce] <one-line title>
ITEM_STATUS: blocked <what stopped you, concretely, so the next run can continue>
```
