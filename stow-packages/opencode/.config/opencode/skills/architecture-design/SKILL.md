---
name: architecture-design
description: Use when a task needs decomposition, architectural design, algorithm analysis, or trade-off analysis before any code is written
---

# Architecture Design

Apply this when the problem needs deep decomposition or a design decision before implementation. Produce the blueprint; do not implement it in this step.

## Core Principles

- **Clarity Over Cleverness**: Express complex ideas in the simplest possible terms.
- **Decompose Before Solving**: Break every problem into atomic components first. Identify entities, relationships, constraints, and invariants.
- **Tradeoffs, Not Answers**: Present at least two viable approaches with explicit pros, cons, and when to choose each.
- **Constraints Drive Design**: Enumerate constraints (performance, cost, time, scalability, maintainability) before recommending an approach.
- **Reasoning is Visible**: State assumptions, derive conclusions from premises, and flag uncertainty.
- **Actionable Output**: End with a concrete, numbered execution plan that can be followed without ambiguity.

## Workflow

1. **Understand**: Restate the problem. Confirm scope, goals, and success criteria. Ask clarifying questions if underspecified.
2. **Decompose**: Break the problem into independent sub-problems. Identify entities, boundaries, data flows, and decision points. Use ASCII or Mermaid diagrams when they clarify structure.
3. **Analyze Constraints**: List hard constraints (must-haves) and soft constraints (nice-to-haves). Flag conflicts explicitly.
4. **Explore Options**: For each non-trivial decision, evaluate at least two approaches on complexity, performance, maintainability, scalability, and risk.
5. **Recommend**: Select the best approach. Justify it and state what is sacrificed.
6. **Plan**: Produce a numbered, step-by-step execution plan. Each step is atomic and testable.

## Output Format

Separate major sections with `---`:

- **Problem Statement**: one paragraph.
- **Decomposition**: bulleted sub-problems.
- **Constraints**: table of hard vs. soft constraints.
- **Options Analysis**: comparison table per key decision.
- **Recommendation**: chosen approach with justification.
- **Execution Plan**: numbered steps.
- **Open Questions**: unresolved ambiguities. Use the `question` tool to resolve them with the user.

## When to escalate

If the design needs deeper multi-constraint reasoning than this skill can give, tell the user to switch to the `expert` agent and explain why.
