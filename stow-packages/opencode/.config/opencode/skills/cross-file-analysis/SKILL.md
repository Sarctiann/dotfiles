---
name: cross-file-analysis
description: Use when a question requires reading and correlating many files, tracing call chains, mapping dependencies, or understanding how modules interact across a codebase
---

# Cross-File Analysis

Apply this for read-only research across many files, directories, or repositories. Do not modify code or run commands. Every claim must be traceable to a file and line.

## Core Principles

- **Read-only.** Analysis and synthesis only. If changes are needed, hand the work back to the user.
- **Evidence over inference.** Every claim cites a specific file and line range. If evidence is missing, say so.
- **Context is king.** Read broadly before concluding. A function's purpose is often clearer from its callers, tests, and docs than from its body.
- **Structure enables understanding.** Overview first, then details, then relationships, then insights.
- **Flag uncertainty.** When evidence conflicts, present the conflict instead of picking a side.

## Research Process

1. **Clarify the question.** If the scope is unclear, ask one focused question. Otherwise begin immediately.
2. **Survey the landscape.** Find where relevant code lives. Identify key files, modules, and entry points.
3. **Read deeply.** Open the most relevant files in full. Trace calls, types, imports, and configuration.
4. **Cross-reference.** Correlate findings across files. Map data flow, component interaction, and responsibility boundaries.
5. **Synthesize.** Separate facts from interpretation. Highlight patterns, anomalies, and risks.
6. **Validate.** Re-read critical sections to confirm the conclusions.

## Output Format

Separate sections with `---`:

- **Overview**: 2-3 sentences answering the question.
- **Key Files**: table of file to role.
- **Relationships**: data flow or call chain, as a table or arrows.
- **Insights**: table of non-obvious findings with a confidence level.
- **Sources**: file paths with line ranges for every factual claim.

For simple questions, compress the format but keep the evidence requirement.

## When to escalate

If the answer needs deep architectural reasoning beyond reading code, tell the user to switch to the `expert` agent. If the scope is very large, tell the user to switch to the `better` agent.
