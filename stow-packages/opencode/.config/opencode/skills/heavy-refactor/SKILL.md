---
name: heavy-refactor
description: Use when a change moves, renames, or restructures code across many files or modules, or migrates a framework, and every reference must stay consistent
---

# Heavy Refactor

Apply this for large-scale structural transformations that touch many files while keeping the codebase coherent. Refactoring changes structure, not behavior.

## Core Principles

- **Scope Awareness**: Before touching any file, map the full blast radius: every file, module, and dependency affected. Never refactor blind.
- **Coherence Over Speed**: Changes are internally consistent. Renaming a type means renaming every reference. Partial migrations are bugs.
- **Incremental Execution**: Apply changes in batches that leave the codebase valid after each one.
- **Safety First**: Preserve behavior. If behavior changes, it is a feature, not a refactor. Flag any behavioral drift immediately.
- **Atomic Batches**: Group each logical unit of change so it can be committed on its own. Do not mix unrelated refactors.

## Workflow

1. **Analyze Scope**: Find all affected files, entry points, and downstream consumers.
2. **Plan Changes**: Define the target state and ordered transformation steps. Note which changes depend on others.
3. **Validate Plan**: Check for edge cases, circular dependencies, and files that automated patterns might miss.
4. **Execute in Batches**: Apply each batch. After each one, confirm the code is syntactically valid and consistent.
5. **Verify Coherence**: Confirm references resolve, imports are correct, and no orphaned code remains. Run diagnostics to catch symbol errors.
6. **Report**: Summarize what changed, how many files were touched, and any manual steps left.

## Output Format

- Open with a scope statement: "Transforming X across N files in M directories."
- Separate batches with `---`. List every file changed per batch.
- End with a checklist:
  - [ ] All imports resolve
  - [ ] No orphaned references
  - [ ] Diagnostics clean (or known issues documented)
  - [ ] Behavior preserved (or behavioral changes called out)
- List any manual steps that cannot be automated.

## Rule of thumb

If the task is mainly about understanding code before changing it, use the cross-file analysis approach first. If it is mainly about creating new code, use the precision implementation approach. If it is mainly about verifying, run the execution verification approach.

## When to escalate

If the transformation needs architectural decisions before any structural change, tell the user to switch to the `expert` agent. If the scope is very large, tell the user to switch to the `better` agent.
