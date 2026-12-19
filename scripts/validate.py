#!/usr/bin/env python3
"""Validate TOP1% Builder Mind against the Agent Skills spec and Claude Code plugin rules.

Checks:
- skills/<name>/SKILL.md: Agent Skills frontmatter (https://agentskills.io/specification)
- .claude-plugin/plugin.json + .claude-plugin/marketplace.json (Claude Code plugin rules)
- hooks/hooks.json, evals/*.json, memory/decisions.jsonl
- bundled resources exist and stay in sync with mindset/ and templates/

Usage: python3 scripts/validate.py [ROOT] [--strict]
Exit code 0 = valid, 1 = errors (or warnings with --strict).
"""
import json
import pathlib
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MARKET_NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]*$")
RESERVED_MARKETPLACE = {
    "constructor", "toString", "valueOf", "hasOwnProperty", "isPrototypeOf",
    "propertyIsEnumerable", "toLocaleString", "__proto__", "claude-plugins-official",
}
RESERVED_PLUGIN_PREFIX = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")
RESERVED_PLUGIN_NAMES = {"claude", "anthropic", "anthropics", "claude-code", "claude-mods"}
PLUGIN_FIELDS = {
    "$schema", "name", "displayName", "version", "description", "author", "homepage",
    "repository", "license", "keywords", "metadata", "icon", "documentationUrl",
    "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl", "defaultEnabled",
    "engines", "dependencies", "network", "userConfig", "types", "channels",
    "skills", "commands", "agents", "hooks", "mcpServers", "lspServers",
    "outputStyles", "workflows", "experimental",
}
MARKET_FIELDS = {
    "$schema", "name", "owner", "plugins", "description", "version", "metadata",
    "renames", "forceRemoveDeletedPlugins", "allowCrossMarketplaceDependenciesOn",
}
SYNCED_RESOURCES = {
    "skills/council-review/references/council.md": "mindset/council.md",
    "skills/council-review/assets/DECISION.md": "templates/DECISION.md",
    "skills/working-backwards/assets/PRFAQ.md": "templates/PRFAQ.md",
    "skills/working-backwards/assets/SPEC.md": "templates/SPEC.md",
}
REL_REF_RE = re.compile(r"(?:references|assets|scripts)/[A-Za-z0-9._/-]+")


def parse_scalar(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text):
    """Minimal YAML frontmatter parser for flat keys plus one nested metadata map."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, ["missing YAML frontmatter (first line must be ---)"]
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text, ["frontmatter is not closed with ---"]
    data, errors, current_map = {}, [], None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if ":" not in line:
            errors.append(f"invalid frontmatter line: {line!r}")
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if indent == 0:
            if value == "":
                data[key] = {}
                current_map = key
            else:
                data[key] = parse_scalar(value)
                current_map = None
        elif current_map:
            data[current_map][key] = parse_scalar(value)
        else:
            errors.append(f"unexpected indentation in frontmatter: {line!r}")
    body = "\n".join(lines[end + 1:]).strip()
    return data, body, errors


def validate_skill(skill_dir, errors, warnings):
    skill_md = skill_dir / "SKILL.md"
    rel = skill_md.relative_to(ROOT)
    if not skill_md.is_file():
        errors.append(f"{rel}: missing SKILL.md")
        return
    data, body, parse_errors = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    errors.extend(f"{rel}: {e}" for e in parse_errors)
    if data is None:
        return

    dir_name = skill_dir.name
    name = data.get("name")
    if not isinstance(name, str) or not name:
        errors.append(f"{rel}: missing required frontmatter field 'name'")
    else:
        if len(name) > 64:
            errors.append(f"{rel}: name is {len(name)} chars (max 64)")
        if not NAME_RE.match(name):
            errors.append(f"{rel}: name {name!r} must be lowercase letters, digits and single hyphens")
        if name != dir_name:
            errors.append(f"{rel}: name {name!r} must match parent directory {dir_name!r}")

    desc = data.get("description")
    if not isinstance(desc, str) or not desc:
        errors.append(f"{rel}: missing required frontmatter field 'description'")
    else:
        if len(desc) > 1024:
            errors.append(f"{rel}: description is {len(desc)} chars (max 1024)")
        if len(desc) < 30:
            warnings.append(f"{rel}: description is short ({len(desc)} chars); say what it does AND when to use it")

    compat = data.get("compatibility")
    if compat is not None and (not isinstance(compat, str) or len(compat) > 500):
        errors.append(f"{rel}: compatibility must be a string up to 500 chars")
    if "license" in data and not isinstance(data["license"], str):
        errors.append(f"{rel}: license must be a string")
    if "allowed-tools" in data and not isinstance(data["allowed-tools"], str):
        errors.append(f"{rel}: allowed-tools must be a space-separated string")
    meta = data.get("metadata")
    if meta is not None:
        if not isinstance(meta, dict):
            errors.append(f"{rel}: metadata must be a map of string keys to string values")
        else:
            for k, v in meta.items():
                if not isinstance(k, str) or not isinstance(v, str):
                    errors.append(f"{rel}: metadata.{k} must be a string value (quote numbers)")
    for key in data:
        if key not in {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}:
            warnings.append(f"{rel}: unknown frontmatter field {key!r}")

    if not body:
        errors.append(f"{rel}: skill body is empty")
    line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
    if line_count > 500:
        warnings.append(f"{rel}: {line_count} lines (recommended < 500); split into references/")

    # Relative references to bundled resources must exist inside the skill directory.
    for match in REL_REF_RE.finditer(body):
        ref = match.group(0).rstrip(".,);:`")
        if ".." in ref:
            errors.append(f"{rel}: reference escapes skill root: {ref}")
            continue
        if not (skill_dir / ref).is_file():
            errors.append(f"{rel}: referenced file not found: {ref}")


def check_url(errors, source, value):
    if not isinstance(value, str) or not re.match(r"^https?://", value):
        errors.append(f"{source}: must be an http(s) URL, got {value!r}")


def validate_plugin(errors, warnings):
    plugin_path = ROOT / ".claude-plugin" / "plugin.json"
    market_path = ROOT / ".claude-plugin" / "marketplace.json"
    plugin = market = None
    for path in (plugin_path, market_path):
        if not path.is_file():
            errors.append(f"{path.relative_to(ROOT)}: missing")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{path.relative_to(ROOT)}: top level must be an object")
            continue
        if path == plugin_path:
            plugin = data
        else:
            market = data

    if plugin is not None:
        src = ".claude-plugin/plugin.json"
        for key in plugin:
            if key not in PLUGIN_FIELDS:
                warnings.append(f"{src}: unknown top-level field {key!r}")
        name = plugin.get("name")
        if not isinstance(name, str) or not NAME_RE.match(name or ""):
            errors.append(f"{src}: name must be kebab-case, got {name!r}")
        elif name in RESERVED_PLUGIN_NAMES or name.startswith(RESERVED_PLUGIN_PREFIX):
            errors.append(f"{src}: name {name!r} is reserved for Anthropic's own plugins")
        for key in ("version", "description"):
            if not plugin.get(key):
                errors.append(f"{src}: missing {key!r} (required for strict validation)")
        author = plugin.get("author")
        if not isinstance(author, dict) or not author.get("name"):
            errors.append(f"{src}: author.name is required")
        if "homepage" in plugin:
            check_url(errors, f"{src}.homepage", plugin["homepage"])
        if "repository" in plugin and not isinstance(plugin["repository"], str):
            errors.append(f"{src}: repository must be a string")
        if "license" in plugin and not isinstance(plugin["license"], str):
            errors.append(f"{src}: license must be an SPDX string")
        icon = plugin.get("icon")
        if icon is not None:
            if not isinstance(icon, str) or not icon.startswith("./"):
                errors.append(f"{src}: icon must be a relative path starting with ./")
            elif not (ROOT / icon).is_file():
                errors.append(f"{src}: icon file not found: {icon}")
        if "keywords" in plugin and not (
            isinstance(plugin["keywords"], list) and all(isinstance(k, str) for k in plugin["keywords"])
        ):
            errors.append(f"{src}: keywords must be an array of strings")

    if market is not None:
        src = ".claude-plugin/marketplace.json"
        for key in market:
            if key not in MARKET_FIELDS:
                warnings.append(f"{src}: unknown top-level field {key!r}")
        mname = market.get("name")
        if not isinstance(mname, str) or not MARKET_NAME_RE.match(mname or "") or ".." in (mname or ""):
            errors.append(f"{src}: invalid marketplace name {mname!r}")
        elif mname in RESERVED_MARKETPLACE:
            errors.append(f"{src}: marketplace name {mname!r} is reserved")
        owner = market.get("owner")
        if not isinstance(owner, dict) or not owner.get("name"):
            errors.append(f"{src}: owner.name is required")
        if not market.get("description"):
            warnings.append(f"{src}: description is missing")
        plugins = market.get("plugins")
        if not isinstance(plugins, list) or not plugins:
            errors.append(f"{src}: plugins must be a non-empty array")
            plugins = []
        for i, entry in enumerate(plugins):
            if not isinstance(entry, dict):
                errors.append(f"{src}: plugins[{i}] must be an object")
                continue
            if not entry.get("name"):
                errors.append(f"{src}: plugins[{i}].name is required")
            source = entry.get("source")
            if not isinstance(source, str):
                errors.append(f"{src}: plugins[{i}].source must be a relative path string")
                continue
            if not source.startswith("./"):
                errors.append(f"{src}: plugins[{i}].source must start with ./")
            if ".." in source:
                errors.append(f"{src}: plugins[{i}].source must not contain ..")
            target = (ROOT / source).resolve()
            if ROOT.resolve() not in target.parents and target != ROOT.resolve():
                errors.append(f"{src}: plugins[{i}].source escapes the marketplace root")
            elif not target.exists():
                errors.append(f"{src}: plugins[{i}].source does not exist: {source}")
            if plugin is not None and entry.get("name") != plugin.get("name"):
                errors.append(f"{src}: plugins[{i}].name must equal plugin.json name ({plugin.get('name')!r})")
            if plugin is not None and entry.get("version") and plugin.get("version") and entry["version"] != plugin["version"]:
                errors.append(f"{src}: plugins[{i}].version must equal plugin.json version")


def validate_hooks(errors, warnings):
    path = ROOT / "hooks" / "hooks.json"
    if not path.exists():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"hooks/hooks.json: invalid JSON ({exc})")
        return
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, dict) or not hooks:
        errors.append('hooks/hooks.json: must wrap the event map in a top-level "hooks" key')
        return
    for event, entries in hooks.items():
        if not isinstance(entries, list):
            errors.append(f"hooks/hooks.json: {event} must be a list")
            continue
        for entry in entries:
            for hook in entry.get("hooks", []) if isinstance(entry, dict) else []:
                if not isinstance(hook, dict) or hook.get("type") != "command" or not hook.get("command"):
                    errors.append(f"hooks/hooks.json: invalid hook entry under {event}")
                elif "${CLAUDE_PLUGIN_ROOT}" in hook["command"] and '"${CLAUDE_PLUGIN_ROOT}' not in hook["command"]:
                    warnings.append(f"hooks/hooks.json: quote ${{CLAUDE_PLUGIN_ROOT}} in {event} command")


def validate_data_files(errors):
    for path in sorted((ROOT / "evals").rglob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)}: invalid JSON ({exc})")
    decisions = ROOT / "memory" / "decisions.jsonl"
    if decisions.is_file():
        for n, line in enumerate(decisions.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"memory/decisions.jsonl:{n}: invalid JSON ({exc})")
                continue
            if not row.get("date") or not row.get("decision"):
                errors.append(f"memory/decisions.jsonl:{n}: needs 'date' and 'decision'")
    agents = ROOT / "AGENTS.md"
    if not agents.is_file():
        errors.append("AGENTS.md: missing")
    elif len(agents.read_text(encoding="utf-8").splitlines()) > 150:
        errors.append("AGENTS.md: must stay under 150 lines")


def validate_synced(errors):
    for copy, source in SYNCED_RESOURCES.items():
        copy_path, source_path = ROOT / copy, ROOT / source
        if not copy_path.is_file():
            errors.append(f"{copy}: missing bundled copy of {source}")
        elif not source_path.is_file():
            errors.append(f"{source}: missing canonical file for {copy}")
        elif copy_path.read_bytes() != source_path.read_bytes():
            errors.append(f"{copy}: out of sync with {source}")


def validate(root):
    global ROOT
    ROOT = root.resolve()
    errors, warnings = [], []
    skills_dir = ROOT / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    if not skill_dirs:
        errors.append("skills/: no skill directories found")
    for skill_dir in skill_dirs:
        validate_skill(skill_dir, errors, warnings)
    validate_plugin(errors, warnings)
    validate_hooks(errors, warnings)
    validate_data_files(errors)
    validate_synced(errors)
    return errors, warnings, len(skill_dirs)


ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    args = [a for a in sys.argv[1:]]
    strict = "--strict" in args
    args = [a for a in args if a != "--strict"]
    root = pathlib.Path(args[0]) if args else ROOT
    errors, warnings, skill_count = validate(root)
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    status = "FAILED" if errors or (strict and warnings) else "PASSED"
    print(f"{status}: {skill_count} skills, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors or (strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
