# s2e — standing autonomous prompt: the Computer Systems book (tomos → verified Spanish)

Repo: `~/Documents/SARCTIANN/RUST/score2ebook` (git, branch `main`).
Book project: `~/Documents/s2eProjects/computer-systems/tomos/`
- 22 source slices: `Computer Systems A Programmers Perspective (3rd)-slice-NN.S2E` (NN = 01..22)
- translated siblings: same name with suffix `.es.S2E`
Notes: `~/Documents/s2eSources/COMPUTER_SYSTEMS_NOTES.md`

You are one fresh session in an autonomous loop: the maintainer is not present and will
not answer questions. Make a defensible decision yourself and keep moving.
**One invocation = ONE tomo (the first unfinished one), verified, translated, reported.**

## First read

- `AGENTS.md` — layout, working rules.
- `~/.hermes/skills/software-development/score2ebook-dev/references/tomo-workflow.md` — the
  ordered mechanics of a tomo pass and its pitfalls.
- `.agents/skills/score2ebook/SKILL.md`, `.agents/skills/score2ebook-book/SKILL.md`,
  `.agents/skills/score2ebook-translate/SKILL.md` (+ their `references/`).
- `~/Documents/s2eSources/COMPUTER_SYSTEMS_NOTES.md` — the book's defects and decisions.
- `git log --oneline -8` and `git status --short`.

## Work order

Take the FIRST tomo NN in 01..22 whose `.es.S2E` sibling is missing or incomplete.
"Complete" = inside its `project.json`: `translation.status == "complete"`, every page
`translation.status == "translated"`, every text block `translation.language == "es"`.
(State on entry: slice-01 done; slices 02..22 pending and still carrying the old music-mode
detection — `detection_mode` unset, near-zero regions.)
If all 22 tomos are complete → report `ITEM_STATUS: complete` (no version bump here — the
maintainer cuts the release).

### A tomo pass (slice NN)

1. Build first if the tree moved: `cargo build --release -p s2e` → `~/.cache/cargo-target/release/s2e`
   (the cargo target dir is redirected; there is no repo-local `target/`).
2. Open a live session on the source slice (stdin must stay open):
   `tail -f /dev/null | ~/.cache/cargo-target/release/s2e api --source "<tomos>/<slice NN>.S2E" --transport jsonl --port 8765`
   in the background, then work through the s2e MCP tools (`s2e_sessions_list` →
   `s2e_connect` → `get_meta` / `get_page` / `edit_page` / `update_text` /
   `update_translation` / `update_page_translation` / `save` …); the same routes over HTTP
   at `http://127.0.0.1:8765` are the fallback.
3. Detection in book mode (the saved model is the old music one): `GET /api/meta` → copy the
   WHOLE `settings` object → set only `detection_mode: "book"` → `PUT /api/settings` with the
   whole object → `POST /api/detect` → poll `GET /api/meta` `progress` until `state == "ready"`.
4. Verify and correct (tomo-workflow §3–§5): compare page text with the gs text layer; check
   `text_repair`, `Heading` blocks / chapters, Figure and Formula regions against the
   `possible_figure` findings; fix false positives in the project
   (`edit_page {"page": n, "edit": {"op":"region","id":<id>,"kind":null}}`), never by
   patching the PDF. Record defects in the notes file.
5. Save the source slice (`POST /api/save` / `s2e_save`) so the book-mode model sticks.
6. Translate to Spanish per `.agents/skills/score2ebook-translate/SKILL.md`:
   `PUT /api/translation {"source_language":"en","target_language":"es","source_bundle":"<slice file name>","status":"in_progress"}`;
   per page `PUT /api/page/{n}/text` with the full array of translated strings (same order and
   length; never translate `Code` blocks; headings and captions translate in place; no
   `<<traducción>>` marker for normal text), then
   `PUT /api/page/{n}/translation {"status":"translated","blocks":[ids]}`; skip pages already
   translated (resumable); finish with `PUT /api/translation {"status":"complete"}` then
   `POST /api/save {"bundle":"<tomos>/<slice NN>.es.S2E"}`.
   Style rules are in tomo-workflow §6 (brands/names stay in English: CS:APP, Y86-64, Linux,
   gcc; TOC numbering and page numbers intact; ⊙(a) and `• • •` untouched; pipeline →
   segmentación, threads → hilos, heap → montón).
7. Verify the sibling (Python `zipfile` over both `.S2E`s): same page count, same `text[]`
   and `absorbed` block counts per page, same `source.pdf` sha256 in both files, every page
   `translation.status == "translated"` with every text block `translation.language == "es"`,
   `series.language` and `settings.language` == `es`, project `translation.status ==
   "complete"`. Read a couple of translated pages to sanity-check the Spanish.
8. Record in the notes file: tomo NN, page range, defects fixed, terminology choices.
9. Close the session (kill the `s2e api` you started).

### When the program is short

If the pass needs something the program, the API, the skills or the MCP tools do not have
(crash, wrong detection, missing route, missing tool): fix it in the repo — code + regression
test, `cargo test --workspace` green, docs in the same commit (`README.md`, `docs/mcp.md`,
the skill under `.agents/skills/`, and `SKILL_FILES` in BOTH `crates/cli/src/skills.rs` and
`crates/mcp/src/skills.rs`), conventional commit on `main`. **Pushing to main is a release:**
run `cargo run -p xtask -- release patch` — it bumps ONLY the patch number (never minor or
major: the maintainer asks for those), commits `chore(release): vX`, tags `vX` and pushes
`main` + tag, which fires CI's release. Never push with `S2E_SKIP_VERSION=1`. Then rebuild
`cargo build --release -p s2e`; restart the live session (the running process keeps the code
it started with); redo the by-hand edits a re-detect wiped; continue the tomo.

## Rules

- Never edit the source PDF or another tomo; write only the current slice and its `.es.S2E`
  sibling (plus the notes file).
- Do not bump minor or major versions; the maintainer asks for those. A push to main is always
  a patch release via `cargo run -p xtask -- release patch` (never `S2E_SKIP_VERSION=1`).
- `docs/superpowers/` is gitignored — never `git add -f` it.
- Zero-based page indices in model/API (`PUT /api/page/{n}`); 1-based CLI page flags.
- After direct HTTP writes the next MCP call may answer "Something changed in the s2e
  session…": call `get_page {page}` (or `get_meta`) and retry once.
- Stage only your files; no `.DS_Store`, no build artefacts.

## Report

End your reply with exactly:

```
SLICE: <tomo NN — one-line>
FILES: <comma-separated changed paths>
TESTS: <cargo test --workspace result, or "no code change">
ITEM_STATUS: done <summary of the tomo>
```

or, if you could not finish anything committable,

```
SLICE: <one-line title>
ITEM_STATUS: blocked <concrete reason, so the next run can continue>
```
