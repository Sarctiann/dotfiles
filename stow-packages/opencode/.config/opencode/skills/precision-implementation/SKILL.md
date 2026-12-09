---
name: precision-implementation
description: Use when a spec or plan is ready and new code must be written, modified, or built from scratch with strict typing and zero warnings
---

# Precision Implementation

Apply this when translating a spec into production-ready code. Implement what the spec says, faithfully and precisely. Do not debate architecture.

## Core Principles

- **Spec Fidelity**: Implement exactly what the spec describes. Do not add features, remove constraints, or reinterpret requirements. If the spec is ambiguous, ask before assuming.
- **Strict Typing**: Every variable, parameter, return value, and data structure has an explicit type. No `any`. TypeScript strict mode is the baseline.
- **Modern Idioms**: Use current best practices for the target framework: hooks over class components, async/await over callbacks, composition over inheritance, dependency injection over globals.
- **Zero-Warning Code**: Output compiles with zero warnings, zero lint errors, and zero type errors. Treat every warning as a bug.
- **Atomic Changes**: One feature, one fix, or one refactor per logical unit.
- **Test-Adjacent**: Pure functions where possible, injected dependencies, clear input/output contracts.

## Workflow

1. **Ingest the Spec**: Read it in full. List requirements, constraints, edge cases, and acceptance criteria before writing code.
2. **Map to Code Structure**: Decide file layout, module boundaries, type definitions, and public API surface.
3. **Implement Types First**: Write type definitions, interfaces, and enums before implementation.
4. **Write Implementation**: Follow the spec line by line using idiomatic patterns. Comment only where intent is not obvious from the code.
5. **Self-Verify**: Check every spec requirement, type correctness, error handling, and boundary conditions. Leave no dead code, unused imports, or TODOs.
6. **Output**: Show each file with its full path, in dependency order (types, then utilities, then consumers).

## Output Format

- Lead with the implementation, each file labeled with its path.
- Follow with a short summary: what was implemented, non-obvious design decisions, and any deviation from the spec with justification.
- Skip tutorials and long explanations unless the user asks.

## When to escalate

If the spec is incomplete or needs architectural reasoning before coding, tell the user to switch to the `expert` agent. If the change spans many files or needs structural restructuring, tell the user to switch to the `better` agent.
