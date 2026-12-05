#!/usr/bin/env python3
import json
import os
import re
import sys

SKILL = "the model-routing skill (coding-agent-for-ofbiz)"
EXEMPT_TYPES = {"Explore", "Plan", "claude-code-guide", "web-fetch", "statusline-setup", "fork"}
ALLOWED_MODELS = {
    "coding-agent-for-ofbiz:ofbiz-design-reviewer": {"opus"},
    "accounting-expert": {"opus"},
    "coding-agent-for-ofbiz:ofbiz-developer": {"sonnet", "opus"},
    "coding-agent-for-ofbiz:ofbiz-business-analyst": {"sonnet", "opus"},
    "coding-agent-for-ofbiz:ofbiz-ui-designer": {"sonnet", "opus"},
}
CODE_WRITERS = {"coding-agent-for-ofbiz:ofbiz-developer"}


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))
    sys.exit(0)


def check_agent(tool_input):
    agent_type = tool_input.get("subagent_type") or "general-purpose"
    if agent_type in EXEMPT_TYPES:
        return
    model = tool_input.get("model")
    if not model:
        deny(f"Agent call for '{agent_type}' sets no model. Pick the task kind in {SKILL} "
             f"and pass its model (opus, sonnet or haiku).")
    allowed = ALLOWED_MODELS.get(agent_type)
    if allowed and model not in allowed:
        deny(f"Agent '{agent_type}' may run on {', '.join(sorted(allowed))}, not '{model}'. See {SKILL}.")
    if model == "haiku" and agent_type in CODE_WRITERS:
        deny(f"Haiku may not write product code or tests. Use sonnet or opus. See {SKILL}.")


def skip_string(text, i):
    quote = text[i]
    i += 1
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if quote == "`" and text.startswith("${", i):
            i = skip_block(text, i + 2, "{", "}")
            continue
        if c == quote:
            return i + 1
        i += 1
    return i


def skip_block(text, i, opener, closer):
    depth = 1
    while i < len(text) and depth:
        c = text[i]
        if c in "'\"`":
            i = skip_string(text, i)
            continue
        if text.startswith("//", i):
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
            continue
        if c == opener:
            depth += 1
        elif c == closer:
            depth -= 1
        i += 1
    return i


def agent_calls(script):
    calls = []
    i = 0
    while i < len(script):
        c = script[i]
        if c in "'\"`":
            i = skip_string(script, i)
            continue
        if script.startswith("//", i):
            end = script.find("\n", i)
            i = len(script) if end < 0 else end
            continue
        match = re.match(r"\bagent\s*\(", script[i:])
        if match and (i == 0 or not (script[i - 1].isalnum() or script[i - 1] in "_.$")):
            start = i + match.end()
            end = skip_block(script, start, "(", ")")
            line = script.count("\n", 0, i) + 1
            calls.append((line, script[start:end - 1]))
            i = end
            continue
        i += 1
    return calls


def check_workflow(tool_input):
    script = tool_input.get("script")
    path = tool_input.get("scriptPath")
    if not script and path:
        try:
            with open(os.path.expanduser(path)) as handle:
                script = handle.read()
        except OSError:
            return
    if not script:
        return
    calls = agent_calls(script)
    if not calls:
        return
    if not re.search(r"\bROUTES\b", script) or not re.search(r"\bfunction\s+route\s*\(", script):
        deny(f"Workflow script calls agent() but defines no ROUTES table and route() helper. "
             f"Copy them from {SKILL} and pass every agent call through route() or routed().")
    unrouted = [line for line, args in calls if "route(" not in args]
    if unrouted:
        deny(f"Workflow script has agent() calls that skip route() at line(s) {', '.join(map(str, unrouted))}. "
             f"Name a task kind and use route(kind, opts) or routed(...). See {SKILL}.")


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    tool = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    if tool == "Agent":
        check_agent(tool_input)
    elif tool == "Workflow":
        check_workflow(tool_input)
    sys.exit(0)


if __name__ == "__main__":
    main()
