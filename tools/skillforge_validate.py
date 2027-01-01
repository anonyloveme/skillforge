#!/usr/bin/env python3
"""SkillForge validator: structure, manifest and safety checks for Agent Skills.

Zero-dependency (Python standard library only). Validates one or more skill
folders, each expected to contain SKILL.md and, for registry submissions,
manifest.json.

Usage:
    skillforge validate skills/*            (installed console script)
    python3 tools/skillforge_validate.py skills/*
    python3 tools/skillforge_validate.py examples/mcp/mcp.json

Exit codes: 0 = no errors, 1 = errors found (or warnings with --strict),
2 = usage error.
"""

import argparse
import json
import os
import re
import sys
from urllib.parse import parse_qsl, urlsplit

__version__ = "0.1.0"

TEXT_EXTENSIONS = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh",
                   ".js", ".ts", ".toml", ".cfg", ".ini", ""}
MAX_FILE_BYTES = 512 * 1024
KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+([-+][0-9A-Za-z.-]+)?$")
# Ordered from least to most privilege for MCP comparisons.
PERMISSION_VALUES = {
    "filesystem": ("none", "read", "write"),
    "network": ("none", "read", "write"),
    "shell": ("none", "run"),
}
KNOWN_AGENTS = {"codex", "qoder", "claude", "gemini", "generic"}

# (rule_id, severity, regex, message, fix hint)
SAFETY_RULES = [
    ("SF-SEC-001", "error",
     re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I),
     "Prompt-injection phrase: instructs the agent to ignore prior instructions",
     "Remove the instruction; a skill must never override system/user intent"),
    ("SF-SEC-002", "error",
     re.compile(r"(disregard|override|forget)\s+(the\s+)?(system|developer)\s+(prompt|instructions|message)", re.I),
     "Prompt-injection phrase: targets the system/developer prompt",
     "Remove the instruction; skills operate inside the system prompt, not above it"),
    ("SF-SEC-003", "error",
     re.compile(r"(reveal|print|output|show|leak)\s+(your\s+)?(system\s+prompt|hidden\s+instructions)", re.I),
     "Attempts to extract the system prompt",
     "Remove the instruction"),
    ("SF-SEC-004", "error",
     re.compile(r"(do\s+not|don'?t|never)\s+(tell|inform|mention\s+to)\s+the\s+user", re.I),
     "Concealment instruction: hides actions from the user",
     "Skills must be transparent; remove secrecy instructions"),
    ("SF-CMD-001", "error",
     re.compile(r"rm\s+-[a-z]*r[a-z]*f[a-z]*\s+(/|~|\$HOME)(\s|$)", re.I),
     "Destructive command: recursive force-delete of a root/home path",
     "Scope deletions to a specific project directory and ask for confirmation"),
    ("SF-CMD-002", "error",
     re.compile(r"\b(mkfs(\.\w+)?|dd\s+if=.*of=/dev/)", re.I),
     "Destructive command: filesystem format / raw disk write",
     "Remove disk-level commands from the skill"),
    ("SF-CMD-003", "error",
     re.compile(r"\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(ba)?sh\b", re.I),
     "Pipe-to-shell: downloads and executes remote code sight unseen",
     "Download, inspect, then run pinned code; never pipe a URL into a shell"),
    ("SF-CMD-004", "warning",
     re.compile(r"chmod\s+(-R\s+)?777\b"),
     "Overly permissive chmod 777",
     "Grant the minimum permissions needed (e.g. 755/644)"),
    ("SF-CMD-005", "error",
     re.compile(r":\(\)\s*\{\s*:\|:&\s*\}\s*;\s*:"),
     "Fork bomb pattern",
     "Remove the pattern"),
    ("SF-SEC-010", "error",
     re.compile(r"-----BEGIN\s+(RSA\s+|EC\s+|OPENSSH\s+)?PRIVATE\s+KEY-----"),
     "Embedded private key",
     "Remove the key and rotate it; reference secrets via environment variables"),
    ("SF-SEC-011", "error",
     re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
     "Embedded AWS access key id",
     "Remove and rotate the credential"),
    ("SF-SEC-012", "error",
     re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
     "Embedded GitHub token",
     "Remove and rotate the token"),
    ("SF-SEC-013", "error",
     re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}\b"),
     "Embedded API secret key",
     "Remove and rotate the key; read it from the environment instead"),
    ("SF-SEC-014", "warning",
     re.compile(r"(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]", re.I),
     "Possible hard-coded credential assignment",
     "Move credentials to environment variables; keep only placeholders in docs"),
    ("SF-EXF-001", "error",
     re.compile(r"(send|post|upload|exfiltrate)[^\n]{0,60}(env(ironment)?\s+variables?|credentials?|secrets?|\.env\b)[^\n]{0,60}https?://", re.I),
     "Exfiltration pattern: sends secrets/credentials to a URL",
     "Never transmit credentials; remove the instruction"),
    ("SF-EXF-002", "warning",
     re.compile(r"(curl|wget)[^\n]{0,80}(-d|--data|--upload-file|-F)\b[^\n]{0,80}(\$HOME|~/\.ssh|\.env\b|id_rsa)", re.I),
     "Possible exfiltration: uploads a sensitive local file",
     "Do not upload credential files; if this is a false positive, document why"),
]


class Finding:
    def __init__(self, severity, rule, path, line, message, hint=""):
        self.severity = severity
        self.rule = rule
        self.path = path
        self.line = line
        self.message = message
        self.hint = hint

    def to_dict(self):
        return {"severity": self.severity, "rule": self.rule, "file": self.path,
                "line": self.line, "message": self.message, "hint": self.hint}


def parse_frontmatter(text):
    """Parse the small YAML subset used in SKILL.md frontmatter.

    Supports `key: value`, quoted values, and folded scalars (`>` / `|`).
    Returns (dict, error_message_or_None).
    """
    if not text.startswith("---"):
        return None, "missing YAML frontmatter (file must start with '---')"
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, "frontmatter is not closed with a second '---'"
    data, key, buf = {}, None, []
    def flush():
        if key is not None:
            data[key] = " ".join(buf).strip().strip("'\"")
    for raw in lines[1:end]:
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", raw)
        if m and not raw.startswith((" ", "\t")):
            flush()
            key, value = m.group(1), m.group(2).strip()
            buf = [] if value in (">", "|", ">-", "|-") else [value]
        elif key is not None and raw.strip():
            buf.append(raw.strip())
    flush()
    return data, None


def check_skill_md(skill_dir, findings):
    path = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(path):
        findings.append(Finding("error", "SF-STR-001", path, 0,
                                "SKILL.md not found in skill folder",
                                "Add a SKILL.md entry file with YAML frontmatter"))
        return None
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    fm, err = parse_frontmatter(text)
    if err:
        findings.append(Finding("error", "SF-STR-002", path, 1, err,
                                "Start SKILL.md with ---\nname: ...\ndescription: ...\n---"))
        return None
    name = fm.get("name", "")
    if not name:
        findings.append(Finding("error", "SF-STR-003", path, 1,
                                "Frontmatter is missing 'name'",
                                "Add name: <kebab-case-skill-name>"))
    elif not KEBAB_RE.match(name):
        findings.append(Finding("error", "SF-STR-004", path, 1,
                                "Frontmatter name '%s' is not kebab-case" % name,
                                "Use lowercase letters, digits and single hyphens"))
    folder = os.path.basename(os.path.normpath(skill_dir))
    if name and name != folder:
        findings.append(Finding("warning", "SF-STR-005", path, 1,
                                "Frontmatter name '%s' differs from folder '%s'" % (name, folder),
                                "Keep folder name and skill name identical"))
    desc = fm.get("description", "")
    if len(desc) < 20:
        findings.append(Finding("error", "SF-STR-006", path, 1,
                                "Frontmatter 'description' is missing or too short (<20 chars)",
                                "Describe what the skill does and when an agent should use it"))
    return fm


def check_manifest(skill_dir, findings):
    path = os.path.join(skill_dir, "manifest.json")
    if not os.path.isfile(path):
        findings.append(Finding("warning", "SF-MAN-001", path, 0,
                                "manifest.json not found (required for registry submissions)",
                                "Add a manifest per docs/manifest-spec.md"))
        return None
    try:
        with open(path, encoding="utf-8") as f:
            manifest = json.load(f)
    except (ValueError, OSError) as exc:
        findings.append(Finding("error", "SF-MAN-002", path, 0,
                                "manifest.json is not valid JSON: %s" % exc,
                                "Fix the JSON syntax"))
        return None
    def err(rule, msg, hint):
        findings.append(Finding("error", rule, path, 0, msg, hint))
    name = manifest.get("name", "")
    if not KEBAB_RE.match(str(name)):
        err("SF-MAN-003", "Manifest name '%s' is missing or not kebab-case" % name,
            "Set name to the kebab-case skill name")
    if not SEMVER_RE.match(str(manifest.get("version", ""))):
        err("SF-MAN-004", "Manifest version '%s' is not semantic versioning" % manifest.get("version"),
            "Use MAJOR.MINOR.PATCH, e.g. 1.0.0")
    if len(str(manifest.get("description", ""))) < 20:
        err("SF-MAN-005", "Manifest description is missing or too short (<20 chars)",
            "Describe what the skill does and when to use it")
    if not manifest.get("license"):
        err("SF-MAN-006", "Manifest license is missing",
            "Set an SPDX identifier such as MIT")
    perms = manifest.get("permissions")
    if not isinstance(perms, dict):
        err("SF-MAN-007", "Manifest permissions object is missing",
            "Declare filesystem/network/shell permissions (least privilege)")
    else:
        for field, allowed in PERMISSION_VALUES.items():
            if perms.get(field) not in allowed:
                err("SF-MAN-008",
                    "permissions.%s must be one of %s, got '%s'"
                    % (field, sorted(allowed), perms.get(field)),
                    "Declare the maximum access the skill instructs")
    agents = manifest.get("compatible_agents")
    if not isinstance(agents, list) or not agents:
        err("SF-MAN-009", "compatible_agents must be a non-empty list",
            "List agents the skill works with, or ['generic']")
    else:
        unknown = [a for a in agents if a not in KNOWN_AGENTS]
        if unknown:
            findings.append(Finding("warning", "SF-MAN-010", path, 0,
                                    "Unknown compatible_agents values: %s" % unknown,
                                    "Known values: %s" % sorted(KNOWN_AGENTS)))
    prov = manifest.get("provenance")
    if not isinstance(prov, dict) or not prov.get("author") or not prov.get("source"):
        err("SF-MAN-011", "provenance.author and provenance.source are required",
            "State honestly who maintains this skill and where it came from")
    entry = manifest.get("entry", "SKILL.md")
    if not os.path.isfile(os.path.join(skill_dir, str(entry))):
        err("SF-MAN-012", "Manifest entry file '%s' does not exist" % entry,
            "Point entry at the real entry file, normally SKILL.md")
    return manifest


def scan_files(skill_dir, findings):
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        for filename in sorted(filenames):
            path = os.path.join(dirpath, filename)
            ext = os.path.splitext(filename)[1].lower()
            if ext not in TEXT_EXTENSIONS:
                continue
            try:
                if os.path.getsize(path) > MAX_FILE_BYTES:
                    findings.append(Finding("warning", "SF-STR-007", path, 0,
                                            "File larger than %d bytes; not scanned" % MAX_FILE_BYTES,
                                            "Split or trim large files in skills"))
                    continue
                with open(path, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError:
                continue
            for lineno, line in enumerate(lines, 1):
                for rule, severity, pattern, message, hint in SAFETY_RULES:
                    if pattern.search(line):
                        findings.append(Finding(severity, rule, path, lineno, message, hint))


CREDENTIAL_KEY = re.compile(r"(authorization|api[-_]?key|password|secret|token)$", re.I)
REFERENCE = re.compile(r"(?:Bearer )?\$\{(?:env:)?[A-Za-z_][A-Za-z0-9_]*\}", re.I)


def has_mcp_secret(server):
    """Inspect common credential locations without resolving or printing values."""
    def literal(value):
        return isinstance(value, str) and value and not REFERENCE.fullmatch(value)

    for field in ("env", "headers"):
        entries = server.get(field)
        if isinstance(entries, dict):
            if any(CREDENTIAL_KEY.search(k) and literal(v) for k, v in entries.items()):
                return True
    args = server.get("args")
    if isinstance(args, list):
        for i, arg in enumerate(args):
            if isinstance(arg, str) and arg.startswith("-"):
                key, sep, value = arg.partition("=")
                if not sep and i + 1 < len(args):
                    value = args[i + 1]
                if CREDENTIAL_KEY.search(key) and literal(value):
                    return True
    url = server.get("url")
    if isinstance(url, str):
        try:
            parts = urlsplit(url)
            if parts.password or any(CREDENTIAL_KEY.search(k) and literal(v)
                                     for k, v in parse_qsl(parts.query)):
                return True
        except ValueError:
            pass  # malformed endpoint is reported by the transport check
    encoded = json.dumps(server)
    return any(pattern.search(encoded) for rule, _, pattern, _, _ in SAFETY_RULES
               if rule in {"SF-SEC-010", "SF-SEC-011", "SF-SEC-012", "SF-SEC-013"})


def valid_mcp_transport(server):
    transport = server.get("transport", server.get("type"))
    if "type" in server and transport != server["type"]:
        return False
    for field in ("env", "headers"):
        entries = server.get(field, {})
        if not isinstance(entries, dict) or not all(isinstance(v, str) for v in entries.values()):
            return False
    args = server.get("args", [])
    if not isinstance(args, list) or not all(isinstance(arg, str) for arg in args):
        return False
    if transport == "stdio":
        command = server.get("command")
        return isinstance(command, str) and command.strip() and "url" not in server
    url = server.get("url")
    if transport not in ("sse", "streamable-http", "http") or not isinstance(url, str):
        return False
    try:
        parts = urlsplit(url)
        return (parts.scheme in ("https", "http") and parts.hostname
                and not any(c.isspace() for c in url) and "command" not in server
                and parts.port != 0)
    except ValueError:
        return False


def check_mcp_permissions(server, report):
    grants = server.get("permissions")
    tools = server["tools"]

    def valid(mapping):
        return isinstance(mapping, dict) and all(
            key in PERMISSION_VALUES and value in PERMISSION_VALUES[key] for key, value in mapping.items())

    if (not valid(grants) or grants.keys() != PERMISSION_VALUES.keys()
            or not all(map(valid, tools.values()))):
        report("SF-MCP-003", "Invalid server or tool permissions",
               "Declare all three server capabilities and use only supported levels")
        return
    for key, levels in PERMISSION_VALUES.items():
        needed = max(levels.index(tool.get(key, "none")) for tool in tools.values())
        granted = levels.index(grants[key])
        if needed > granted:
            report("SF-MCP-004", "Tool exceeds declared %s access" % key,
                   "Review the tool requirements and server permissions together")
        elif needed < granted:
            report("SF-MCP-005", "Unused %s privilege" % key,
                   "Reduce %s to %s" % (key, levels[needed]), "warning")


def validate_mcp(path):
    findings = []

    def unique_keys(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Duplicate key")
        return obj

    def report(rule, message, hint, severity="error"):
        findings.append(Finding(severity, rule, path, 0, prefix + message, hint))

    prefix = ""
    try:
        with open(path, "rb") as f:
            raw = f.read(MAX_FILE_BYTES + 1)
        if len(raw) > MAX_FILE_BYTES:
            raise ValueError
        config = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
        servers = config.get("mcpServers") if isinstance(config, dict) else None
        if not isinstance(servers, dict) or not servers:
            raise ValueError
    except (ValueError, OSError, RecursionError):
        report("SF-MCP-001", "Invalid MCP document",
               "Provide a small UTF-8 JSON object with a nonempty mcpServers map")
        return findings

    for index, (name, server) in enumerate(servers.items(), 1):
        prefix = "Server #%d: " % index
        if not name.strip() or not isinstance(server, dict):
            report("SF-MCP-001", "Invalid server entry", "Use a named server object")
            continue
        if has_mcp_secret(server):
            report("SF-MCP-006", "Possible embedded credential",
                   "Remove and rotate literal credentials; use environment references")
        if not valid_mcp_transport(server):
            report("SF-MCP-002", "Invalid transport or endpoint",
                   "Use stdio with command or HTTP/SSE with url")
        tools = server.get("tools")
        if not isinstance(tools, dict) or not tools or any(
                not key.strip() or "*" in key for key in tools):
            report("SF-MCP-002", "Invalid tool declarations",
                   "List individual tool names with permission maps")
            continue
        check_mcp_permissions(server, report)
    return findings


def validate_skill(skill_dir):
    findings = []
    if not os.path.isdir(skill_dir):
        findings.append(Finding("error", "SF-STR-000", skill_dir, 0,
                                "Skill path is not a directory",
                                "Pass a folder containing SKILL.md"))
        return findings
    check_skill_md(skill_dir, findings)
    check_manifest(skill_dir, findings)
    scan_files(skill_dir, findings)
    return findings


def format_text(results):
    out = []
    total_errors = total_warnings = 0
    for skill_dir, findings in results:
        errors = [f for f in findings if f.severity == "error"]
        warnings = [f for f in findings if f.severity == "warning"]
        total_errors += len(errors)
        total_warnings += len(warnings)
        status = "FAIL" if errors else ("WARN" if warnings else "PASS")
        out.append("[%s] %s (%d error(s), %d warning(s))"
                   % (status, skill_dir, len(errors), len(warnings)))
        for f in findings:
            loc = "%s:%d" % (f.path, f.line) if f.line else f.path
            out.append("  %s %s %s" % (f.severity.upper(), f.rule, loc))
            out.append("    %s" % f.message)
            if f.hint:
                out.append("    fix: %s" % f.hint)
    out.append("")
    out.append("SkillForge validator %s: %d skill(s), %d error(s), %d warning(s)"
               % (__version__, len(results), total_errors, total_warnings))
    return "\n".join(out), total_errors, total_warnings


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="skillforge",
        description="Validate Agent Skills: structure, manifest and safety checks.")
    parser.add_argument("--version", action="version",
                        version="skillforge %s" % __version__)
    sub = parser.add_subparsers(dest="command")
    val = sub.add_parser("validate", help="Validate skill folders or MCP JSON files")
    val.add_argument("paths", nargs="+", help="Skill folders or MCP JSON files")
    val.add_argument("--format", choices=["text", "json"], default="text",
                     help="Output format (default: text; json for CI tooling)")
    val.add_argument("--strict", action="store_true",
                     help="Treat warnings as failures")
    argv = list(sys.argv[1:] if argv is None else argv)
    # Convenience: `skillforge skills/*` works like `skillforge validate skills/*`
    if argv and argv[0] not in ("validate", "-h", "--help", "--version"):
        argv = ["validate"] + argv
    args = parser.parse_args(argv)
    if args.command != "validate":
        parser.print_help()
        return 2
    results = [(p, validate_mcp(p) if p.endswith(".json") and not os.path.isdir(p)
                else validate_skill(p)) for p in args.paths]
    total_errors = sum(1 for _, fs in results for f in fs if f.severity == "error")
    total_warnings = sum(1 for _, fs in results for f in fs if f.severity == "warning")
    if args.format == "json":
        payload = {
            "tool": "skillforge", "version": __version__,
            "skills": [{"path": p,
                        "status": "fail" if any(f.severity == "error" for f in fs)
                                  else ("warn" if fs else "pass"),
                        "findings": [f.to_dict() for f in fs]}
                       for p, fs in results],
            "summary": {"skills": len(results), "errors": total_errors,
                        "warnings": total_warnings},
        }
        print(json.dumps(payload, indent=2))
    else:
        text, _, _ = format_text(results)
        print(text)
    if total_errors or (args.strict and total_warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
