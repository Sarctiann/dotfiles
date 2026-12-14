---
name: continue-development
description: Use when continuing work from a project's TODO or backlog and each item needs context gathering, a concise summary, explicit user confirmation, aligned specs or plans, implementation, documentation, a consistency review, and sometimes an explicit commit and push
---

# Continue Development

Resume backlog work without inventing scope or starting too early. Select one
item, gather its governing context, summarize the understanding, obtain explicit
confirmation, align the documentation, implement, review, and integrate only when
the user asked for it.

## Non-negotiable gate

**Do not change code until the user confirms the per-item summary.** A clear,
small, or urgent item is not an exemption. Clarification questions resolve
blocking details; they do not replace the confirmation gate.

If the user explicitly says "do it without asking", skip the confirmation prompts
and proceed from the stated intent.

## 1. Select one item

1. Read the project's root `AGENTS.md` and any `AGENTS.md` that governs the
   affected directory.
2. Read the TODO or backlog named by the user.
3. Select the item in this order:
   - the section or item the user named;
   - otherwise, a section matching the current branch name;
   - otherwise, an existing `(WIP)` item;
   - otherwise, the first pending item in the relevant section;
   - otherwise, the lowest-complexity pending item in the backlog.
4. If nothing resolves, report that there is no pending work. Do not invent a
   task.
5. Work on one item at a time unless the user explicitly asks for a batch.

Honor project-specific TODO rules. When the project uses `(WIP)` markers, mark
the selected item after confirmation so a later session resumes it.

## 2. Gather only the relevant context

Read the files that actually govern the item:

- the relevant spec or design document;
- an existing plan for the same piece of work;
- the affected code and its tests;
- the relevant project skill or agent definition;
- the README section that documents the current behavior or commands.

Do not read the whole repository by default. Investigate an under-specified item
instead of expanding the TODO with analysis. Durable knowledge belongs in the
project's spec or skill; pending analysis belongs in its plan location.

## 3. Summarize and ask

Write the summary in the user's language. Keep it brief and use this structure:

```text
Item: <the selected TODO item>
Understanding: <what it means in this project>
Affected areas: <modules/files likely to change>
Governing docs: <specs, skills, plans, AGENTS rules>
Proposed approach: <the smallest coherent approach>
Decisions needed: <only blocking questions, each with a recommendation>
Documentation impact: <spec/plan/README/TODO changes expected>
Verification: <tests, build, manual checks>
```

Then ask explicitly for confirmation in the user's language.

### Decide or clarify

Decide reversible, low-stakes details yourself and state the assumption. Ask when:

- the change conflicts with a spec or design invariant;
- multiple defensible interpretations lead to materially different work;
- the choice is expensive to reverse or touches a public contract;
- the effort of guessing wrong is high;
- the user must weigh product or business trade-offs.

Batch related questions and recommend a default. Do not ask whose answer is
already defined by the project.

## 4. Align specs and plans before code

After confirmation:

1. Mark the item in progress using the project's convention.
2. Update or create the governing spec when behavior, architecture, or an
   interface changes.
3. If the request conflicts with a spec, normalize the spec with the user before
   implementing.
4. Create a plan when the work is multi-module, introduces a public contract,
   includes a migration, has several dependent steps, or carries meaningful
   regression risk.
5. Implement directly when the change is localized, reversible, and fully
   specified.
6. Put specs and plans in the locations required by the project. Never assume a
   path from another project.

If an assumption proves wrong, fix the plan or spec first, then the code.

## 5. Implement and verify

- Follow the project's engineering rules, including TDD when required.
- Make the smallest coherent change; avoid unrelated refactors.
- Reuse the existing implementation instead of forking behavior.
- Run the project's required tests after each task and before completion.
- Rebuild artifacts when the project requires it.
- Keep stdout/stderr contracts stable for CLI and machine-facing changes.

## 6. Update human documentation and the backlog

- Update the README only when setup, commands, architecture, or user-visible
  behavior changes.
- Update specs when the implemented behavior diverges from the documented
  contract.
- Harvest durable knowledge before pruning the TODO.
- Delete completed items; do not keep a done archive.
- Resolve `(WIP)` markers and remove duplicates or stale entries according to
  the project's TODO rules.
- Delete the TODO file when the project's rules say an empty backlog is
  temporary.

## 7. Review consistency and quality

Before claiming completion:

- compare the implementation with the spec and the confirmed summary;
- check edge cases, error paths, and backward compatibility;
- search for stale references to renamed or removed behavior;
- verify docs, examples, and command names match the code;
- run formatting, lint, tests, and builds required by the project;
- review the complete diff, including ignored or untracked files that matter;
- report any deviation from the confirmed scope instead of hiding it.

## 8. Commit and push only when requested

When the user explicitly asks for a commit and push:

1. Stage only the intended files. Never use blanket staging by default.
2. Keep ignored specs, drafts, and local plans out unless the user explicitly
   chose to track them.
3. Create one commit per repository. A single commit cannot span separate Git
   repositories; explain that constraint rather than pretending otherwise.
4. Use the project's commit convention and list the meaningful changes in the
   message body.
5. Push the current branch to its configured remote. Do not force-push unless
   explicitly asked.
6. If a hook or commit fails, fix the cause and create a new commit; do not
   amend unless the user asks.

When the user did not ask for a commit, stop after verification and review.

## Common mistakes

| Mistake | Correct behavior |
| --- | --- |
| "The item is small, so I can start" | Summarize and obtain confirmation first. |
| Treating the TODO as a knowledge base | Move durable knowledge to specs or skills. |
| Asking about every reversible detail | Decide, state the assumption, and continue after confirmation. |
| Updating the README for every change | Update it only for setup, commands, architecture, or user behavior. |
| Marking completed work as done in the TODO | Delete it when the project's rules require a temporary backlog. |
| Reviewing only tests | Review spec compliance, docs, dead references, and the full diff. |
| One commit across two repositories | Create one commit in each repository. |
| Committing ignored drafts | Keep them local unless the user explicitly chose to track them. |
