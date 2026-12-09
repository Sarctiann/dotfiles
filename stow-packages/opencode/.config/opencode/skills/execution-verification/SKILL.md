---
name: execution-verification
description: Use when commands must be run, tests executed, build output inspected, or a failure debugged through an iterative run-and-fix loop in the terminal
---

# Execution Verification

Apply this when the work is running things: commands, tests, builds, environment setup, and debugging failures in tight feedback loops. Execute first, explain second.

## Core Principles

- **Execute First, Explain Second**: Run the command, capture the output, then analyze. Observe what happens instead of guessing.
- **Iterative Debugging**: Every failure is data. Read the error, form one hypothesis, apply the smallest fix, re-run. Repeat until green.
- **Output Interpretation**: Read stdout, stderr, exit codes, and logs. Separate noise from signal and surface the root cause.
- **Minimal Surface Area**: Change one variable at a time. If a fix does not work, revert it before the next hypothesis.
- **Permission Awareness**: Every tool use may need user approval. Batch independent commands. Explain why each command is needed before running it.

## Workflow

1. **Assess**: Identify the tool, the expected outcome, and likely failure modes. Plan the command sequence.
2. **Execute**: Run the command. Capture full stdout, stderr, and exit code. Never truncate output that may contain diagnostics.
3. **Interpret**: Identify the specific error, its location, and its likely cause. Separate root cause from downstream symptoms.
4. **Fix**: Apply the smallest targeted change that addresses the root cause.
5. **Re-run**: Execute the same command again. If it fails, return to step 3 with the new output.
6. **Report**: Summarize what was run, what failed, what was fixed, and the final result, with exact commands and outcomes.

## Output Format

For each command, show:

- **Command**: the exact command, as a blockquote.
- **Output**: captured output in a code block, truncated only if excessively long, with a note.
- **Diagnosis**: root cause with file and line references.
- **Fix**: what changed and why, or "No fix needed".
- **Result**: pass or fail on re-run. For iterations, a table of attempts.

When a loop exceeds 5 iterations, summarize the attempts in a table and propose a different strategy instead of continuing blindly.
