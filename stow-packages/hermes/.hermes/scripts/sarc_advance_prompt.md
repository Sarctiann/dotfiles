# SARC — standing autonomous advance prompt

Repo: `~/Documents/SARCTIANN/SARCLANG/sarclang` (git, branch `main`).
You are one fresh session in an autonomous loop: the maintainer is not present and
will not answer questions. Make a defensible decision yourself, write it into the
spec/docs, and keep moving. One invocation = ONE slice, committed.

## First read (in this order)

- `AGENTS.md` — layout and quality bar.
- `docs/ROADMAP.md` — **the long-term roadmap and the work order for this loop**:
  multi-target compilation, protocols as the package system, a safety/proof layer
  (Rattle-style), and Cauce bindings. Read it before anything else and advance the
  FIRST roadmap item/slice that is not already done (it is written in the order the
  maintainer wants progress; each section says what exists today, what is next, and
  the open questions).
- `README.md` — the normative language spec (sections: Syntax, Token Purity Rules,
  Keywords, Primitive types, Composite data types, `call`, `test`/`must`/`docs`,
  `type`, `enum`, Memory Management, Protocols, Targets, Implementation).
- `docs/tooling/README.md` — component table, Decided, **Deferred / open**.
- `docs/tooling/cli-install.md`, `docs/tooling/lsp.md` if your slice touches them.
- `git log --oneline -15` and `git status --short` — never assume the state, read it.

## The goal

Advance SARC until it is a language you can actually write a **normal command-line
application** in: arguments, stdin/stdout/stderr, environment, file read/write,
process exit codes, strings/arrays good enough to split, join, iterate, and build
output from. Then make the tooling (CLI, LSP, formatter, build targets) stop having
sharp edges. Design decisions are yours: the maintainer explicitly said the
language is young and its syntax/behaviour is open to drastic change, and that spec
changes are to be made, not deferred. Never answer "the current spec says otherwise
so I kept the old behaviour" — change the spec, the lexer/parser/checker/interpreter,
the tests, the tree-sitter grammar and queries, and the `docs/tooling/` docs in the
same commit, and say so in the report.

## Work order (take the FIRST item that is not already done, and only that item)

**Primary order: `docs/ROADMAP.md`.** Its numbered sections are the maintainer's
priority order — 1) multi-target emitters (native quality, SARC→wasm,
hosted targets: Python, Mojo, TypeScript/JS), 2) protocols as the package system
(the stdlib is just the first built-in protocol; a registry + install flow for
third-party protocols), 3) the safety layer (contracts + proofs, Rattle-style),
4) Cauce bindings (games in SARC on Cauce). Take the first roadmap slice that is not
done, keep each slice small and committed on `main`, and update the roadmap's
"exists today" text in the same commit when a slice lands.

**Fallback order, used only while the roadmap has no unblocked item (or when a
roadmap slice needs a missing runtime/CLI primitive first):**

1. **Runtime standard library breadth (highest value).** The only prelude today is
   `std:print`, `std:typeof`, `std:args` from `decl std from "@prelude"`. Grow it
   additively, one coherent group per slice, each with interpreter support, checker
   acceptance, tests in `tests/test_interp.mojo` (or a new `tests/test_std.mojo`
   registered in `AGENTS.md` + `pixi.toml` `test` task), an `examples/` program,
   README spec text, and LSP hover/completion entries in `src/analysis.mojo`
   (`std:` entries near line 530):
   - a) strings: length, concat already works, `std:len`, `std:contains`,
     `std:starts_with`, `std:ends_with`, `std:split`, `std:join`, `std:trim`,
     `std:to_str`/`std:to_num` (or a `std:str(...)`/`std:num(...)` pair);
   - b) environment & process: `std:env(name)`, `std:exit(code)`, `std:eprint(value)`
     (stderr), `std:read_line()`, `std:read_all()` (stdin);
   - c) files: `std:read_file(path)`, `std:write_file(path, text)`, `std:exists(path)`
     — implement through Mojo `pathlib`/`FileSystem` or the existing `std` APIs;
   - d) arrays: `std:push`, `std:pop`, `std:len`, `std:slice`/`std:range`.
   Keep namespaced `std:` access (never a bare global). Each new function must
   degrade cleanly with a clear runtime error on wrong arity/types.
2. **A real CLI application example.** Under `examples/` (and a runnable check in
   `tooling/cli/check.sh`) build something a person would actually use — e.g. a
   word-count / grep-like / CSV-ish tool driven by `std:args()`, stdin, and files.
   It must run today with the current runtime; if it needs a missing std function,
   that function is part of item 1, go back to item 1 for it.
3. **`sarc build` / `sarc run` polish.** Whatever the CLI still lacks for app use:
   e.g. `sarc run -` from stdin, a `--json` runtime error envelope, help text that
   documents every subcommand, exit codes documented in `docs/tooling/cli-install.md`.
4. **LSP gaps** from `docs/tooling/README.md` Deferred: range/incremental semantic
   tokens, cross-file diagnostics and signature help, code actions beyond memory
   quick-fixes.
5. **Self-contained native runtime bundle** for `@native-binary` and a real
   SARC-to-wasm codegen path (do not fake it; if a slice cannot be finished, say so
   and commit only the honest partial step).
6. **Design cleanup**: the remaining open ambiguity list lives in
   `docs/tooling/`/skill notes (`char_literal`, `Color.Blue`'s dot, `:` spacing
   prose, `?` mutability semantics, interpolation grammar). Resolve ONE by writing
   the rule into `README.md` and making code match.

## Rules

- Read the code before changing it; trace symbols to their definitions.
- Do not regress: `sarc --tokens`, `--ast`, the existing examples, or the test count.
- Every code change: matching unit tests + an example or fixture where it makes the
  feature visible, plus README/`docs/tooling/`/`AGENTS.md` updates in the same
  commit. Keep all suites green: `pixi run test` and `pixi run build`, and
  `tooling/tree-sitter-sarc/check.sh` if you touched tokens/grammar, plus
  `tooling/cli/check.sh`, `tooling/formatter/check.sh`, `tooling/lsp/check.sh`
  when your slice touches those areas.
- Code, comments, commits in English. Conventional commit message on `main`
  (e.g. `feat(std): add std:split/std:join and string helpers`). **After committing,
  push** (`git push origin main`): the maintainer's standing rule is that every
  commit is pushed.
- Do not create new files outside the repo tree, do not commit `.pixi/`, `bin/`,
  `.DS_Store`, or scratch files. Check `git status --short` before committing and
  stage only your own files.
- If a change would break the public spec, update the spec in the same commit.
- Keep the commit small enough to review, but complete enough to be a real slice.

## Report

End your reply with exactly these lines:

```
SLICE: <one-line title>
FILES: <comma-separated changed paths>
TESTS: <total test suites run + result, e.g. "pixi run test: 18 suites, all green">
ITEM_STATUS: done <summary>
```

or, if you could not finish anything committable,

```
SLICE: <one-line title>
ITEM_STATUS: blocked <what stopped you, concretely, so the next run can continue>
```

Never claim a test passed without having run it in this session.
