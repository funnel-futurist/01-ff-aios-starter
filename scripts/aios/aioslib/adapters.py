"""Tool adapters: which shipped files work with only one AI tool, and which with any.

The Starter's behaviour (instructions, skills, hooks, safety settings, the AI reviewer) is
built on Claude Code. `release/adapters.json` says so, file by file, and says honestly where
nothing else is supported. This module checks that the declaration and the tree agree:

* a file in a tool-specific location (`.claude/*`, `CLAUDE.md`, `AGENTS.md`, `.cursor/*` ...)
  that is not declared for that tool is a problem, so a new tool-specific file cannot arrive
  unnoticed;
* a declared file that no longer exists is a problem;
* a tool is `verified` only when it names evidence, and each piece of evidence must resolve to
  a real test. Every other tool is `not verified`, and declares no evidence.

What "verified" means here, and does not: the named tests exercise the file layout and the
hook contract (simulated hook input, the real hook command). They are not a recording of a
live session in that tool. The manifest says which.

Python 3.9+, standard library only.
"""

import json
import os
import re

from . import util
from .util import EXIT_PACKAGE, Refusal

SCHEMA = "ff-aios-starter/adapters@1"
MANIFEST_PATH = "release/adapters.json"
STATUSES = ("verified", "not verified")

AGENTS_PATH = "AGENTS.md"
CLAUDE_PATH = "CLAUDE.md"
NATIVE_CODEX_SKILLS = (
    "start", "start-my-day", "context_load", "grill_me", "onboard_wizard",
    "project_management", "wrap-up", "review-queue",
)

# Starter 3.9: AGENTS.md is the client's constitution and the single entry for every host. CLAUDE.md is a
# one-line compatibility pointer so Claude Code loads AGENTS.md natively. Both are seeds: the client's.
CLAUDE_IMPORT = "@AGENTS.md"
CLAUDE_POINTER = (
    "<!-- Compatibility pointer. AGENTS.md is the single authoritative entry; Claude Code loads CLAUDE.md "
    "natively, so this file only imports AGENTS.md (and, through it, everything AGENTS.md imports). Keep your "
    "rules in AGENTS.md. -->\n" + CLAUDE_IMPORT + "\n")

# The managed bootstrap that Starter 3.8 and earlier shipped as AGENTS.md. `adopt-entry` recognizes it (alone,
# or followed only by `@path` seed lines) as safe to replace; any other AGENTS.md content is the client's.
LEGACY_AGENTS_BOOTSTRAP = """\
<!-- Managed Starter bootstrap. An approved upgrade replaces it; verify reports a hand edit. Client context stays in CLAUDE.md and the files it imports. -->
# Instructions for Codex and other tools that read AGENTS.md

## Load the current workspace context before working

At the start of every session, use your available read tools to read `CLAUDE.md` at this repository's root. Then read the context files it imports with `@path` syntax, resolving each path relative to the file containing it. Follow nested context imports too. Apply the current constitution, Operator Core and routing from those actual reads before doing the requested workspace task.

Read only this workspace's permitted context. If a required file is missing, unreadable, outside this workspace or is a credential file, stop workspace actions and report the exact context problem for its owner to repair. Do not substitute a template snapshot, cached company context, guessed routing or a guessed core version. When read tools are unavailable, report context NOT LOADED and stop; this bootstrap does not automatically inline or import that context.

This startup read is a tool action instructed by AGENTS.md, not native Codex support for Claude's `@` imports or a runtime security hook. Keep company rules and customization in the client-owned `CLAUDE.md` and its permitted context files. Do not copy them here or regenerate this file to customize the business.

- Codex discovers eight Starter workflows under `.agents/skills/`; invoke them as `$start`, `$start-my-day`, `$context_load`, `$grill_me`, `$onboard_wizard`, `$project_management`, `$wrap-up` or `$review-queue`. Their canonical instructions and resources remain under `.claude/skills/`. Other workflows still require opening their canonical `SKILL.md`.
- Normal Codex instruction hierarchy still applies: a root override can replace this bootstrap, and nested AGENTS.md files can add folder-specific instructions. Those files do not grant permissions or prove this startup read happened.
"""

ENTRY_SECTION = """
## How each tool loads this file

- **Claude Code** reads `CLAUDE.md`, which only imports this file. Keep `CLAUDE.md` as that one line; put every rule here.
- **Codex and other tools** read this file natively. At session start, also read each file named on an `@path` line at the end of this file (and any `@path` lines inside those files), resolving each path from the file that names it. If one is missing, unreadable, outside this workspace or a credential file, stop and report the exact context problem instead of guessing.
- Codex discovers eight Starter workflows under `.agents/skills/`: `$start`, `$start-my-day`, `$context_load`, `$grill_me`, `$onboard_wizard`, `$project_management`, `$wrap-up` and `$review-queue`. Their canonical instructions stay under `.claude/skills/`; for any other workflow, open its canonical `SKILL.md`.
- If you cannot read files, report context NOT LOADED and stop workspace actions. Never substitute a template snapshot, cached company context, guessed routing or a guessed core version for a file you could not read.
- A startup read that this file instructs is a tool action. It is not native support for `@` imports and not a security hook. Nested `AGENTS.md` files may add folder-specific instructions, but they grant no permissions and do not prove the startup read happened.
- Provider folders (`.claude/`, `.codex/`, `.agents/`) hold only what a tool's native features need (skills, hooks, settings). They never hold a second copy of these rules.
"""


def _read(repo, rel):
    path = os.path.join(repo, rel)
    if os.path.islink(path) or not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _is_pointer(text):
    return text is not None and CLAUDE_IMPORT in [l.strip() for l in text.splitlines()]


def _legacy_bootstrap_lines(text):
    """The `@path` lines after an unedited legacy bootstrap, or None when AGENTS.md is anything else."""
    if text is None or not text.startswith(LEGACY_AGENTS_BOOTSTRAP):
        return None
    rest = [l.strip() for l in text[len(LEGACY_AGENTS_BOOTSTRAP):].splitlines() if l.strip()]
    return rest if all(l.startswith("@") and " " not in l for l in rest) else None


def entry_problem(repo):
    """None when AGENTS.md exists and CLAUDE.md imports it. Content is the client's; only the route is checked."""
    agents, claude = _read(repo, AGENTS_PATH), _read(repo, CLAUDE_PATH)
    if agents is None:
        return "%s is missing or not a regular file: it is the authoritative entry" % AGENTS_PATH
    if not _is_pointer(claude):
        return ("%s does not import %s: run `python3 scripts/aios/aios.py adapters adopt-entry`"
                % (CLAUDE_PATH, AGENTS_PATH))
    return None


def adopt_entry(repo):
    """Move a pre-3.9 workspace to the AGENTS.md entry. Returns a list of what changed (empty: already done).

    Before: AGENTS.md is the unedited legacy bootstrap (optionally followed by `@path` lines) or absent, and
    CLAUDE.md holds the constitution. After: AGENTS.md holds that constitution byte for byte, plus the
    loading section and any `@path` lines AGENTS.md carried that it lacked; CLAUDE.md is the pointer.
    Anything else refuses and writes nothing. Both files are the client's; the caller requires them committed.
    """
    agents, claude = _read(repo, AGENTS_PATH), _read(repo, CLAUDE_PATH)
    if _is_pointer(claude):
        return []
    if claude is None:
        raise Refusal(EXIT_PACKAGE, "%s is missing or not a regular file; nothing was changed" % CLAUDE_PATH)
    extra = [] if agents is None else _legacy_bootstrap_lines(agents)
    if extra is None:
        raise Refusal(EXIT_PACKAGE, "%s is not the unedited Starter bootstrap, so it may hold your own rules; "
                      "nothing was changed" % AGENTS_PATH,
                      ["merge %s into %s by hand, replace %s with the line %s, and commit"
                       % (CLAUDE_PATH, AGENTS_PATH, CLAUDE_PATH, CLAUDE_IMPORT)])
    have = {l.strip() for l in claude.splitlines()}
    body = claude if claude.endswith("\n") else claude + "\n"
    if "## How each tool loads this file" not in claude:
        body += ENTRY_SECTION
    missing = [l for l in extra if l not in have]
    if missing:
        body += "\n" + "\n".join(missing) + "\n"
    with open(os.path.join(repo, AGENTS_PATH), "w", encoding="utf-8") as fh:
        fh.write(body)
    with open(os.path.join(repo, CLAUDE_PATH), "w", encoding="utf-8") as fh:
        fh.write(CLAUDE_POINTER)
    return ["%s now holds the constitution from %s (%d bytes)" % (AGENTS_PATH, CLAUDE_PATH, len(body.encode("utf-8"))),
            "%s is now the one-line pointer `%s`" % (CLAUDE_PATH, CLAUDE_IMPORT)]


def _canonical_skill_metadata(repo, name):
    """Read the exact canonical path; same-name lookalikes are never fallbacks."""
    source = ".claude/skills/%s/SKILL.md" % name
    here = os.path.abspath(repo)
    for part in source.split("/"):
        here = os.path.join(here, part)
        if os.path.islink(here):
            raise Refusal(EXIT_PACKAGE, "linked skill path refused: %s" % source)
    full = os.path.join(repo, source)
    if not os.path.isfile(full) or os.path.islink(full):
        raise Refusal(EXIT_PACKAGE, "canonical skill is missing or linked: %s" % source)
    with open(full, encoding="utf-8") as fh:
        text = fh.read()
    front = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
    metadata = {}
    for key in ("name", "description"):
        values = re.findall(r"^%s:[ \t]*(.+)$" % key, front[1] if front else "", re.M)
        if len(values) != 1 or values[0].strip() in ("|", ">", "|-", ">-"):
            raise Refusal(EXIT_PACKAGE, "%s needs one single-line %s" % (source, key))
        value = values[0].strip()
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except ValueError:
                raise Refusal(EXIT_PACKAGE, "%s has invalid quoted %s" % (source, key))
        elif value.startswith("'"):
            if not re.fullmatch(r"'(?:[^']|'')*'", value):
                raise Refusal(EXIT_PACKAGE, "%s has invalid quoted %s" % (source, key))
            value = value[1:-1].replace("''", "'")
        elif (not value or not value[0].isalpha() or
              value.casefold() in ("null", "true", "false", "yes", "no", "on", "off") or
              re.search(r"(?:^|\s)#", value) or
              re.search(r"^%s:[^\n]*\n[ \t]+[^#\s]" % key, front[1], re.M)):
            raise Refusal(EXIT_PACKAGE, "%s needs a supported string scalar for %s; quote literal text" % (source, key))
        if not isinstance(value, str) or not value.strip():
            raise Refusal(EXIT_PACKAGE, "%s has empty %s" % (source, key))
        metadata[key] = value
    if metadata["name"] != name:
        raise Refusal(EXIT_PACKAGE, "canonical skill name differs from its directory: %s" % source)
    return metadata


def render_codex_skills(repo):
    """Thin native entries, with discovery metadata from the one workflow source.

    Only these eight workflows are currently supported. Validate every source before the
    authoring command writes anything; missing or unsupported metadata is not a blank skill.
    The existing source convention supports quoted text or word-leading single-line prose,
    including inline colon punctuation. Native YAML metadata is always emitted as a quoted
    string. Typed/null/flow/block/alias forms are refused, not coerced into discovery text.
    """
    rendered = {}
    for name in NATIVE_CODEX_SKILLS:
        source = ".claude/skills/%s/SKILL.md" % name
        path = ".agents/skills/%s/SKILL.md" % name
        for rel in (source, path):
            here = os.path.abspath(repo)
            for part in rel.split("/"):
                here = os.path.join(here, part)
                if os.path.islink(here):
                    raise Refusal(EXIT_PACKAGE, "linked skill path refused: %s" % rel)
        destination = os.path.join(repo, path)
        if os.path.lexists(destination) and not os.path.isfile(destination):
            raise Refusal(EXIT_PACKAGE, "native skill destination is not a file: %s" % path)
        metadata = _canonical_skill_metadata(repo, name)
        rendered[path] = (
            "---\nname: %s\ndescription: %s\n---\n\n"
            "<!-- Generated by `aios adapters render-skills`; edit the canonical workflow. -->\n\n"
            "Read `%s` from the repository root and follow that workflow for this request. "
            "Resolve its relative references and scripts from `.claude/skills/%s/`, "
            "not from this native entry. The canonical workflow owns permissions, refusals "
            "and outputs; this entry adds Codex discovery only.\n"
        ) % (name, json.dumps(metadata["description"].replace("\u2014", ","), ensure_ascii=False), source, name)
        if name == "onboard_wizard":
            for dependency in ("intake", "f6_completeness_check"):
                _canonical_skill_metadata(repo, dependency)
            questions = ".claude/skills/intake/questions.md"
            full = os.path.join(repo, questions)
            if not os.path.isfile(full) or os.path.islink(full):
                raise Refusal(EXIT_PACKAGE, "canonical intake questions are missing or linked: %s" % questions)
            rendered[path] += (
                "\nWhen that workflow calls `/intake`, read and follow "
                "`.claude/skills/intake/SKILL.md` from the repository root; its questions are "
                "`.claude/skills/intake/questions.md`. When it calls `/f6_completeness_check`, "
                "read and follow `.claude/skills/f6_completeness_check/SKILL.md`. "
                "These are canonical workflow dependencies, not additional native entries. "
                "Use these exact paths, with each workflow's own permissions and outputs. "
                "Do not substitute a same-named user/global skill or another directory. "
                "If a required canonical file is missing, unreadable or has a different "
                "declared name, stop and report it; do not fall back to a lookalike.\n"
            )
            rendered[path] += (
                "\nFor a selected Codex host, map the canonical Step 2 host-specific setup "
                "requirements as follows; all common permissions, release, identity, role, "
                "access and QC gates still apply.\n"
                "- Step 2.1: check the installed Codex version and `codex login status` "
                "for this actual profile. Report the observed account route and command outcome, "
                "never a credential value. Stop if the host/account route is unavailable or "
                "unverified. A Codex customer does not need a Claude subscription merely because "
                "the shared workflow names Claude. This mapping authorizes no new plan, API "
                "spend or provider fallback.\n"
                "- Steps 2.2 and 2.5: open Codex in the actual workspace and use its managed "
                "AGENTS bootstrap and native entries. Preserve normal project and exact-hook "
                "trust requirements; do not auto-confirm or bypass them. Claude-only document "
                "marketplace commands are not Codex setup commands. Verify an actual supported "
                "Codex document capability if the requested work needs it; otherwise keep that "
                "capability NOT RUN, and never count a founder/global skill as client proof.\n"
                "- Step 2.3: retain the git, Python 3, Node.js and GitHub CLI checks, then use "
                "the native `$start` route backed by `.claude/skills/start/SKILL.md` for this workspace. Do not infer "
                "GitHub identity or founder permission from the Codex login.\n"
                "- Step 2.4: retain the approved-release installer and verification checks. "
                "Read the actual release and approval evidence; a development checkout, a "
                "test-only fixture approval or a passing local record is not an approved "
                "customer release. Stop on an unpinned, drifted or otherwise unqualified "
                "release/role/governance result, even if a status command exits successfully.\n"
                "- Steps 2.6 and 2.7: retain secure access, applicable provider spend controls "
                "and no team invitation before readiness. Do not request or read key values, "
                "require an unnecessary API key for an existing ChatGPT login, or perform an "
                "account, settings, trust or access change without its actual authority. "
                "All other canonical steps still need their real inputs and evidence. "
                "Keep the original Claude path unchanged when Claude is selected.\n"
            )
    return rendered


def codex_skill_problems(repo, declared):
    """Check only declared native entries; small manifest fixtures need not ship them."""
    native = [p for p in declared if p.startswith(".agents/skills/")]
    if not native:
        return []
    try:
        expected = render_codex_skills(repo)
    except Refusal as exc:
        return [exc.message]
    out = []
    for path, text in expected.items():
        full = os.path.join(repo, path)
        if path not in native:
            out.append("native Codex entry is undeclared: %s" % path)
        elif not os.path.isfile(full) or os.path.islink(full):
            out.append("native Codex entry is missing or linked: %s" % path)
        else:
            with open(full, encoding="utf-8") as fh:
                if fh.read() != text:
                    out.append("%s is stale: run `aios adapters render-skills`" % path)
    return out


def load(repo):
    path = os.path.join(repo, MANIFEST_PATH)
    if not os.path.isfile(path):
        raise Refusal(EXIT_PACKAGE, "no adapter manifest at %s" % MANIFEST_PATH,
                      ["it lives in the Starter's own repository; an installed workspace does not carry it"])
    data = util.read_json(path)
    if data.get("schema") != SCHEMA:
        raise Refusal(EXIT_PACKAGE, "%s is not a %s file" % (MANIFEST_PATH, SCHEMA))
    return data


def _evidence_problem(repo, ref):
    """None if `path` or `path::Class::method` names something that exists."""
    parts = ref.split("::")
    path = parts[0]
    full = os.path.join(repo, path)
    if not os.path.isfile(full):
        return "evidence %r: no such file" % ref
    if len(parts) == 1:
        return None
    if len(parts) != 3:
        return "evidence %r: use path or path::Class::method" % ref
    with open(full, encoding="utf-8") as fh:
        text = fh.read()
    cls = re.search(r"^class %s\b.*?(?=^class |\Z)" % re.escape(parts[1]), text, re.S | re.M)
    if not cls:
        return "evidence %r: no class %s" % (ref, parts[1])
    if not re.search(r"^\s+def %s\(" % re.escape(parts[2]), cls.group(0), re.M):
        return "evidence %r: no test %s in %s" % (ref, parts[2], parts[1])
    return None


def problems(repo, files):
    """Every way the manifest and the tree disagree. `files` = repo-relative tracked paths."""
    manifest = load(repo)
    out = []
    tools = manifest.get("tools") or {}
    if not tools:
        return ["the manifest declares no tools"]
    fileset = set(files)
    owner = {}

    for name, tool in sorted(tools.items()):
        status = tool.get("status")
        if status not in STATUSES:
            out.append("%s: status must be one of %s, got %r" % (name, STATUSES, status))
        evidence = tool.get("evidence") or []
        if status == "verified":
            if not evidence:
                out.append("%s is marked verified but names no test that proves it" % name)
            for ref in evidence:
                bad = _evidence_problem(repo, ref)
                if bad:
                    out.append("%s: %s" % (name, bad))
        elif evidence:
            out.append("%s is 'not verified' but lists evidence: either it is verified or it is not" % name)

        declared = tool.get("files") or []
        for path in declared:
            if path in owner:
                out.append("%s is declared for both %s and %s" % (path, owner[path], name))
            owner[path] = name
            if path not in fileset:
                out.append("%s declares %s, which does not exist: remove the entry" % (name, path))
        for path in sorted(fileset):
            if util.match_any(tool.get("signatures"), path) and path not in declared:
                out.append("%s is tool-specific to %s (matches its signatures) but is not declared in "
                           "release/adapters.json" % (path, name))

    neutral = manifest.get("tool_neutral") or []
    for pattern in neutral:
        hits = [p for p in fileset if util.match_pattern(pattern, p)]
        if not hits:
            out.append("tool_neutral %r matches no file: remove or fix the entry" % pattern)
        for p in hits:
            if p in owner:
                out.append("%s is declared tool-specific (%s) and tool-neutral" % (p, owner[p]))

    for entry in manifest.get("mixed") or []:
        if entry.get("path") not in fileset:
            out.append("mixed entry %r does not exist" % entry.get("path"))
        if not (entry.get("tool_specific_part") and entry.get("neutral_part")):
            out.append("mixed entry %r must say which part is tool-specific and which is neutral"
                       % entry.get("path"))

    if AGENTS_PATH in fileset and CLAUDE_PATH in fileset:
        stale = entry_problem(repo)
        if stale:
            out.append(stale)
    out.extend(codex_skill_problems(repo, tools.get("codex", {}).get("files") or []))
    return out


# ─── Evergreen skill stubs (Starter 3.10) ────────────────────────────────────
# A company selects reusable skills from Evergreen in its own 00_AIOS/evergreen.json (`skills[]`). Native
# discovery needs a SKILL.md under .claude/skills/<name>/ (Claude) and .agents/skills/<name>/ (Codex), so this
# renders one minimal stub per selected skill: name, description, Evergreen load path at the pin, and the
# company binding path. The skill body is never copied into the workspace.
EVERGREEN_PATH = "00_AIOS/evergreen.json"
EVERGREEN_STUB_MARK = ("<!-- Generated by `aios adapters render-evergreen-skills` from 00_AIOS/evergreen.json; "
                       "do not edit, change the selection there. -->")
_STUB_DIRS = (".claude/skills", ".agents/skills")
_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
_PIN = re.compile(r"^[0-9a-f]{40}$")


def _is_generated_stub(text):
    # Generated only when the marker is the first line after the frontmatter, not merely quoted somewhere.
    if not text.startswith("---\n"):
        return False
    parts = text.split("\n---\n", 1)
    return len(parts) == 2 and parts[1].lstrip("\n").startswith(EVERGREEN_STUB_MARK)


def _safe_rel(value, what):
    if (not isinstance(value, str) or not value or value.startswith("/") or "\\" in value
            or any(part in ("", ".", "..") for part in value.split("/"))):
        raise Refusal(EXIT_PACKAGE, "%s must be a plain relative path: %r" % (what, value))
    return value


def evergreen_skills(repo):
    """The validated `skills[]` selection, or [] when the workspace selects none."""
    path = os.path.join(repo, EVERGREEN_PATH)
    if not os.path.isfile(path) or os.path.islink(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    skills = data.get("skills") or []
    if not skills:
        return []
    repository = data.get("repository")
    if not isinstance(repository, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise Refusal(EXIT_PACKAGE, "%s selects skills but names no repository" % EVERGREEN_PATH)
    out, seen = [], set()
    for entry in skills:
        name = entry.get("name") if isinstance(entry, dict) else None
        if not isinstance(name, str) or not _NAME.match(name) or name in seen:
            raise Refusal(EXIT_PACKAGE, "%s: skill name missing, invalid or repeated: %r" % (EVERGREEN_PATH, name))
        seen.add(name)
        desc = entry.get("description")
        if not isinstance(desc, str) or not desc.strip() or "\n" in desc:
            raise Refusal(EXIT_PACKAGE, "%s: skill %s needs a one-line description" % (EVERGREEN_PATH, name))
        source = _safe_rel(entry.get("path"), "skill %s path" % name)
        if not source.endswith(".md"):
            raise Refusal(EXIT_PACKAGE, "%s: skill %s path must name its Markdown entry" % (EVERGREEN_PATH, name))
        pin = entry.get("read_ref") or data.get("read_ref")
        if not isinstance(pin, str) or not _PIN.match(pin):
            raise Refusal(EXIT_PACKAGE, "%s: skill %s needs a full 40-character commit pin, not %r" % (EVERGREEN_PATH, name, pin))
        binding = entry.get("binding")
        if binding is not None:
            binding = _safe_rel(binding, "skill %s binding" % name)
            full = os.path.join(repo, binding)
            if not os.path.isfile(full) or os.path.islink(full):
                raise Refusal(EXIT_PACKAGE, "%s: skill %s binding is missing in this workspace: %s" % (EVERGREEN_PATH, name, binding))
        out.append({"name": name, "description": desc.strip(), "repository": repository,
                    "path": source, "pin": pin, "binding": binding})
    return out


def render_evergreen_stubs(repo):
    rendered = {}
    for s in evergreen_skills(repo):
        text = ("---\nname: %s\ndescription: %s\n---\n\n%s\n\n"
                "Load `%s` from `%s` at `%s` and follow it for this request. %s\n") % (
            s["name"], json.dumps(s["description"], ensure_ascii=False), EVERGREEN_STUB_MARK,
            s["path"], s["repository"], s["pin"],
            ("Company bindings (inputs, output destination): `%s`." % s["binding"]) if s["binding"]
            else "Inputs and output destination follow the company's `00_AIOS/routing.md`.")
        for base in _STUB_DIRS:
            rendered["%s/%s/SKILL.md" % (base, s["name"])] = text
    return rendered


def _existing_stubs(repo):
    found = []
    for base in _STUB_DIRS:
        root = os.path.join(repo, base)
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            rel = "%s/%s/SKILL.md" % (base, name)
            full = os.path.join(repo, rel)
            if os.path.isfile(full) and not os.path.islink(full):
                with open(full, encoding="utf-8", errors="replace") as fh:
                    if _is_generated_stub(fh.read()):
                        found.append(rel)
    return found


def evergreen_stub_problems(repo):
    """Each rendered stub must be on disk exactly; a generated stub no longer selected is stale."""
    want = render_evergreen_stubs(repo)
    problems = []
    for rel, text in sorted(want.items()):
        full = os.path.join(repo, rel)
        if not os.path.isfile(full):
            problems.append("%s is missing: run `aios adapters render-evergreen-skills`" % rel)
            continue
        with open(full, encoding="utf-8", errors="replace") as fh:
            if fh.read() != text:
                problems.append("%s differs from 00_AIOS/evergreen.json: run `aios adapters render-evergreen-skills`" % rel)
    problems += ["%s is a generated stub no longer selected: run `aios adapters render-evergreen-skills`" % rel
                 for rel in _existing_stubs(repo) if rel not in want]
    return problems


def write_evergreen_stubs(repo):
    """Write the selected stubs and remove generated stubs no longer selected. Refuses, writing nothing, when a
    stub path holds a file this command did not generate (a hand-written or Starter skill)."""
    want = render_evergreen_stubs(repo)
    clash = []
    for rel in sorted(want):
        full = os.path.join(repo, rel)
        if os.path.lexists(full):
            if os.path.islink(full) or not os.path.isfile(full):
                clash.append(rel)
                continue
            with open(full, encoding="utf-8", errors="replace") as fh:
                if not _is_generated_stub(fh.read()):
                    clash.append(rel)
    if clash:
        raise Refusal(EXIT_PACKAGE, "%d stub path(s) hold a skill this command did not generate; nothing was changed"
                      % len(clash), clash[:20] + ["retire or rename that skill first (git is the undo)"])
    stale = [rel for rel in _existing_stubs(repo) if rel not in want]
    written = []
    for rel, text in sorted(want.items()):
        full = os.path.join(repo, rel)
        current = None
        if os.path.isfile(full):
            with open(full, encoding="utf-8") as fh:
                current = fh.read()
        if current != text:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(text)
            written.append(rel)
    for rel in stale:
        os.remove(os.path.join(repo, rel))
        try:
            os.rmdir(os.path.dirname(os.path.join(repo, rel)))
        except OSError:
            pass
    return written, stale
