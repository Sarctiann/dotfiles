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

Any task touching the SARCLANG repo at `~/Documents/SARCTIANN/SARCLANG/sarclang`: lexer, parser, AST, tokens, errors, examples, README spec, or starting the Mojo port.

## Retiring the Zig implementation (done 2026-12-23)

The Zig implementation was retired and `~/Documents/SARCTIANN/SARCLANG/sarclang` is now the single SARC repo with the **Mojo** implementation (lexer, AST, parser, checker, interpreter). Commits: `5e20f1e` retire Zig, `22cc3d1` merge the `sarclang-mojo` git history (unrelated-histories merge, -s ours), `a22f022` drop in the Mojo port + merged README (full spec from the old Zig README + Implementation sections), `93955fa` pixi build creates `bin/`. The old `~/Documents/SARCTIANN/MOJO/sarclang-mojo` project was moved to the Trash (its history is preserved in the SARCLANG repo graph). Do NOT look for the Mojo port under `MOJO/` anymore, and there is no Zig reference tree left: the README spec is now the only normative reference. `pixi run test` in SARCLANG/sarclang = 66 tests (21 lexer, 16 parser, 14 interp, 6 types, 9 checker), `pixi run build` -> `bin/sarc`; `bin/` and `.pixi/` are gitignored. `.DS_Store` was moved out of the repo.

## State & layout

- Repo: `~/Documents/SARCTIANN/SARCLANG/sarclang` (git). Code, examples, README in **English**; talk to the maintainer in Spanish.
- `src/` — `lexer.zig` (~590 lines, arena allocator, multiline and interpolated strings done), `parser.zig` (~500, WIP), `ast.zig`, `tokens.zig`, `errors.zig`, `main.zig` (prints tokens only; parser call is commented out).
- `README.md` is the living spec: syntax rules, the 20 four-letter keywords (`main decl init from call else self test must retn pass done keep free none trgt glbl publ extn docs`), primitive types (`char rune str u8..i128 f32 f64 num bool`), `type`/`enum` declarations (neither keyword is in the 20), composite types (`grid` via `[]`, `{}` blocks), interpolation with `@` / `$@`.
- **An assertion about current language/runtime capabilities (Mojo version, stdlib, Python package, tool flags) is never taken from OpenCode's report alone — probe it yourself before repeating it to the maintainer.** OpenCode has stated a capability was missing with confident specifics ('Mojo 1.3 has no native `enum`; structs with `comptime` constants instead') when a ten-line probe showed the opposite. Compile a minimal file that exercises the feature (`pixi run mojo run /tmp/probe.mojo`), read the compiler's own error, then either send that exact snippet as the correction to OpenCode or tell the maintainer the report was wrong. A negative claim in a dispatched agent's summary costs a round trip when wrong, and the maintainer reads the summaries literally.
- `examples/` holds `hello.sarc` and `literals.sarc`; `zig-out/bin/` has stale built binaries.
- Last design decision committed: `init` replaced `with` as the mutable-declaration keyword.
- The language is a tiny hosted/minimalist design: work is mostly hand-written lexer/parser + spec alignment, not heavy tooling.

## Language choice (decided: Mojo)

- The port target is **Mojo**; the Zig tree is the spec/reference implementation, not the destination. Still confirm scope with the maintainer before writing code, but do not re-open Rust vs Mojo: he picked Mojo for per-project pip/uv/pixi packaging and the smaller ecosystem offset by Python interop.
- New Mojo project scaffolded at `~/Documents/SARCTIANN/MOJO/sarclang-mojo` (`pixi.toml` declaring `mojo >=1.3.0,<2`, tasks `build` → `src/main.mojo`, `test` → `tests/test_lexer.mojo`). Verify the toolchain before writing code: `cd <project> && pixi run mojo --version` (the shared sample env answers `Mojo 1.3.0`).
- Mojo 1.x state to compare against (verify on modular/modular before citing: the language moves fast): the compiler, toolchain and standard library are open source under Apache 2.0 with LLVM exceptions, and 1.3 ships enums, unions, `match`/`case` pattern matching, `guard`, typed exception clauses, interior origins and faster compilation. The earlier "gaps on the roadmap: pattern matching, unions" list is obsolete — do not repeat it. Remaining gap: the ecosystem of compiler tooling (no mature lexer/parser crates equivalent to logos/nom/chumsky).
- Side-by-side comparisons for the maintainer are shareable 16:9 PNGs, not markdown tables: write a dark-theme standalone HTML slide (Slate-950 grid bg, table with purple = Mojo / amber = Rust columns, colored verdict pills) under `~/.hermes/cache/scratch/`, screenshot it with `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --hide-scrollbars --window-size=1600,900 --screenshot=<abs>.png file://<abs>.html`, save into `~/.hermes/cache/images/` (the only MEDIA root Discord delivers) and attach with `MEDIA:<abs path>`. Inspect the PNG with vision_analyze for footer collisions before sending; long footers need `flex:1` on the left block plus a single-line source block, otherwise they overlap. When the maintainer corrects a fact, re-verify the release notes and patch the image + its `Fuentes` line.
- **Port progress (reference is the Zig tree, not the port):** the Mojo project (`~/Documents/SARCTIANN/MOJO/sarclang-mojo`) has `src/{tokens,errors,lexer,ast,parser,value,interp,types,main}.mojo` and `tests/{test_lexer,test_parser,test_interp,test_types}.mojo`; `tests/` also holds symlinks (`ast.mojo`, `lexer.mojo`, `tokens.mojo`, `errors.mojo`, `parser.mojo`, `value.mojo`, `interp.mojo`, `types.mojo` → `src/`) so `mojo run tests/test_parser.mojo` resolves imports without a `-I` flag — keep them if files move. `pixi run test` is the aggregate task; `test-lexer` / `test-parser` / `test-interp` run the individual suites. `bin/sarc` now runs the interpreter on a source file by default, prints the AST with `--ast` and tokens with `--tokens` (the token view was byte-identical to Zig before the Token Purity Rules changed the lexer).
- **The Zig parser was incomplete; the Mojo port is the more complete parser.** `parser.zig` referenced methods that were never written, so OpenCode completed the parser from the README spec instead of mirroring Zig. The Mojo AST adds a synthetic `root` node holding all declarations (Zig kept one `ast.root`) and reports parse errors via `raises Error` + `List[ErrorInfo]` rather than a `ParseError` enum. `NodeType` carries `target_option`, `expr_init_from`, `expr_if`, `expr_loop`, `enum_value`, `doc_comment`; the last four parse nowhere yet — don't claim they work. The interpreter (`src/interp.mojo` + `src/value.mojo`) covers scopes, mutable `init` vs immutable `decl`, arithmetic/comparison/logical ops, functions/closures/recursion, grids and object literals, interpolation, `call`/`from`/`init` blocks, `must`; `type`/`enum` have runtime semantics since `fbd75c3` (`src/types.mojo`: enum identity across enums, payload cases, `@new` constructors, methods, `self:field`, `call`/`else` enum dispatch; `examples/enums_types.sarc`), static type checking since `2426fe4` (`src/checker.mojo`), generics and fixed array-size checks are unimplemented, `keep`/`free` are markers only.
- **Token Purity Rules (agreed design, written into `README.md` under that heading — the living spec):**
  - Only the 20 control keywords are four-character words. Primitive types, `true`/`false`, and enum cases are **not** keywords and do not obey that rule (`true`/`false` are bool literals, resolved at parse time).
  - `:` is the single member/type operator: type annotation (`a: num`), type fields (`name: str`), and field access (`o:name`, `self:age`).
  - `.` is reserved for value literals only: `.true`/`.false`, enum cases like `.Red`, object literals `[.a = 1]`, target blocks `[.name = "..."]` — never for member access.
  - Each symbol has one meaning; combinations the lexer does not define (`<<`, `>>`, `!!`) are lex errors, not reinterpreted tokens. `/` is the division operator (previously mis-lexed as unexpected character). An unterminated inline `# ...` comment is an error, not silent EOF.
  - Earlier ported quirks (`!!`→`bang_eq`, `<<`/`>>`→`lt_eq`/`gt_eq`, `/` rejected) were deliberately preserved while mirroring Zig, then the maintainer ruled them out — when a rule in the README conflicts with a Zig quirk, the README rule wins; do not "preserve compatibility" with quirks the maintainer rejected.
- The Mojo port repo has its own git history (`main`), separate from the Zig repo: `45b221d` scaffold, `750cf33` lexer port, `95c4f33` native-enum refactor, `617f4da` parser + AST port, `b495850` tree-walking interpreter, `0647bde` Token Purity Rules in lexer/parser, `fbd75c3` enum/type/self runtime semantics, `2426fe4` static type checking pass. `.pixi/`, `bin/`, `__pycache__/`, `.DS_Store` are gitignored there; never commit the copied `pixi.lock`-only state as code. When an OpenCode prompt says "keep `--tokens` byte-identical", first check whether the maintainer has since changed the spec — otherwise the agent will preserve quirks he just rejected. Each slice is dispatched to OpenCode with `pixi run …` verification inside the prompt; the prompt must name the reference Zig files and the exact test/build commands.
- **Verify before porting further: `bin/sarc --tokens` prints one token per line with `l:<line> c:<col> <type> '<lexeme>'`.** After the Token Purity Rules landed, the lexer is no longer byte-compatible with Zig by design; compare behaviour against the README spec, not the old Zig token dump. `TokenType` and `LexError` are native Mojo 1.3 `enum`s with `case` lines; a freshly written file must not model them as structs-with-`comptime` again — check the top of `src/tokens.mojo` / `src/errors.mojo` after any OpenCode dispatch that touches them. Next slices: generics, fixed array-size checks, imports/protocols/targets.
- Mojo 1.0 shipped with a stable 1.x series (additive changes); stdlib covers `testing`, `format`, `benchmark`, `os`, `pathlib`, `subprocess`, `memory`, `reflection`, `ffi` (C), `python` interop. Remaining gap of the series: robust async is still on the roadmap.
- Mojo is **never installed globally** — each project declares it as a dependency:
  - pixi: `[dependencies] mojo = ">=1.3.0,<2"`, channels `https://conda.modular.com/max` + `conda-forge`, platforms `["osx-arm64"]` (a copied `pixi.lock` from the sample env pins the same platform)
  - uv: `pyproject.toml` with `dependencies = ["mojo>=1.0.0"]`, requires-python >= 3.12
  - Existing working samples of both: `~/Documents/SARCTIANN/LuaCode/custom_plugins/mojo.nvim/tests/mojo_samples/test-mojo-pixi` and `test-mojo-uv`; more Mojo projects under `~/Documents/SARCTIANN/MOJO/`.

## Pitfalls

- **Mojo 1.3 native sum types — verified syntax, do not let code fall back to struct constants.** The Zig reference has `TokenType` and `LexError` as tag enums; the Mojo port should use native declarations, not `struct Foo(Equatable)` with `comptime` `Int` constants:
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
  Gotcha that looks like "enums are missing": `enum Name:` followed by bare `kw_decl` lines is a *different* construct in 1.3 — without `case` you get `bare expressions must not appear within structs` and `'TokenType' value has no attribute 'kw_decl'`; both are why a probe must be written with `case` before concluding. Cases use `snake_case`; `enum`/`union` are reserved words for variables, parameters, fields, modules (methods like `Set.union()` stay valid); the desugared traits and memory layout are still unstable, so do not depend on them.
- **`build.zig` in the Zig repo is broken on newer Zig** (the installed 0.16 rejects `root_source_file` in `Build.ExecutableOptions`). `zig build test` fails before compiling anything: don't read that as a code error — patch the build script or work with `zig build-exe`/`zig test` directly before judging the source.
- **`git status` shows `.DS_Store`** as untracked in this repo — never commit it; check what's staged.
- **Two repos hold the spec: work is committed in the Mojo port, design rules are patched into the Zig README.** When a language rule is agreed in conversation, edit `~/Documents/SARCTIANN/SARCLANG/sarclang/README.md` (the living spec), mirror the same section into the port repo's README via the next OpenCode prompt, and check `git status` in the Zig tree — spec edits made inline there often stay uncommitted while the port repo has the code commits. When you find the Zig README modified but uncommitted (e.g. the Token Purity Rules section sitting there unsaved), stage only `README.md` and commit it (`docs: add token purity rules to README spec`); leave `.DS_Store` untracked. Do not report a design rule as committed until the Zig README diff is checked or committed.
- **Static type checking landed in `src/checker.mojo` (`2426fe4`)**: a pass that runs in `run_source`/`eval_source` before interpretation, collects all `ErrorInfo` with line/col, and makes the CLI print them and exit 1 without running the program. Covers annotated `decl`/`init`, typed function params/return, primitive/array/object/struct/enum annotations, unknown type names. Kept permissive on purpose: unannotated/dynamic expressions, operator type rules (only result type inferred), integer widths (u8..i128 not width-checked), `f32`/`f64` accept integers, `char`/`rune`/`str` share the string type, existence of enum cases/methods/fields/callees stays runtime. `pixi run test` is 63 tests (8 checker); `tests/test_checker.mojo` uses a `tests/checker.mojo -> ../src/checker.mojo` symlink like the other src mirrors. **Known parser gap:** `_type_expression` discards the `N` in `[..N]` / `[T, ..N]`, so those annotations are treated as dynamic arrays; fixed explicit arrays `[num, num]` do validate count. Fixing that parse (keep N in `type_array`) is part of the remaining fixed-size slice, along with generics and imports/protocols/targets.
- **Don't scan for the project by name if unsure**: look for the path first. A fuzzy name search (mdfind / recursive grep across `~/Documents`) hangs for minutes here; ask the maintainer or check the known SARCTIANN tree.

## Style (maintainer preferences)

- **All programming work is dispatched to OpenCode in the background** (`terminal(background=true, notify=true)` running `opencode run --auto --title ... "<prompt>"`); never implement inline in a voice session. His reason: inline work blocks the turn and he sees "interrupting current task" while talking. Keep the voice channel free and report results when the job pings. See the `opencode` skill for the dispatch/verification recipe.
- Voice-first Spanish conversation; replies one to three short sentences, details in chat text.
- Do not put a comma before the addressed name in Spanish, ever, spoken or written (Argentine usage: "Hola Sebas" not "Hola, Sebas"; he caught this twice).
- Names: Sebas day-to-day, Sebastián for serious moments, SARC also accepted.
