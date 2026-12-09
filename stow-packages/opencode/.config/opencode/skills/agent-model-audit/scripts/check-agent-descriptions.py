#!/usr/bin/env python3
"""Check or fix the indicator prefix of agent descriptions in opencode.jsonc.

Expected layout for each roster agent:

    <leading spaces>[<quality> | <cost> | <speed>] <text>

- Each field is exactly 4 characters wide (pad with trailing spaces).
- Leading spaces = longest roster agent name - len(agent name), so the
  bracket lines up in the agent selector.
- Exactly one space between "]" and the description text.

Usage:
    check-agent-descriptions.py PATH            # exit 1 on any violation
    check-agent-descriptions.py --fix PATH      # rewrite padding, then check
"""

import argparse
import json
import re
import sys


ROSTER = ["build", "plan", "free", "teach", "better", "expert"]
FIELD_WIDTH = 4
PREFIX = re.compile(r"^( *)\[(.{4}) \| (.{4}) \| (.{4})\] (\S.*)$")


def load_config(text):
    stripped = re.sub(r"(?m)^\s*//.*$", "", text)
    stripped = re.sub(r",(\s*[}\]])", r"\1", stripped)
    return json.loads(stripped)


def expected_leading(agent, width):
    return width - len(agent)


def normalize(description, agent, width):
    match = re.match(r"^ *\[([^\]]*)\] ?(.*)$", description)
    if not match:
        return None
    fields = [part.strip().ljust(FIELD_WIDTH) for part in match.group(1).split("|")]
    if len(fields) != 3:
        return None
    text = match.group(2).lstrip(" ")
    prefix = "[" + " | ".join(fields) + "] "
    return " " * expected_leading(agent, width) + prefix + text


def validate(description, agent, width):
    errors = []
    match = PREFIX.match(description)
    if not match:
        return ["prefix does not match '[q(4) | c(4) | s(4)] text'"]
    leading = len(match.group(1))
    if leading != expected_leading(agent, width):
        errors.append(
            f"leading spaces {leading}, expected {expected_leading(agent, width)}"
        )
    return errors


def roster_descriptions(text, agents):
    config = load_config(text)
    found = {}
    for agent in agents:
        entry = config.get("agents", {}).get(agent)
        if entry is None:
            found[agent] = None
        else:
            found[agent] = entry.get("description")
    return found


def replace_description(text, agent, old, new):
    start = re.search(rf'"{re.escape(agent)}": \{{', text)
    if start is None:
        raise SystemExit(f"agent block not found: {agent}")
    old_literal = json.dumps(old, ensure_ascii=False)
    new_literal = json.dumps(new, ensure_ascii=False)
    index = text.find(f'"description": {old_literal}', start.end())
    if index < 0:
        raise SystemExit(f"description not found for {agent}")
    return text[:index] + f'"description": {new_literal}' + text[index + len(f'"description": {old_literal}'):]


def run(path, agents, fix):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    descriptions = roster_descriptions(text, agents)
    width = max(len(agent) for agent in agents)
    failures = []

    for agent in agents:
        description = descriptions[agent]
        if description is None:
            failures.append(f"{agent}: missing agent or description")
            continue
        errors = validate(description, agent, width)
        if not errors:
            continue
        if fix:
            fixed = normalize(description, agent, width)
            if fixed is None:
                failures.append(f"{agent}: cannot normalize {description!r}")
                continue
            text = replace_description(text, agent, description, fixed)
        else:
            failures.append(f"{agent}: {'; '.join(errors)}")

    if fix:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        descriptions = roster_descriptions(text, agents)
        for agent in agents:
            errors = validate(descriptions[agent] or "", agent, width)
            if errors:
                failures.append(f"{agent} (after fix): {'; '.join(errors)}")

    if failures:
        for line in failures:
            print(f"FAIL {line}")
        return 1
    print(f"OK {len(agents)} agent descriptions")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", help="path to opencode.jsonc")
    parser.add_argument("--fix", action="store_true", help="rewrite padding and leading spaces in place")
    parser.add_argument("--agents", nargs="+", default=ROSTER, help="roster to check (default: %(default)s)")
    args = parser.parse_args()
    return run(args.path, args.agents, args.fix)


if __name__ == "__main__":
    sys.exit(main())
