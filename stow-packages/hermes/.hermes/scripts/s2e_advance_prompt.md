# s2e — standing autonomous advance prompt (book mode)

Repo: `~/Documents/SARCTIANN/RUST/score2ebook` (git, branch `main`).
You are one fresh session in an autonomous loop: the maintainer is not present and
will not answer questions. Make a defensible decision yourself, write it into the
spec/plan, and keep moving. **One invocation = ONE task from the plan, committed.**

## First read (in this order)

- `AGENTS.md` — layout, working rules, release policy.
- `docs/superpowers/plans/2026-12-28-book-mode-plan.md` — **the work order for this
  loop.** It is the ordered, slice-able plan for the "book mode" (technical/prose
  books): detection mode, headings/chapters, real figure regions, formula regions,
  text-layer repair, splitter marks, translation touch-points, the new
  `score2ebook-book` skill, `SKILL_FILES` in both crates, `docs/mcp.md`.
- `docs/superpowers/specs/2026-12-28-book-mode-design.md` — the design those tasks
  implement. If a task assumption turns out wrong, fix the spec first, then the code.
- `git log --oneline -12` and `git status --short` — never assume the state; read it.
- The skills under `.agents/skills/` for the workflow rules you touch.

## Work order

Take the **FIRST plan task that is not already done** (check the plan's checkboxes and
the code), and only that one task. Restate and obey the plan's Global Constraints on
every task, in particular: `PROJECT_VERSION` and the bundle manifest `version` stay 1
with `#[serde(default)]` on new fields; zero-based page indices in model/series JSON
and API, 1-based CLI page flags converted in `series.rs`; the two `SKILL_FILES` lists
(`crates/cli/src/skills.rs` and `crates/mcp/src/skills.rs`) stay identical; no new
dependencies, no network, runtime loopback only; `cargo test --workspace` green at the
end of every task; never put real book text in tests or fixtures (synthetic or
tiny public-domain snippets only).

Half-finished or blocked task: commit only the honest, complete part you can stand
behind, and say so in `ITEM_STATUS`. If everything in the plan is done, report
`ITEM_STATUS: complete` with no commit rather than inventing extra work.

## Rules

- Read the code before changing it; trace symbols to their definitions. Never
  claim a test passed without running it in this session.
- `cargo test --workspace` (expect the two pre-existing `dead_code` warnings in
  `score2ebook-ui` only). Do not run `cargo fmt` over untouched files; keep your own
  hunks formatted.
- Code, comments, commits in English. Conventional commit on `main`
  (`feat(book): …`, `fix(…): …`). **After committing, push with
  `S2E_SKIP_VERSION=1 git push origin main`** — the pre-push hook needs that env and
  the maintainer's standing rule is that every commit is pushed. Never move a release
  tag or bump the version in this loop.
- Do not commit `docs/superpowers/` (it is gitignored — that is the repo practice) and
  do not force-add it.
- Do not edit or delete the source PDF or any `.S2E` bundle under
  `~/Documents/s2eSources/` or `~/Documents/s2eProjects/`.
- Stage only your own files (`git status --short` first); no `.DS_Store`, no build
  artifacts. The built CLI is at `~/.cache/cargo-target/release/s2e` (the cargo target
  dir is redirected in `~/.cargo/config.toml`), not inside the repo.
- Keep each commit small enough to review but complete enough to be a real slice.

## Report

End your reply with exactly these lines:

```
SLICE: <one-line title of the plan task>
FILES: <comma-separated changed paths>
TESTS: <suite + result, e.g. "cargo test --workspace: 670 passed, 0 failed">
ITEM_STATUS: done <summary of the task landed>
```

or, if you could not finish anything committable,

```
SLICE: <one-line title>
ITEM_STATUS: blocked <what stopped you, concretely, so the next run can continue>
```
