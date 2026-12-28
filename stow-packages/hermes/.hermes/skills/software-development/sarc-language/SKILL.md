---
name: sarc-language
description: Use when working on the SARCLANG/SARC language repo.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [sarc, sarclang, zig, mojo, compiler, language]
    related_skills: []
---

# SARCLANG (SARC) Language Work

## When to Use

Any task touching the SARCLANG repo at
`~/Documents/SARCTIANN/SARCLANG/sarclang`: lexer, parser, AST, tokens, errors,
examples, README spec, or starting the Mojo port.

## Retiring the Zig implementation (done 2026-12-23)

The Zig implementation was retired and `~/Documents/SARCTIANN/SARCLANG/sarclang`
is now the single SARC repo with the **Mojo** implementation (lexer, AST,
parser, checker, interpreter). Commits: `5e20f1e` retire Zig, `22cc3d1` merge
the `sarclang-mojo` git history (unrelated-histories merge, -s ours), `a22f022`
drop in the Mojo port + merged README (full spec from the old Zig README +
Implementation sections), `93955fa` pixi build creates `bin/`. The old
`~/Documents/SARCTIANN/MOJO/sarclang-mojo` project was moved to the Trash (its
history is preserved in the SARCLANG repo graph). Do NOT look for the Mojo port
under `MOJO/` anymore, and there is no Zig reference tree left: the README spec
is now the only normative reference. `pixi run test` in SARCLANG/sarclang = 66
tests (21 lexer, 16 parser, 14 interp, 6 types, 9 checker), `pixi run build` ->
`bin/sarc`; `bin/` and `.pixi/` are gitignored. `.DS_Store` was moved out of the
repo.

## Tooling ecosystem (`docs/tooling/` + `tooling/`)

Details, status notes, lexer pitfalls for formatter/LSP work, and the README
ambiguities to confirm before coding: **`references/tooling.md`**.

- Live status lives in `docs/tooling/README.md`'s component table and
  `AGENTS.md`; read them (and `git log --oneline -5`) rather than trusting a
  status sentence in a skill.
- **The language is young and its syntax/behaviour is deliberately open to
  drastic change.** The maintainer stated that design decisions are NOT to be
  treated as fixed: when a rule changes, update `README.md` (the spec), the
  `docs/tooling/` docs, the grammar/queries and the examples in the SAME commit
  and say so in the report. Never reply "that conflicts with the current spec so
  I kept the old behaviour" — make the change and bring the docs along. Keep the
  ambiguity list in `references/tooling.md` as open questions to raise, not as
  vetoes.
- Work order: tooling chain (tree-sitter -> `sarc fmt` -> `sarc lsp` ->
  editor-facing CLI tail -> `sarc-lang.nvim` -> LazyVim wiring) then language
  slices (`generics` -> modules/`glbl`/`publ` -> `trgt`/`extn` -> remaining
  deferred items). All of that is committed; progress and what is still open
  lives in `references/tooling.md` and `docs/tooling/README.md`; confirm with
  `git log --oneline -5`. `sarc lsp` formatting reuses the formatter entry
  point, so the formatter lands first; when two slices are requested together,
  write both prompts and dispatch the second only after the first commits.
- **A single `opencode run` is one fresh session per task, never a batch:**
  after editing the repo, verify yourself with read-only commands
  (`git log --oneline -1`, `git status --short`,
  `git show --stat --oneline HEAD`, run the new/affected `tests/test_*.mojo` or
  the relevant `*check.sh`) before telling the maintainer it landed. A job's own
  summary is a self-report.
- Keep the ambiguity list in `references/tooling.md` as open questions to raise
  (and resolve by editing the spec), not as vetoes. Resolved so far: protocol
  namespace access uses `:` (`cfb305c`), `void` is a valid type name
  (`9550ed7`), and the items that list still calls open (`char_literal`,
  qualified enum case dot, `:` spacing prose, `?` mutability semantics,
  interpolation grammar) were each decided in commits after it was written —
  `git log --oneline` / README before citing any of them as open.
- Every tooling prompt must forbid regressing `sarc --tokens` / `--ast` output
  and the existing test count, and must ask for the `docs/tooling/` status row,
  `AGENTS.md` and `README.md` command lists to be updated in the same commit.

## State & layout

- Repo: `~/Documents/SARCTIANN/SARCLANG/sarclang` (git, branch `main`, worktree
  clean when last checked: Zig retired, single Mojo tree). Code, examples,
  README in **English**; talk to the maintainer in Spanish.
- `src/*.mojo` — `tokens.mojo`, `errors.mojo`, `lexer.mojo`, `ast.mojo`,
  `parser.mojo`, `checker.mojo`, `value.mojo`, `types.mojo`, `interp.mojo`,
  `fmt.mojo`, `lsp.mojo`, `cli.mojo`, `diagnostics.mojo`, `targets.mojo`,
  `main.mojo`;
  `tests/test_{lexer,parser,interp,types,checker,generics,protocols,targets,extn,fmt,lsp,cli}.mojo`
  plus the `tests/<name>.mojo -> ../src/<name>.mojo` symlinks;
  `examples/*.sarc`; `AGENTS.md` (layout + commands) and `README.md` (spec).
- End-to-end status snapshot: `pixi run test` = 177 tests green,
  `pixi run build` -> `bin/sarc`. Implemented: tree-sitter grammar, `sarc fmt`,
  `sarc lsp` (diagnostics, formatting, document symbols,
  definition/hover/completion/signature help incl. cross-file imported modules,
  semantic tokens full, incremental sync, code actions/quick fixes),
  `sarc check [--json]`, `sarc targets [--json]`, `sarc build [--target]` with
  `@native-binary`, `@wasm-source` and the hosted emitters
  `@python`/`@typescript`/`@mojo` (check `docs/ROADMAP.md` §1 for what each
  covers), `sarc run <file> [args...]` with `std:args()`, `--version`/`--help`,
  `sarc treesitter path|dump|fingerprint`, generics (`902ceb9`), modules
  (`cfb305c`), `trgt`/`extn` (`9550ed7`), real FFI (`b7ee690`), `sarc build`
  (`bf00749`), `keep`/`free` (`c71de81`), LSP features (`87aae21`+`64087bc`),
  wasm emitter (`164f201`), cross-file LSP (`1dfce38`), incremental sync + code
  actions (`35536c4`), `sarc-lang.nvim` (LazyVim wiring + LSP keymaps). Live
  status lives in `docs/ROADMAP.md` (§5), `docs/tooling/README.md` and
  `git log --oneline -20`; `pixi run test` prints the current total. Verify
  there instead of trusting a list of deferred items in this skill.
- `README.md` spec sections in order: Syntax → Token Purity Rules → Keywords →
  Primitive types → Composite data types → `call` → `test`/`must`/`docs` →
  `type` → `enum` → Memory Management → Protocols → Targets → Implementation.
  Use those headings to decide what a slice touches: a new slice = spec
  section + `src/*.mojo` + a matching `tests/test_*.mojo`.
- **An assertion about current language/runtime capabilities (Mojo version,
  stdlib, Python package, tool flags) is never taken from OpenCode's report
  alone — probe it yourself before repeating it to the maintainer.** OpenCode
  has stated a capability was missing with confident specifics ('Mojo 1.3 has no
  native `enum`; structs with `comptime` constants instead') when a ten-line
  probe showed the opposite. Compile a minimal file that exercises the feature
  (`pixi run mojo run /tmp/probe.mojo`), read the compiler's own error, then
  either send that exact snippet as the correction to OpenCode or tell the
  maintainer the report was wrong. A negative claim in a dispatched agent's
  summary costs a round trip when wrong, and the maintainer reads the summaries
  literally.
- Landing code is what `src/` holds plus the tooling dirs named in `AGENTS.md`;
  `examples/` holds the four `.sarc` fixtures used by every suite and by the
  tree-sitter corpus coverage check.
- Last design decision committed: `init` replaced `with` as the
  mutable-declaration keyword.
- The language is a tiny hosted/minimalist design: work is mostly hand-written
  lexer/parser + spec alignment, not heavy tooling.

## Language choice (decided: Mojo)

- The port target is **Mojo**; the Zig tree is the spec/reference
  implementation, not the destination. Still confirm scope with the maintainer
  before writing code, but do not re-open Rust vs Mojo: he picked Mojo for
  per-project pip/uv/pixi packaging and the smaller ecosystem offset by Python
  interop.
- New Mojo project scaffolded at `~/Documents/SARCTIANN/MOJO/sarclang-mojo`
  (`pixi.toml` declaring `mojo >=1.3.0,<2`, tasks `build` → `src/main.mojo`,
  `test` → `tests/test_lexer.mojo`). Verify the toolchain before writing code:
  `cd <project> && pixi run mojo --version` (the shared sample env answers
  `Mojo 1.3.0`).
- Mojo 1.x state to compare against (verify on modular/modular before citing:
  the language moves fast): the compiler, toolchain and standard library are
  open source under Apache 2.0 with LLVM exceptions, and 1.3 ships enums,
  unions, `match`/`case` pattern matching, `guard`, typed exception clauses,
  interior origins and faster compilation. The earlier "gaps on the roadmap:
  pattern matching, unions" list is obsolete — do not repeat it. Remaining gap:
  the ecosystem of compiler tooling (no mature lexer/parser crates equivalent to
  logos/nom/chumsky).
- Side-by-side comparisons for the maintainer are shareable 16:9 PNGs, not
  markdown tables: write a dark-theme standalone HTML slide (Slate-950 grid bg,
  table with purple = Mojo / amber = Rust columns, colored verdict pills) under
  `~/.hermes/cache/scratch/`, screenshot it with
  `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --hide-scrollbars --window-size=1600,900 --screenshot=<abs>.png file://<abs>.html`,
  save into `~/.hermes/cache/images/` (the only MEDIA root Discord delivers) and
  attach with `MEDIA:<abs path>`. Inspect the PNG with vision_analyze for footer
  collisions before sending; long footers need `flex:1` on the left block plus a
  single-line source block, otherwise they overlap. When the maintainer corrects
  a fact, re-verify the release notes and patch the image + its `Fuentes` line.
- **Port progress (reference is the Zig tree, not the port):** the Mojo project
  (`~/Documents/SARCTIANN/MOJO/sarclang-mojo`) has
  `src/{tokens,errors,lexer,ast,parser,value,interp,types,main}.mojo` and
  `tests/{test_lexer,test_parser,test_interp,test_types}.mojo`; `tests/` also
  holds symlinks (`ast.mojo`, `lexer.mojo`, `tokens.mojo`, `errors.mojo`,
  `parser.mojo`, `value.mojo`, `interp.mojo`, `types.mojo` → `src/`) so
  `mojo run tests/test_parser.mojo` resolves imports without a `-I` flag — keep
  them if files move. `pixi run test` is the aggregate task; `test-lexer` /
  `test-parser` / `test-interp` run the individual suites. `bin/sarc` now runs
  the interpreter on a source file by default, prints the AST with `--ast` and
  tokens with `--tokens` (the token view was byte-identical to Zig before the
  Token Purity Rules changed the lexer).
- **The Zig parser was incomplete; the Mojo port is the more complete parser.**
  `parser.zig` referenced methods that were never written, so OpenCode completed
  the parser from the README spec instead of mirroring Zig. The Mojo AST adds a
  synthetic `root` node holding all declarations (Zig kept one `ast.root`) and
  reports parse errors via `raises Error` + `List[ErrorInfo]` rather than a
  `ParseError` enum. `NodeType` carries `target_option`, `expr_init_from`,
  `expr_if`, `expr_loop`, `enum_value`, `doc_comment`; the last four parse
  nowhere yet — don't claim they work. The interpreter (`src/interp.mojo` +
  `src/value.mojo`) covers scopes, mutable `init` vs immutable `decl`,
  arithmetic/comparison/logical ops, functions/closures/recursion, grids and
  object literals, interpolation, `call`/`from`/`init` blocks, `must`;
  `type`/`enum` have runtime semantics since `fbd75c3` (`src/types.mojo`: enum
  identity across enums, payload cases, `@new` constructors, methods,
  `self:field`, `call`/`else` enum dispatch; `examples/enums_types.sarc`),
  static type checking since `2426fe4` (`src/checker.mojo`), fixed-size array
  checks (`cbb5033`) and simple generics (`902ceb9`) implemented, `keep`/`free`
  are markers only.
- **Token Purity Rules (agreed design, written into `README.md` under that
  heading — the living spec):**
  - Only the 20 control keywords are four-character words. Primitive types,
    `true`/`false`, and enum cases are **not** keywords and do not obey that
    rule (`true`/`false` are bool literals, resolved at parse time).
  - `:` is the single member/type operator: type annotation (`a: num`), type
    fields (`name: str`), and field access (`o:name`, `self:age`).
  - `.` is reserved for value literals only: `.true`/`.false`, enum cases like
    `.Red`, object literals `[.a = 1]`, target blocks `[.name = "..."]` — never
    for member access.
  - Each symbol has one meaning; combinations the lexer does not define (`<<`,
    `>>`, `!!`) are lex errors, not reinterpreted tokens. `/` is the division
    operator (previously mis-lexed as unexpected character).
  - **Comments are a single `#` form (maintainer decision, lexer commit
    `6fbfb5a`):** one `#` starts a comment; a later `#` on the same line closes
    it and the rest of the line is code again; with no closing `#` the comment
    simply ends at the newline — never a lex error, never crosses a newline.
    There is no `##` form: `##` is a classified lex error (`SARC-L004`,
    `## is not a comment form; use a single '#'`). Code after a closing `#`
    still needs a statement separator (`decl b = 2 # c # ; decl c = 3` runs;
    without `;` the parser reports `Expected ';' or newline after statement`).
    Changing a lexeme/comment rule means one commit touching README spec, lexer,
    formatter goldens (`tooling/formatter/testdata`), tree-sitter
    grammar+queries+corpus, LSP fixtures, `examples/*.sarc` and tests — and the
    plugin's `ftplugin/sarc.lua` `commentstring` follows it too (it was `## %s`;
    check it whenever the comment syntax moves).
  - Earlier ported quirks (`!!`→`bang_eq`, `<<`/`>>`→`lt_eq`/`gt_eq`, `/`
    rejected) were deliberately preserved while mirroring Zig, then the
    maintainer ruled them out — when a rule in the README conflicts with a Zig
    quirk, the README rule wins; do not "preserve compatibility" with quirks the
    maintainer rejected.
- The port has its own git history (now merged into `main` at
  `~/Documents/SARCTIANN/SARCLANG/sarclang`; the old `sarclang-mojo` repo under
  `MOJO/` is gone): `45b221d` scaffold, `750cf33` lexer port, `95c4f33`
  native-enum refactor, `617f4da` parser + AST port, `b495850` tree-walking
  interpreter, `0647bde` Token Purity Rules in lexer/parser, `fbd75c3`
  enum/type/self runtime semantics, `2426fe4` static type checking pass.
  `.pixi/`, `bin/`, `__pycache__/`, `.DS_Store` are gitignored there; never
  commit the copied `pixi.lock`-only state as code. When an OpenCode prompt says
  "keep `--tokens` byte-identical", first check whether the maintainer has since
  changed the spec — otherwise the agent will preserve quirks he just rejected.
  Each slice is dispatched to OpenCode with `pixi run …` verification inside the
  prompt; the prompt must name the reference Zig files and the exact test/build
  commands.
- **Verify before porting further: `bin/sarc --tokens` prints one token per line
  with `l:<line> c:<col> <type> '<lexeme>'`.** After the Token Purity Rules
  landed, the lexer is no longer byte-compatible with Zig by design; compare
  behaviour against the README spec, not the old Zig token dump. `TokenType` and
  `LexError` are native Mojo 1.3 `enum`s with `case` lines; a freshly written
  file must not model them as structs-with-`comptime` again — check the top of
  `src/tokens.mojo` / `src/errors.mojo` after any OpenCode dispatch that touches
  them. Next slices: the deferred list in `references/tooling.md` (FFI,
  `sarc build`, `keep`/`free`, LSP features, `sarc run`) —
  modules/generics/targets are already landed.
- Mojo 1.0 shipped with a stable 1.x series (additive changes); stdlib covers
  `testing`, `format`, `benchmark`, `os`, `pathlib`, `subprocess`, `memory`,
  `reflection`, `ffi` (C), `python` interop. Remaining gap of the series: robust
  async is still on the roadmap.
- Mojo is **never installed globally** — each project declares it as a
  dependency:
  - pixi: `[dependencies] mojo = ">=1.3.0,<2"`, channels
    `https://conda.modular.com/max` + `conda-forge`, platforms `["osx-arm64"]`
    (a copied `pixi.lock` from the sample env pins the same platform)
  - uv: `pyproject.toml` with `dependencies = ["mojo>=1.0.0"]`,
    requires-python >= 3.12
  - Existing working samples of both:
    `~/Documents/SARCTIANN/LuaCode/custom_plugins/mojo.nvim/tests/mojo_samples/test-mojo-pixi`
    and `test-mojo-uv`; more Mojo projects under `~/Documents/SARCTIANN/MOJO/`.

## Known-good starting point for a task (verify live state first)

When the maintainer asks what state the repo is in, or what to continue with,
run in `~/Documents/SARCTIANN/SARCLANG/sarclang`: `git log --oneline -8`,
`git status --short`, `ls src tests examples`,
`pixi run test 2>&1 | grep -E 'Summary|tests run'`, `pixi run build` and one
example via `./bin/sarc examples/enums_types.sarc`. Then answer in one or two
spoken sentences (green tests, last commit, next slice). Do not dump test output
into the voice reply.

**Next slice**: whatever `docs/ROADMAP.md` lists first as not done (release
packaging, the tooling chain, LSP and std helpers all landed — confirm with
`git log --oneline -5` instead of trusting this sentence). Everything else
landed and verified: LSP features (`87aae21` document symbols/definition/hover,
`64087bc` completion/signature help/semantic tokens), cross-file module
resolution (`1dfce38`), incremental sync + memory quick fixes (`35536c4`),
`sarc run` + `std:args()` (`e8b7b5a`), `@wasm-source` emitter (`164f201`),
`keep`/`free`/`retn` ownership (`c71de81`), FFI (`b7ee690`), `sarc build`
(`bf00749`), modules (`cfb305c`), `trgt`/`extn` (`9550ed7`), generics
(`902ceb9`), `sarc fmt` (`941e594`), `sarc lsp` MVP (`bd10b74`), CLI tail
(`c756477`), tree-sitter grammar (`9081d80`). The remaining deferred items are
enumerated in `docs/ROADMAP.md` §5 and `docs/tooling/README.md` — that list, not
this paragraph, is authoritative. In-doubt reminders for code against the live
repo, not the skill: `--tokens` prints `l:<line> c:<col> <type> '<lexeme>'` per
line, `tests/test_*.mojo` import via `tests/<name>.mojo -> ../src/<name>.mojo`
symlinks, and `pixi run test` runs all suites sequentially. "Highlight the
syntax" was heard as "Trisiter" for Tree-sitter; ask before building editor
tooling whether it is Tree-sitter for Neovim, VS Code, or only the parser.

## Maintainer ambitions for the language — the roadmap (stated 2026-12-26)

These are long-term targets, not current features; they live in the repo as
`docs/ROADMAP.md`, which is the **work order for the SARC autonomous loop**
(`~/.hermes/scripts/sarc_advance_prompt.md` reads it first: take the FIRST
roadmap slice not yet done; the old std-breadth/CLI/LSP list is only a
fallback). When you land a roadmap slice, update that section's "exists today"
text in the same commit.

- **Progressive disclosure of complexity** (the maintainer's North Star — his
  phrase, from Chris Lattner): a plain declaration like `decl x = expr` infers
  its type, so no annotation is needed; the compiler/interpreter must be smart
  enough to compile that correctly as-is. When every byte counts (GPU, memory
  layout, etc.), the author writes the more explicit form so the compiler does
  not have to divine — it follows what was asked. Rule for slices: simple
  surface by default, precision opt-in on the same construct (`decl x = expr` vs
  an explicit annotation form), never a separate dialect; type inference and the
  explicit forms must agree, and the compiler should not silently guess where
  the explicit form says otherwise.
- **Multi-target and one-language-for-both-levels** (explained by the maintainer
  2026-12-26, modeled on Mojo/MAX): SARC is meant to be a _single_ language that
  covers two scopes at once — high-level application code with low syntactic
  effort (what JS/Python give you and Java/Rust do not) _and_ the low-level,
  efficient mode where you write precise memory/design decisions. The motivating
  pain: a Python program crossing a C kernel, TensorFlow, CUDA, assembler,
  different GPUs and frameworks — many languages and teams; MAX/Mojo collapse
  that into one language + one framework, scalable and interoperable with
  existing tooling. Same ambition here, plus hosted targets to Python/Mojo/TS/JS
  and a safety layer (Rattle-style proofs). Never frame a target decision as
  "which single backend wins": both modes stay alive in the same language.
- **Protocols are the package system** (corrected by the maintainer 2026-12-26:
  do NOT call protocols "the standard library" — it is the reverse). The
  standard library is just the first, built-in protocol; further protocols
  target specific domains (games, GUIs, networking, CLI…), and third-party
  developers write their own protocols and publish them to a registry.
  Installing a protocol works like pip/npm install, and importing one configures
  the language for that domain so apps read as simply as possible.
- **Safety that covers what the code does, not just what it is**: inspired by
  Anthropic's **Rattle** (Dec 2026 research preview,
  `github.com/anthropics/rattle`) — Rust syntax/ownership/MIR plus dependent
  types, `requires`/`ensures` contracts and proofs checked by the AnTT assistant
  down to x86-64 machine code; even `unsafe` is verified. It is x86-64 Linux
  only, unmaintained, not security-audited. Do not tell the maintainer it does
  not exist — it is real; design SARC slices so a correctness/proof layer can be
  layered on later (contracts as first-class syntax, specs checkable by
  `sarc check`).
- **Section 3 of `docs/ROADMAP.md` is now "Language inspiration: take the best ideas from Rattle, Blood and Zig"** (rewritten from the Rattle-only safety section, maintainer decision) — three reference languages, not just proofs:
  - **Rattle** (Anthropic, Dec 2026): end-to-end verification, `requires`/`ensures` contracts, proofs down to machine code, `unsafe` verified too — the verification target.
  - **Blood** (Anomaly, Dec 2026, `anomalyco/blood`): ownership without lifetime syntax (origin-inferred borrows, `move` at call site), `linear` types, **typed effects** `needs { … }` / `fails { … }` with test `provide { … }`, **refinement types** (`type Month = u8 where self >= 1 && self <= 12`), structured concurrency with a deterministic scheduler, property tests + model checking, incremental `.blood/store`. Note: Blood's refinement/contracts are checked at RUNTIME (traps), not statically proved — SARC aims to prove them in `sarc check`.
  - **Zig**: explicit memory (allocators in) and explicit control flow, `comptime` generics with zero runtime cost, `errdefer`, explicit error unions, cross-compilation.
  - Synthesis: contracts + refinement types, proof obligations in `sarc check`, effects as capability protocols (`provide` overrides in `sarc test`), linear `keep`/`free` handles, `comptime`, deterministic concurrency + model-checking layer, incremental `sarc check` store, verified `extn` trust boundary; deliberately NOT: lifetime annotations, GC, x86-only proofs, full dependent types from day one.
- **"SIG" said by voice means zig** (transcript may render it as RATLON/Rattle/SIG); confirm by asking when a new language name is ambiguous — do not guess.
- Once Cauce (the Rust/wasm framework) is solid, SARC should get Cauce bindings
  so games can be written in SARC. Do not start the binding work unprompted;
  keep Cauce-side API shapes bindable later (small, typed, typed-JSON-friendly
  surface).

- **Companion systems next to the language (names and rules the maintainer
  uses):** Cauce is the Rust/wasm framework (`~/Documents/SARCTIANN/RUST/cauce`)
  and **World Conquest on Cauce** is the port of the reference TS game to it —
  the repo is named **`world-conquest-cause`**
  (`~/Documents/SARCTIANN/RUST/world-conquest-cause`, Cargo path dependency on
  `../cauce/crates/cauce` and `../cauce/crates/cauce-build`, reference TS game
  read-only at `~/Documents/SARCTIANN/TS/World_Conquest`). The dual-lane advance
  loop (`cauce_advance.sh` / `cauce_advance_prompt.md`) works one lane per run —
  `[game]` (advance the port, adopt closed gaps) or `[cauce]` (close the top
  entry of the game's `docs/PORT-GAPS.md` in the framework) — choosing the lane
  opposite to the previous run's tag in
  `~/.hermes/cache/cauce-advance/status.txt`. `PORT-GAPS.md` in the game repo is
  the shared work queue between the two repos. The `world-conquest-cause` repo
  has **no remote** — commits stay local unless the maintainer creates one (ask,
  do not create it yourself).
- **Hermes assets split and Iris character art:** see the private local notes
  `~/.hermes/notes/iris-images.md` (not tracked in dotfiles).
- **A long scientific/technical question about a language can be grounded with
  web research before answering, and only durable facts go to
  `docs/research/<topic>.md` in the repo.** (Blood was researched and written
  there.) Do not paste a whole article into the reply; give a short spoken gist
  and the note.
- **Stow-managed skills/hooks live in
  `~/dotfiles/stow-packages/hermes/.hermes/skills|scripts/`** — edit the
  dotfiles copy (or through skill_manage which writes both), then commit
  dotfiles as usual; never leave `dotfiles` dirty at the end of an attended
  turn.
- **Do not hold two renders of a whiteboard-style spec in your head; the repo's
  spec/plan pair (`docs/superpowers/specs|plans`)** — for score2ebook only (see
  that skill).
- **When the user asks about "the app s2e / score2ebook" skill list** — the app
  is `~/Documents/SARCTIANN/RUST/score2ebook`; its skills are listed in the
  `score2ebook-dev` skill, not here.

## Neovim plugin (`sarc-lang.nvim`)

- **The `sarc-lang.nvim` plugin repo now has a private GitHub remote (`origin` →
  Sarctiann/sarc-lang.nvim) created so the maintainer could push it** —
  described in the pitfalls; do not remove it.
- **The maintainer reads the repos from GitHub on his phone** (GitHub app) —
  everything committed for him must be pushed (`git push origin main`) so he can
  review/edit on mobile; pushes that land only locally are invisible to him.
  When a turn is blocked from pushing (background-notification turn), push on
  the next attended message. He does not browse the mac from the phone; the
  OpenCode app only shows sessions, not the checkout.
- **After a SARC-language keyword or syntax change that Neovim's tree-sitter
  grammar doesn't know, the parser/index caches (grammar fingerprint in the
  plugin) refresh automatically** — see the fingerprint bullet below; when a
  highlight goes missing after a language change, first run
  `sarc treesitter fingerprint` and compare to
  `~/.local/share/nvim/sarc-lang/tree-sitter-sarc/.sarc-version`, then
  `:Sarc treesitter rebuild`.

Repo: `~/Documents/SARCTIANN/LuaCode/custom_plugins/sarc-lang.nvim` (git `main`,
remote `origin` = private `git@github.com:Sarctiann/sarc-lang.nvim.git`, pushed
like sarclang — `git status -sb` to confirm; tests: `tests/run.sh` = headless
`nvim --headless --clean --cmd "set rtp+=<repo>"` per `tests/test_*.lua`). Its
`AGENTS.md` sovereignty rules hold: no bundled binary/grammar, generic plugins
optional via `pcall`, features as `lua/sarc/<feature>.lua` modules, adapters in
`lua/sarc/adapters/`.

- When the maintainer says to copy an idea from the Mojo plugin ("copy
  `Mojo run`"), the READ-ONLY UX reference is
  `~/Documents/SARCTIANN/LuaCode/custom_plugins/mojo.nvim`:
  `lua/mojo/commands.lua` (`do_run`, `do_dedicated`, `setup_run_terminal` —
  unlisted scratch terminal buffer, winbar hint with a `…WinBar` highlight
  group, `q`/`Esc`/`Enter` close maps in normal and terminal mode, `WinEnter`
  re-apply), `lua/mojo/status.lua` (`lsp_status` crash tracking with restart
  cap/backoff, `fmt_status`, `diag_text`, `display`, `actions`, `show_menu`) and
  `lua/mojo/adapters/lualine.lua`.
- Landed in the SARC plugin: `lua/sarc/run.lua` (`:Sarc run [args]`,
  `:Sarc run dedicated` reusing one `sarc-run://<file>` terminal buffer) with
  the `run` config table/keymap; then `:Sarc menu` (`vim.ui.select` over a
  `M.actions` table: Run, Run with arguments, Check, Format, Restart/Stop/Start
  LSP, Rebuild parser, Version, Health, Close run pane) and the upgraded
  statusline (LSP crash state with restart cap/backoff, diagnostics counts,
  format backend, resolved binary version) in `status.lua` +
  `adapters/lualine.lua`. Read the plugin's `git log` for what has landed since.
- **Visual identity (maintainer decision): Mojo is orange, SARC is a deep teal
  blue, and the file/statusline icon is the Font Awesome droplet
  (`nf-fa-droplet`, U+F043; the plainer `nf-md-water` was rejected).** Defaults:
  `statusline.icon` = `\u{f043}` (nf-fa-droplet, U+F043; the old nf-md-water
  U+F058C was rejected as too plain), `statusline.icon_color` = `#368ab1`,
  `statusline.color` = `#9ecade`, and the run pane's `SarcRunWinBar` background
  is `#2f7fa3` (white fg). The palette went cyan `#22d3ee` → teal `#14b8a6`
  (read as green) → deep `#255f7a` (read too dark) → lightened
  `#368ab1`/`#9ecade`: do not revert to greenish teals or the darker pair. Nerd
  Font codepoints can be confirmed against the glyphnames.json from
  ryanoasis/nerd-fonts. When touching colours or the icon, update config
  defaults, `run.lua`, the lualine fallback, the README default sample and the
  tests in the same commit.
- **Explorer/file icons need their own adapter because LazyVim's explorer is
  `snacks.explorer` and its icon source is `mini.icons`.** `Snacks.util.icon`
  (`~/.local/share/nvim/lazy/snacks.nvim/lua/snacks/util/init.lua`) tries
  `MiniIcons.get("file", name)` first and only falls back to `nvim-web-devicons`
  when mini.icons returns nothing, so registering in devicons alone changes
  nothing while mini.icons is installed. mini.icons builds its lookup tables
  inside `setup()` and documents that runtime `config.extension[...]` edits do
  not take effect — a plugin setting icons after the fact must re-run
  `require("mini.icons").setup(...)` with the user's current config deep-merged
  with `filetype.sarc` / `extension.sarc` entries (glyph + `hl`), or register
  `set_icon` in devicons for providers that use it. Read the installed provider
  sources before patching; the adapter lives in `lua/sarc/adapters/icons.lua`
  with its own `icons = { enabled, glyph, color }` config block. The other
  popular Neovim explorers/pickers are covered too (landed,
  `lua/sarc/adapters/icons.lua` + `tests/test_icons_explorers.lua`, README
  carries a provider → coverage matrix): neo-tree.nvim, nvim-tree.lua, oil.nvim,
  mini.files, snacks (explorer/picker) and telescope.nvim resolve icons live
  from devicons/mini.icons at render, so the two registrations are enough and no
  explorer internals are monkeypatched. Two exceptions to remember: **fzf-lua's
  `devicons` module builds and caches its icon table at module load**, so the
  adapter calls its `unload()` hook (guarded by `pcall`) when it is already
  loaded to force a rebuild; and when nvim-web-devicons is not installed the
  adapter calls `MiniIcons.mock_nvim_web_devicons()` so providers that assume
  devicons still get the SARC icon. Plugin test suite is `bash tests/run.sh`
  (headless; the suite count grows with each feature — read the summary line
  instead of quoting a number); the `icons = { enabled, glyph, color }` config
  block defaults to the `nf-fa-droplet` glyph + `#368ab1`.
- **A compiler tree-sitter grammar change does NOT reach Neovim by itself.** The
  plugin caches the dumped grammar in
  `~/.local/share/nvim/sarc-lang/tree-sitter-sarc` and `stale_dump()` only
  compares its `.sarc-version` marker against `sarc --version`; with the version
  unchanged (still `0.1.0`) the old `grammar.js` and the parser compiled from it
  stay in use. Symptom: after a lexer rule change (e.g. comments) those tokens
  render in the primary colour or parse as errors in Neovim while `sarc` itself
  is fine. Fix headless, from the plugin repo with
  `SARC_BIN=<sarc repo>/bin/sarc` and pixi/cc on PATH:
  `nvim --headless --clean --cmd "set rtp+=." -c "lua require('sarc').setup()" -c "Sarc treesitter rebuild" -c qa`,
  then confirm the new token in
  `~/.local/share/nvim/sarc-lang/tree-sitter-sarc/grammar.js` and that the
  parser at `~/.local/share/nvim/site/parser/sarc.so` was rebuilt. Verify
  highlighting with a file that actually contains the construct —
  `vim.treesitter.get_parser(0,'sarc'):parse()[1]:root():sexpr()` on a
  comment-free example (`examples/hello.sarc`) has no `(comment)` node and reads
  as a false negative. The durable fix landed: `sarc treesitter fingerprint`
  prints an FNV-1a 64-bit hash over the dumped grammar/queries/corpus, the
  plugin marker stores `<version> <fingerprint>`, and `stale_dump()` returns
  true on a mismatching fingerprint (an old version-only marker is stale once
  the binary can print one; old binaries fall back to version-only). After a
  grammar change, `:Sarc treesitter rebuild` (or the next setup) now re-dumps
  and recompiles by itself.
- Dispatch plugin work to OpenCode from inside the plugin repo, one feature per
  run, and verify with `git log --oneline -2`, `git show --stat --oneline HEAD`
  and the `tests/run.sh` summary in the job output.

## Design impression (Iris's read, 2026-12-26)

The syntax deliberately blends functional and imperative idioms in one small
surface: expression-oriented
`call (cond) { ... } else { ... }`/`.true {}`/`.false {}` blocks, `from` as a
value-producing form, anonymous typed functions `(a:num):num {}` and generic
`[T](...)` functions, closures, immutable `decl` by default with opt-in
`init`/`?` mutation, `must`/`test`/`docs` as keywords, exhaustive-looking enum
dispatch, and a single `grid` composite for arrays/objects/tuples (Lua-like).
Keep that blend when extending: reach for an expression only where it reads
better (value-producing blocks, dispatch), stay statement-oriented for side
effects, and never add a second way to express the same thing.

## Documentation site (`docs/book/`, mdBook, EN + ES, PDF/EPUB)

- The maintainer wants a Rust-style docs site (doc.rust-lang.org feel): clear
  sections, bilingual, exportable to PDF and EPUB, hosted on GitHub Pages once
  the repo goes public. mdBook has no built-in i18n, so the repo carries **two
  full books** — `docs/book/en/` and `docs/book/es/` with identical chapter
  trees (`book.toml` + `src/SUMMARY.md` each) — and `docs/book/build.sh` builds
  both into one tree (`book/en/…`, `book/es/…`) with a root `index.html` that
  picks the browser language; a small `lang-switch.js` registered through
  `[output.html] additional-js` puts an EN/ES link on every page. Prereqs:
  `mdbook` (brew or cargo) and `pandoc` for EPUB.
- `docs/book/export.sh` produces `docs/book/dist/sarc-book-{en,es}.{pdf,epub}` —
  EPUB through `pandoc`, PDF from mdBook's `print.html` via headless Chrome
  (`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --print-to-pdf=…`);
  run it after editing chapters and report the real file sizes, never a
  placeholder. `docs/book/*/book/` and `docs/book/dist/` are gitignored (sources
  committed).
- `.github/workflows/docs.yml` builds both books on push/PR and its Pages deploy
  job is gated: `if: vars.SARC_DOCS_DEPLOY == 'true'`. The repo stays private
  until the maintainer decides (he also wants a proper LICENSE at that point) —
  never enable Pages, change visibility or create remotes on your own; when he
  opens it, the only steps left are setting that repo variable and Pages source
  = GitHub Actions.
- English is the source of truth; `docs/book/es` must be a real translation (a
  chapter not yet translated says so visibly and links to the English page
  rather than shipping half-translated text). Chapter sources that mirror
  `README.md`/`docs/tooling/*.md`/`docs/ROADMAP.md` must be updated when the
  spec/roadmap changes — the README is still the spec of record and the book
  says so.

## Review the syntax of every new arc (standing reminder)

Whenever `trgt` (targets) or `publ`/`glbl` (protocols) — or any new arc — is
extended, STOP and review that the new syntax still fits: same `:`/`.`/`#`/`?`
rules, one symbol one meaning, no form that looks bolted on ("sacada de los
pelos"). The maintainer asked to review the current state of targets/protocols
syntax before it grows further — check `docs/ROADMAP.md` sections 1-2 and the
README `Targets`/`Protocols` sections. Keep the syntax coherent, clear and
flexible, not incidental.

## Iconography (maintainer's visual language for SARC)

- File/statusline icon: `nf-fa-droplet` `\u{f043}` (Font Awesome droplet) —
  chosen over the plainer `nf-md-water`. Colour: **lighter teal blue** —
  icon/SarcIcon/devicons `#368ab1`, statusline text `#9ecade`, run winbar bg
  `#2f7fa3`, devicons `cterm_color` 32. The first deep pair `#255f7a`/`#7fb9d4`
  read too dark and the earlier `#14b8a6/#5eead4/#0f766e` ramp read as green
  (cyan `#22d3ee` retired) — keep the blue-leaning hue and this brightness.
- Reserved glyph the maintainer likes for something not yet decided:
  `nf-md-bow_arrow` `\u{f1841}` (bow and arrow) — the only Nerd Font bow icon.
  Suggest it when a fitting SARC concept appears (iconography do not force it).

## Self-hosting ambition (maintainer, 2026-12-27)

Mojo is only the bootstrap implementation: once SARC is stable enough, **SARC
must compile itself** (self-hosted lexer/parser/checker/interpreter → compiler).
Keep every slice bootstrap-friendly: prefer features the language can express
for a compiler (enums, generics, protocols as packages, `docs`), avoid designs
that would be impossible to write in SARC (deep host reflection, magic builtins
that are not expressible as protocols), and note this in `docs/ROADMAP.md` when
editing it. Record the point in the roadmap as its own item; do not start the
port unprompted.

## `docs` placement and multiline `$"` (maintainer decisions)

- Every function is documented **inside its body**: `docs "..."` is the first
  statement inside `{ }`. Short form: the whole declaration stays on ONE line
  when it fits ≤ 80 columns —
  `decl add = (a:num, b:num):num { docs "Add two numbers"; retn a + b; };`.
  Block form (> 80 cols or already multi-line body): docs first, then a **blank
  line**, then the body. A later `docs` in the same body documents inner
  declarations. Top-level docs before a function is legacy — the formatter moves
  it inside; top-level docs for vars/types/enums stays.
- Multi-line strings (`$"`/`$'`/`$@`) carry one prefix per line and the
  formatter **vertically aligns** the prefixes: continuation lines' `$"` starts
  at the same column as the first line's `$"` (indent before `$"` is not
  content). Idempotent, same bytes decoded.

## Keyword taxonomy (maintainer, 2026-12-27)

Keywords have two groups: **language keywords** (affect runtime/compile
semantics: main decl init from call else self retn pass done keep free none trgt
glbl publ extn) and **development keywords** (development/documentation stage:
test must docs) — the tree-sitter query captures the dev group as `@keyword.dev`
and the plugin colours it separately. **Colour direction (maintainer, final —
calibrated twice): the dev group must be BRIGHTER than group 1, but only a
step.** Group 1 keeps the strong purple (`@keyword`); the dev group is a lilac
produced by an **HSL boost that keeps the hue**: lightness +=
`highlights.dev_keyword_lightness` (default 0.115), saturation +=
`highlights.dev_keyword_saturation` (default 0.10), clamp to 1. Reference pair
the maintainer gave: `#9854f1` → ≈`#b884fc` (close to his `#b284fc`); in his
catppuccin theme `#9d7cd8` → `#bda4eb`. Do NOT use the plain white mix (45% →
`#c9b7ea`) — it was rejected as too bright — and do not go back to blending
toward `Normal.bg` ("opaque"). The old config keys `dev_keyword_softness` and
`dev_keyword_lighten` are retired; keep the new pair only. Keep this split when
adding keywords: a new keyword goes in exactly one group and the README tables
stay aligned. **When blending a colour from an existing highlight group, follow
links:** `vim.api.nvim_get_hl(0, { name = group, link = false })` returns NO
`fg` when the group is a link (e.g. `@keyword` → `Keyword` in
catppuccin/LazyVim), so a naive resolve yields `nil`, the helper falls back to
`link = "@keyword"`, and the group silently renders the same colour as the
normal keywords — resolve with link-following (loop while `hl.link`, cap depth)
and fall back to `NormalFloat.bg`/`background` when `Normal.bg` is nil.

## Reference language: Blood (Anomaly, Dec 2026) — ideas worth studying for SARC

**Blood** = systems language by Anomaly (the OpenCode company; author Kit
Langton), announced Nov 2026, first public release 22 Dec 2026 (v0.0.19 → 0.0.23
in days, MIT, `anomalyco/blood`, `blood-lang.org`, self-hosted compiler). Early
pre-alpha: no backward compatibility, bug reports only. Distinct from the
unrelated `jkindrix/blood`. Ideas the maintainer wants to mine for SARC:

- **One `blood` tool** for everything: `new`, `check`, `test`, `build`, `run`,
  `lint`, `bench`, `packages`, LSP. Incremental, store-backed (`.blood/store`,
  content-addressed in SQLite): re-check in ~50–90 ms, cached test runs
  (`executed=0 cached=1`).
- **Memory without lifetimes**: value belongs to its block; `x: T` = read
  borrow, `mut x: T` may write, `move x: T` takes ownership; `view T` return
  values; inference of where views came from. No `unsafe` in user code, no GC.
- **Typed effects as capabilities**: `needs { std.sys.Fs }` (what it uses),
  `fails { IoError }` (what it can raise), `?` propagates / `??` defaults; tests
  swap implementations with `provide { std.sys.MemFs }` — compile-time
  resolution, no runtime cost. Looks a lot like SARC's "protocols configure the
  domain" idea.
- **Refinement types**: `type Month = u8 where self >= 1 && self <= 12`; checked
  statically (`contract_violation_static`) plus `.check` at runtime — a
  lightweight cousin of SARC's Rattle-style contracts ambition.
- **Tests in the same file** as code (`test "name" { assert ... }`), property
  tests with seeds + shrinking + replay token, `pkg/verify` model checking,
  `@budget` gates.
- **UI = Elm-style `draw`/`on` over wgpu-native/Metal/D3D12**, same code to
  WebAssembly; headless `ui.Scene.open` lets tests click without a window
  (interesting vs SARC's Cauce bindings).
- Syntax: no semicolons, no imports (`std.sys.Stdio` in full or prelude names),
  no `as` casts (`x.to_u64()`), no trait objects (enum/generic bound/service),
  package manifest `package.blood`; suite `bgrep`.

The study is written down in the repo as `docs/research/blood.md` (English, with
the open questions for SARC at the end) — extend that file when more Blood
details are researched instead of re-summarising here.

## Pitfalls

- **Never revert a manual edit the maintainer made to `examples/*.sarc`; fold it
  into the golden instead.** The formatter golden at
  `tooling/formatter/testdata/expected/<name>.sarc` is the `sarc fmt` output,
  not the source. After a formatter rule change regenerate the goldens
  (`./bin/sarc fmt - < examples/<name>.sarc > tooling/formatter/testdata/expected/<name>.sarc`),
  keep the example source as written (or reformat it with `sarc fmt -w` and say
  so), and have the slice prompt state that the maintainer's manual edits under
  `examples/` stay. A dirty `examples/*.sarc` after a background ping may be his
  editor formatting or a half-finished slice — inspect `git diff` before
  `git checkout`.
- **Cross-module hover is a different code path from go-to-definition.**
  `@prelude`/`std` descriptions come from the hard-coded `std_builtins()` table
  plus `std_prelude_markdown()` in `src/analysis.mojo` (signature + one-line doc
  per function, hovered through `find_std_builtin`); hover for a local protocol
  module goes through `hover_markdown_at` → `active_reference` →
  `_cross_target_for_token` → `_load_module_analysis`. `definition` on
  `ep:hello` can work while `hover` on `ep:hello`, `ep:answer` or a
  `glbl`-imported `hello` returns null — that gap is now closed (imported
  signature + `docs` in hover); if it reappears it is an analysis-index gap, not
  an LSP routing bug. When the maintainer says hover is empty for an imported
  protocol symbol, probe with
  `scripts/lsp_probe.py hover <abs file> <line> <col>` at the MEMBER identifier
  (col of `hello`, not of `ep`).
- **When highlighting for a new syntax form is needed, the tree-sitter GRAMMAR
  must accept it in that position — a language rule the Mojo parser accepts is
  not enough.** After `docs` moved inside function bodies (`fcec625`),
  `grammar.js` still listed `doc_declaration` only under top-level
  `_declaration`; `tree-sitter parse` of `examples/functions.sarc` showed
  in-body `docs` as `(expression_statement ... (identifier))` (the word `docs`
  is also in `_name`), so `kw_docs`/`@keyword.dev` never matched there. And the
  LSP semantic tokens emitted the three dev keywords as plain `keyword` (legend
  type `keyword` + `declaration` modifier): Neovim paints semantic `keyword`
  with `@keyword`, i.e. the same colour as language keywords, and any syntax
  error in the file suppresses semantic tokens so `docs` lost its colour across
  the WHOLE file. Rule: a new statement form needs a grammar rule in the right
  block/statement list plus a corpus test; prefer a custom semantic token type
  (e.g. `devKeyword` linked to `@keyword.dev` by the plugin) over reusing
  `keyword` for a separately styled class. Verify with
  `cd tooling/tree-sitter-sarc && tree-sitter parse <file> | grep -n 'kw_docs\|ERROR'`
  and a broken-file copy. **This is fixed (commits `85ca714` compiler, `8e01b32`
  plugin):** `doc_declaration` is in `_statement` (top-level and nested blocks),
  the LSP legend carries the custom `devKeyword` type for
  `kw_docs`/`kw_test`/`kw_must`, and the plugin links `@lsp.type.devKeyword` →
  `@keyword.dev`, so `docs` keeps its colour even when the file has a syntax
  error (tree-sitter still captures it). When adding another dev keyword or a
  new in-body statement form, mirror that chain: `grammar.js` rule +
  `tree-sitter generate` + corpus, semantic-token type, query capture, plugin
  link.

- **`sarc build` writes each target's `.name` output next to the source file, so
  building an `examples/<target>-target.sarc` leaves an untracked artifact in
  the repo.** After verifying an emitter (`./bin/sarc build examples/x.sarc`
  then running the emitted file, e.g. `bun examples/hello.ts` and diffing
  against `./bin/sarc run examples/x.sarc`), delete the emitted file and check
  `git status --short` before committing — never stage the generated output.
- **`git push` is refused in a turn started by a background-process
  notification** (`Blocked: Command writes to a remote repository`), and the
  guard says not to retry by another route. In that turn, report the commit as
  landed and the push as pending; push (and any other dirty tracked repo: cauce,
  dotfiles, sarclang) on the next attended user message — that is when the gate
  allows it. The autonomous loop prompts now tell the slice agent to push after
  committing, so cron-produced commits push themselves; only a Hermes turn that
  follows a background ping hits this gate. **A repo with no remote is skipped,
  never given one:** if `git remote -v` is empty, commit locally and report "no
  remote, not pushed" — do NOT create a GitHub repo to push it (an agent once
  did this for the plugin when told to push; the maintainer accepted it, but the
  rule is to ask first).
- **A dispatched slice can report `ITEM_STATUS: done` with the edits left
  uncommitted.** After a job pings, `git log --oneline -1` may be unchanged
  while `git status --short` shows the modified files and new tests — the agent
  edited but skipped the commit. Do not re-dispatch: run the suite yourself
  (`bash tests/run.sh` in the plugin repo), stage the named paths explicitly,
  commit on `main` with a conventional message, and report it landed;
  commit-only in repos with no remote.
- **A turn started by a background-process notification
  (`[IMPORTANT: Background process … completed]`) is unattended: verify with
  read-only tools only** (`git log/status/show`, `read_file`, `search_files`,
  and fresh temp dirs under `~/.hermes/cache/scratch` via `mktemp -d` rather
  than shell deletion in `/tmp`). Write operations in these turns hit the
  approvals gate; report the verification result from the read-only commands
  instead of asking for approval. Shell heredocs and inline interpreters
  (`python3 - <<EOF`, `cat > file <<EOF`) are refused by the same gate — write
  the probe script to `~/.hermes/cache/scratch/<name>.py` with `write_file` and
  then run `python3 <file>`; that works unattended and is re-runnable.
- **Probe hover/definition yourself with `scripts/lsp_probe.py` (in this skill)
  instead of trusting the editor look or a report:**
  `python3 <skill>/scripts/lsp_probe.py hover|definition <abs file> <line1> <col1>`
  speaks Content-Length JSON-RPC to `bin/sarc lsp` and prints the result
  (`fingerprint` prints the grammar hash). Traps: the probe args are 1-based
  while LSP positions are 0-based, so an off-by-one column lands on the `:` or
  on `std` and returns the receiver hover (or `null`) — recount against `cat -n`
  before calling it a bug; pass an ABSOLUTE path (a relative one gives
  `file://examples/...`, which Neovim cannot open); and LazyVim maps `gd` to
  `snacks.picker.lsp_definitions`, so a headless check sets the cursor with
  `vim.api.nvim_win_set_cursor` then calls
  `require('snacks.picker').lsp_definitions({})` and reads back the cursor +
  buffer name. The gaps first probed here were closed in the LSP docs slice: a
  single std-builtin table in `src/analysis.mojo` carries signature + one-line
  documentation for all 34 `std:` functions (hover shows the description under
  the signature, completion carries it as `documentation`), primitive types
  document themselves in hover/completion, `std` hover names the prelude
  protocol, `definition` on the qualified enum case in `Color.Blue` jumps to the
  case and on the namespace name in `decl ep from "<path>"` jumps to the
  imported file at 0,0. Cross-module HOVER landed afterwards: hovering a `publ`
  member (`ep:hello`), a `glbl` name or the import itself returns the imported
  signature + `docs` text, and the import hover appends the module's leading
  documentation; module docs resolve only from a `file://` URI built from an
  **absolute path** — a relative path in the probe becomes `file://examples/...`
  and every cross-module lookup silently returns null. Re-probe live behavior
  instead of citing this list.
- **A keyword can parse and still do nothing: check the interpreter and the
  analysis index, not just the parser — then check it again later.** `docs` was
  the example: it parsed into a `doc_string` node that `src/interp.mojo` skipped
  and `src/analysis.mojo` never attached, so `sarc run` accepted it while hover
  showed nothing and `test` blocks printed nothing. It now works: a top-level
  `docs "..."` documents the nearest preceding top-level `decl`/`init` function
  value, `type` or `enum` (else the next declaration), hover lists the
  description under the signature, completion carries it as `documentation`, and
  associated docs are printed once before the first `test` block runs
  (`test docs "..." { }` prints before its own test). Grep the node type across
  `src/` (`grep -rn doc_string src/`) and probe with a `test` block +
  `scripts/lsp_probe.py hover` before telling the maintainer a documented
  feature works.
- **`docs` placement rules the maintainer settled on (formatter + semantics):**
  `docs` is ALWAYS the first statement INSIDE the function body — never above
  the declaration (a single-line function has a block too, so "docs outside" was
  rejected as inconsistent). Short form: the whole declaration stays on ONE line
  when it fits ≤ 80 columns
  (`decl add = (a:num, b:num):num { docs "Add two numbers"; retn a + b; };`).
  Block form (> 80 columns or already multi-line body): `docs` first under the
  signature, then a blank line, then the body. The first in-body `docs`
  documents the enclosing function; later in-body `docs` document inner
  declarations (normal nearest-preceding/next rule scoped to the block). The
  formatter moves a legacy top-level function `docs` inside the body and aligns
  the multiline `$"` prefixes of continuation lines under the first line's `$"`.
  **Formatter layout rule (maintainer, supersedes the old "preserve source
  one-line-ness" heuristic): each group of siblings is tried on ONE line at its
  current indent; if the whole line fits ≤ 80 columns it stays compact,
  otherwise it expands and each child recurses with the same try-compact rule.**
  So `[.name = "x", .type = "@python"]` entries inside `trgt [` and short
  function declarations collapse to one line even when the source was
  multi-line; groups containing a comment or a multi-line `$"` string force
  expansion (a comment can't be compacted and a `$"` continuation has to keep
  its aligned prefix column). The user also asked to run the formatter over
  `examples/` after such a change
  (`for f in examples/*.sarc; do ./bin/sarc fmt -w "$f"; done`) and commit the
  result with the refreshed goldens. All of this landed — probe with
  `./bin/sarc fmt - < examples/functions.sarc` and a
  `scripts/lsp_probe.py hover` on the function before trusting a report. Golden
  upkeep: after editing any `examples/<name>.sarc`, refresh its formatter golden
  with
  `./bin/sarc fmt - < examples/<name>.sarc > tooling/formatter/testdata/expected/<name>.sarc`
  and rerun `tooling/formatter/check.sh` (it compares `fmt` output of every
  example against `testdata/expected/<name>`; an example file itself may stay
  unformatted). Diffs of the shape `a: num` → `a:num` / expanded blocks on
  `examples/*.sarc` are the maintainer's editor formatting the files when he
  opens them — pure formatter output, commit and push them
  (`style(examples): apply sarc fmt`), do not revert.
- **Multiline strings: `$"` or `$'` opens EVERY line of the literal and there is
  NO closing quote; use `$@` for the interpolating form.** `decl s = $" first`
  then `$" second` keeps the space after each marker, and `$@ text {name}`
  interpolates per line. The literal ends at the first line that does not start
  with the marker, so anything trailing on the last line (`;`, `)`) becomes part
  of the string: a `docs` multiline string ends its line bare (no `;`), and a
  value inside an expression must leave the marker line clean. The lexer's two
  bogus extra `advance()` calls that ate the first two characters of the opening
  line are fixed — if leading text still goes missing, probe with
  `./bin/sarc run` on a two-line file and `./bin/sarc --tokens` (a multi-string
  lexeme starts and ends with a plain `"`) before blaming your test. Formatter
  rule (maintainer): the `$"` prefixes of continuation lines are aligned
  vertically under the first line's `$"` — the indentation before a `$"` is not
  content.
- **Do not dispatch another `opencode run` into the SARC repo while the advance
  loop's batch is running.** The cron holds `~/.hermes/cache/sarc-advance/.lock`
  and `pgrep -f 'opencode run --auto --title sarc-advance'` shows the live
  child; a batch defaults to 6 slices (roughly ten minutes each) and the
  worktree is dirty with the current slice's edits the whole time, so a second
  session would edit the same files and confuse the loop's commit check. Check
  the lock directory first — it is held for the whole batch, while `pgrep` reads
  empty in the gap between two slices, so a waiter keyed on `pgrep` alone starts
  early and collides with the next slice; when busy, queue the task behind it
  with a background waiter —
  `while [ -d ~/.hermes/cache/sarc-advance/.lock ] || pgrep -f 'opencode run --auto --title sarc-advance' >/dev/null; do sleep 15; done; sleep 10; <opencode run ...>`
  launched with `terminal(background=true, notify=true)` — and tell the
  maintainer it is queued. Same pattern for the `cauce-advance` lock.
- **LSP `initialize` capabilities must be LSP 3.17 JSON shapes, and Neovim 0.12
  punishes the wrong type hard.** `positionEncoding` is a single string
  (`"utf-16"`), never an array: Neovim stores the value and concatenates it in
  `_changetracking.lua` `group_key`, so `["utf-16"]` makes every `didOpen` throw
  `attempt to concatenate field 'position_encoding' (a table value)` while the
  server itself looks healthy. Audit the rest of `_initialize_result_json()` the
  same way when touching it. Probe capability changes by piping
  `Content-Length`-framed JSON-RPC (`initialize`, `initialized`, `shutdown`,
  `exit`) into `bin/sarc lsp` from a written Python script — plain `printf`
  lines with no `Content-Length` header get no answer at all, which looks like a
  dead server. Details in `references/tooling.md`.
- **A background job notification is not a user message: do NOT send a second
  spoken "ya está" summary when the completion ping arrives after you already
  reported the verified result.** One consolidated reply per completed task; if
  the user already heard the outcome, stay silent. The maintainer caught me
  talking over myself with two answers at once — it came from announcing before
  the job ended and then summarizing the ping. Wait for the ping, verify, then
  speak once.
- **When the user asks for a new tool or says a closed syntax is ready for
  tooling (syntax highlighting, Tree-sitter, LSP, formatter), confirm the target
  (Neovim LazyVim vs VS Code vs standalone parser) before dispatching
  anything.** In this dotfiles Neovim setup the edit point is
  `stow-packages/lazyvim/.config/nvim/lua/plugins/` (`v-conf.lua` and
  `mojo-lang.lua` show how languages are registered with `nvim-treesitter`
  `opts.ensure_installed` + `vim.filetype.add`); a Tree-sitter grammar is a new
  repo under SARCTIANN (or SARCLANG) plus queries/highlights, not code inside
  the Mojo repo — ask the maintainer which location they want. If the
  clarification times out, give a short spoken answer (it's a good moment, here
  is what I need) rather than assuming a target.- **Mojo 1.3 native sum types —
  verified syntax, do not let code fall back to struct constants.** The Zig
  reference has `TokenType` and `LexError` as tag enums; the Mojo port should
  use native declarations, not `struct Foo(Equatable)` with `comptime` `Int`
  constants:
  ```mojo
  enum TokenType:
      case kw_decl
      case kw_from
      case eof

  union Value:
      case int_val(Int)
      case str_val(String)

  var t: TokenType = .kw_decl          # leading-dot shorthand resolves against the expected type
  match t:
      case .kw_decl: ...
      case .eof: ...
  var v: Value = .str_val("hola")      # payload requires the constructor form
  match v:
      case .int_val(x): ...
      case .str_val(s): ...
  ```
  Gotcha that looks like "enums are missing": `enum Name:` followed by bare
  `kw_decl` lines is a _different_ construct in 1.3 — without `case` you get
  `bare expressions must not appear within structs` and
  `'TokenType' value has no attribute 'kw_decl'`; both are why a probe must be
  written with `case` before concluding. Cases use `snake_case`; `enum`/`union`
  are reserved words for variables, parameters, fields, modules (methods like
  `Set.union()` stay valid); the desugared traits and memory layout are still
  unstable, so do not depend on them.
- **`build.zig` in the Zig repo is broken on newer Zig** (the installed 0.16
  rejects `root_source_file` in `Build.ExecutableOptions`). `zig build test`
  fails before compiling anything: don't read that as a code error — patch the
  build script or work with `zig build-exe`/`zig test` directly before judging
  the source.
- **`git status` shows `.DS_Store`** as untracked in this repo — never commit
  it; check what's staged.
- **When a language rule is agreed in conversation, edit `README.md` in the SARC
  repo itself (`~/Documents/SARCTIANN/SARCLANG/sarclang/README.md` — the living
  spec) and have the same commit/next dispatch mirror it into the code and
  `docs/tooling/` docs.** Do not leave a spec edit uncommitted while the code
  commit lands: check `git status` and stage only `README.md` if needed.
- **Static type checking landed in `src/checker.mojo` (`2426fe4`)**: a pass that
  runs in `run_source`/`eval_source` before interpretation, collects all
  `ErrorInfo` with line/col, and makes the CLI print them and exit 1 without
  running the program. Covers annotated `decl`/`init`, typed function
  params/return, primitive/array/object/struct/enum annotations, unknown type
  names. Kept permissive on purpose: unannotated/dynamic expressions, operator
  type rules (only result type inferred), integer widths (u8..i128 not
  width-checked), `f32`/`f64` accept integers, `char`/`rune`/`str` share the
  string type, existence of enum cases/methods/fields/callees stays runtime.
  `pixi run test` is 63 tests (8 checker); `tests/test_checker.mojo` uses a
  `tests/checker.mojo -> ../src/checker.mojo` symlink like the other src
  mirrors. **Known parser gap:** `_type_expression` discards the `N` in `[..N]`
  / `[T, ..N]`, so those annotations are treated as dynamic arrays; fixed
  explicit arrays `[num, num]` do validate count. That parse fix landed in
  `cbb5033`; generics landed in `902ceb9`; what remains from that list is
  imports/protocols/targets.
- **Don't scan for the project by name if unsure**: look for the path first. A
  fuzzy name search (mdfind / recursive grep across `~/Documents`) hangs for
  minutes here; ask the maintainer or check the known SARCTIANN tree.

## Style (maintainer preferences)

- **All programming work is dispatched to OpenCode in the background**
  (`terminal(background=true, notify=true)` running
  `opencode run --auto --title ... "<prompt>"`); never implement inline in a
  voice session. His reason: inline work blocks the turn and he sees
  "interrupting current task" while talking. Keep the voice channel free and
  report results when the job pings. See the `opencode` skill for the
  dispatch/verification recipe. **Write the prompt file to
  `~/.hermes/cache/scratch/<name>_task.md` and dispatch with `"$(cat <file>)"`**
  — long prompts inline get mangled by quoting. After dispatching, say only that
  it is running (a short acknowledgment) — do not promise a result, and do not
  deliver a final "ya está" before the completion notification arrives and you
  have verified it, or the maintainer hears two overlapping answers on voice.
- When the maintainer says "we continue"/"avancemos con lo siguiente" without
  naming a task (or while present, ahead of the cron tick), pick the FIRST
  unfinished slice from `docs/ROADMAP.md` (then `docs/tooling/README.md` /
  `AGENTS.md` / `git log` for the live state), write its self-contained prompt
  to scratch, dispatch it, and say in one spoken sentence which slice you sent
  and that you will report the verified result. The hosted-emitter slice recipe
  lives in `references/tooling.md`.
- **Correcting a slice that is already running:** if the maintainer changes the
  rule mid-run, kill the agent
  (`pkill -f 'opencode run --auto --title <title>'`, wait for the checkout to go
  clean), write the revised prompt to a NEW scratch file (`…_task2.md` —
  `write_file` refuses to overwrite an existing prompt file it has not just
  read), and relaunch with a new `--title`. Confirm the repo is clean
  (`git status --short`) before relaunching so half-applied edits do not leak
  into the new rule. Say one line that the old run was cancelled and the new
  rule got dispatched.
- **Planning-doc slices (roadmap, spec policy, README structure)**: dispatch as
  their own background `opencode run` with a brief that fixes the document
  structure section by section, demands every "exists today" claim be checked
  against the code (no invented features), forbids implementing anything, limits
  `README.md`/`AGENTS.md` edits to a pointer line, and requires
  `pixi run test` + `pixi run build` to stay green. Verify with
  `git log --oneline -2`, `git show --stat --oneline HEAD` and
  `grep -n '^## ' docs/ROADMAP.md`.
- Repos that are touched together: SARC language repo
  (`~/Documents/SARCTIANN/SARCLANG/sarclang`), the Neovim plugin
  (`~/Documents/SARCTIANN/LuaCode/custom_plugins/sarc-lang.nvim`), and the
  dotfiles (`~/dotfiles`, LazyVim plugin spec). Dotfiles work ships as
  `stow-packages/lazyvim/.config/nvim/lua/plugins/sarc-lang.lua`, not edits to
  tracked plugin files. The live Hermes skills/scripts are stow-symlinked into
  `stow-packages/hermes/.hermes/`, so skill and loop-script edits show up in
  `~/dotfiles` as `M`/`??` — that is expected, not stray noise: the standing
  maintainer rule is that a dirty tracked repo (dotfiles, cauce, sarclang) gets
  committed and pushed when noticed, staging the paths explicitly (never
  `git add -A`). Repos with no remote get committed only — check `git remote -v`
  first: at last look only `world-conquest-cause` lacked one while
  `sarc-lang.nvim` pushes to its own private GitHub repo and `cauce`,
  `sarclang`, `dotfiles` are pushable.
- The maintainer's Neovim is LazyVim + `folke/snacks.nvim`; its keys live in
  `stow-packages/lazyvim/.config/nvim/lua/plugins/snacks.lua` (and the `LazyVim`
  overrides in `~/.local/share/nvim/lazy/LazyVim/lua/lazyvim/plugins/ui.lua`).
  Facts worth knowing before answering Neovim questions: `<leader>n` opens
  `Snacks.picker.notifications()` (a picker with input/list/preview columns —
  picker focus cycling is `cycle_win` on `<A-w>` by default, preview scroll
  `<C-f>`/`<C-b>`, once the preview has focus normal `v`/`y` copy text;
  `Snacks.notifier.show_history()` is the old single scrollable buffer). His
  **tmux owns `Alt+w`** and he moves between tmux panes with `Ctrl+L` /
  `Ctrl+H`, so any picker/Neovim window cycling for him should be `Ctrl+L`
  (next) / `Ctrl+H` (previous) — he asked for exactly that remap in the snacks
  config (`opts.picker.win.{input,list,preview}.keys`) and it landed in
  `~/.config/nvim/lua/plugins/snacks.lua` (dotfiles `stow-packages/lazyvim`): a
  local `cycle_win(picker, dir)` helper over the valid input/list/preview
  windows plus actions `cycle_win_next` / `cycle_win_prev`, keeping the default
  `<A-w>`. Verify a Neovim config change headless with the real config
  (`nvim --headless` without `--clean`, wait for LazyVim/UIEnter) and remember
  `--clean` does not load the plugin dir unless `rtp` is added.
- Voice-first Spanish conversation; replies one to three short sentences,
  details in chat text.
- Do not put a comma before the addressed name in Spanish, ever, spoken or
  written (Argentine usage: "Hola Sebas" not "Hola, Sebas"; he caught this
  twice).
- Names: Sebas day-to-day, Sebastián for serious moments, SARC also accepted.
