#!/usr/bin/env python3
import json
import os
import re
import sys

RULINGS_FILE = os.path.join(".claude", "data-model-rulings.json")
DESIGN_SKIP_NAMES = {"README.md"}
DESIGN_SKIP_FOLDERS = {"record", "open-findings"}
ENTITY_TAG = re.compile(r"<(entity|view-entity|extend-entity)\b([^>]*)>(.*?)</\1>", re.S)
ENTITY_NAME = re.compile(r'entity-name\s*=\s*"([^"]+)"')
FIELD_NAME = re.compile(r'<field\b[^>]*\bname\s*=\s*"([^"]+)"')
ALIAS_NAME = re.compile(r'<alias\b[^>]*\bname\s*=\s*"([^"]+)"')
ENTITY_PATH = r"\S*(entitydef/\S*|entitymodel\S*\.xml)"
DESIGN_PATH = r"\S*docs/\S*design/\S*\.md"
RULINGS_PATH = r"\S*data-model-rulings\.json"
WRITE_INTO = (
    r">>?\s*['\"]?{path}",
    r"\btee\s+(-a\s+)?['\"]?{path}",
    r"\b(sed|perl)\s+(\S+\s+)*-[a-zA-Z]*i\b[^|;&]*{path}",
    r"\b(cp|mv|install|rsync)\b[^|;&]*\s['\"]?{path}['\"]?\s*($|[|;&])",
)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))
    sys.exit(0)


def is_entity_file(path):
    parts = os.path.normpath(path).split(os.sep)
    name = parts[-1]
    return name.endswith(".xml") and ("entitydef" in parts[:-1] or "entitymodel" in name)


def is_design_file(path):
    parts = os.path.normpath(path).split(os.sep)
    name = parts[-1]
    if not name.endswith(".md") or name in DESIGN_SKIP_NAMES:
        return False
    folders = parts[:-1]
    if DESIGN_SKIP_FOLDERS.intersection(folders):
        return False
    return "docs" in folders and "design" in folders


def read_text(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return ""


def apply_edit(text, old, new, replace_all):
    if old not in text:
        return None
    return text.replace(old, new) if replace_all else text.replace(old, new, 1)


def content_after(tool, tool_input, path):
    if tool == "Write":
        return read_text(path), tool_input.get("content") or ""
    before = read_text(path)
    after = before
    edits = tool_input.get("edits") if tool == "MultiEdit" else [tool_input]
    for edit in edits or []:
        changed = apply_edit(after, edit.get("old_string") or "", edit.get("new_string") or "",
                             bool(edit.get("replace_all")))
        if changed is None:
            return before, None
        after = changed
    return before, after


def declared(text):
    names = set()
    for kind, attributes, body in ENTITY_TAG.findall(text):
        match = ENTITY_NAME.search(attributes)
        if not match:
            continue
        entity = match.group(1)
        if kind != "extend-entity":
            names.add((entity, None))
        if kind == "extend-entity":
            names.add((entity, "extend-entity"))
        pattern = ALIAS_NAME if kind == "view-entity" else FIELD_NAME
        for field in pattern.findall(body):
            names.add((entity, field))
    return names


def find_rulings(path):
    folder = os.path.dirname(os.path.abspath(path))
    while True:
        candidate = os.path.join(folder, RULINGS_FILE)
        if os.path.isfile(candidate):
            try:
                with open(candidate, encoding="utf-8") as handle:
                    return json.load(handle).get("rulings") or []
            except (OSError, ValueError):
                return []
        parent = os.path.dirname(folder)
        if parent == folder:
            return []
        folder = parent


def approved(item, rulings):
    entity, field = item
    for ruling in rulings:
        if ruling.get("entity") != entity or not ruling.get("id"):
            continue
        fields = ruling.get("fields")
        if field is None or fields is None or field in fields:
            return True
        if field == "extend-entity" and ruling.get("extend"):
            return True
    return False


def describe(item):
    entity, field = item
    if field is None:
        return f"new entity {entity}"
    if field == "extend-entity":
        return f"extend-entity on {entity}"
    return f"new field {entity}.{field}"


def check_entity_file(tool, tool_input, path):
    before, after = content_after(tool, tool_input, path)
    if after is None:
        return
    added = declared(after) - declared(before)
    if not added:
        return
    rulings = find_rulings(path)
    blocked = sorted(describe(item) for item in added if not approved(item, rulings))
    if not blocked:
        return
    deny("This edit changes the OFBiz data model: " + ", ".join(blocked) + ". "
         "A new entity, field or extend-entity is a rare flag. Write the data statement, map it to "
         "the existing trunk entities (UDM pattern first), and bring any unmapped statement to the "
         "Expert User. Only a ruling recorded in " + RULINGS_FILE + " "
         "({\"rulings\": [{\"id\": ..., \"entity\": ..., \"fields\": [...]}]}) lets this edit through.")


def section(text, title):
    heading = re.search(r"^(#{1,6})\s*" + title + r"\b[^\n]*\n", text, re.M | re.I)
    if not heading:
        return None
    level = len(heading.group(1))
    following = re.compile(r"^#{1," + str(level) + r"}\s", re.M)
    end = following.search(text, heading.end())
    return text[heading.end():end.start() if end else len(text)]


def statement_lines(body):
    statements = []
    for line in body.splitlines():
        if re.match(r"\s*([-*]|\d+[.)])\s+\S", line):
            statements.append(line.strip())
        elif statements and line.startswith((" ", "\t")) and line.strip():
            statements[-1] += " " + line.strip()
    return statements


def check_design_file(tool, tool_input, path):
    _, after = content_after(tool, tool_input, path)
    if after is None:
        return
    statements = section(after, "Data statements")
    problems = []
    if statements is None:
        problems.append("no 'Data statements' section")
    else:
        lines = statement_lines(statements)
        if not lines:
            problems.append("the 'Data statements' section lists no statement")
        unmapped = [line for line in lines
                    if not re.search(r"\(.*\)\s*\.?$", line) and "FLAG" not in line]
        if unmapped:
            problems.append(f"{len(unmapped)} data statement(s) have no mapping in brackets and no FLAG, "
                            f"first: {unmapped[0][:120]}")
    if section(after, "Data mapping") is None:
        problems.append("no 'Data mapping' section")
    if section(after, "Flags for the Expert User") is None:
        problems.append("no 'Flags for the Expert User' section")
    if problems:
        deny("This design skips HEMP technical design steps: " + "; ".join(problems) + ". "
             "Write data statements for every activity, each ending with its trunk mapping in brackets, "
             "for example '- Task has a status. (WorkEffort.statusId)'. Mark a statement with no honest "
             "mapping FLAG and list it under 'Flags for the Expert User'. Add a 'Data mapping' section "
             "for screens, system interfaces and automated processes (write 'None' when there are none).")


def writes_into(command, path):
    return any(re.search(pattern.format(path=path), command) for pattern in WRITE_INTO)


def check_shell(command):
    if command.lstrip().startswith("git "):
        return
    if writes_into(command, ENTITY_PATH):
        deny("Shell commands may not write OFBiz entity definitions. Use Write or Edit, so the data "
             "model gate can check the change.")
    if writes_into(command, RULINGS_PATH):
        deny("Shell commands may not write " + RULINGS_FILE + ". The main session records rulings "
             "with Write or Edit.")
    if writes_into(command, DESIGN_PATH):
        deny("Shell commands may not write design documents. Use Write or Edit, so the design gate "
             "can check for data statements and mappings.")


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    tool = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    if tool == "Bash":
        check_shell(tool_input.get("command") or "")
        sys.exit(0)
    path = tool_input.get("file_path")
    if tool not in ("Write", "Edit", "MultiEdit") or not path:
        sys.exit(0)
    if os.path.normpath(path).endswith(RULINGS_FILE) and payload.get("agent_type"):
        deny("Only the main session records Expert User rulings in " + RULINGS_FILE + ". "
             "Bring the flag to the Expert User through the main session.")
    if is_entity_file(path):
        check_entity_file(tool, tool_input, path)
    elif is_design_file(path):
        check_design_file(tool, tool_input, path)
    sys.exit(0)


if __name__ == "__main__":
    main()
