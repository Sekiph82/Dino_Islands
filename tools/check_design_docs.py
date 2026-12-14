#!/usr/bin/env python3
"""Offline consistency and originality checks for Dino Islands design drafts.

Scope: Markdown files under design/ plus the DIN-G03-001 row of root TASKS.md.
Standard library only (plus local `git show` for the TASKS.md base); no network, no Unity.
Checks: headers, pinned reference values, proposal marking, Engine mapping status, copied
C#/scene data, exact layouts (any coordinate pair, cell reference or grid), MIT-licence
reliance, approval claims, ads/IAP/tracking enablement, timer adoption, trademark screen.
These checks are pre-gate documentation hygiene. They are NOT a legal/IP clearance,
NOT Unity/device evidence and NOT an independent audit.

Usage:
    python tools/check_design_docs.py                 # check design/ and TASKS.md vs base ecb095a
    python tools/check_design_docs.py --base <rev>    # compare TASKS.md against another base revision
    python tools/check_design_docs.py --self-test     # prove each check rejects bad input

Exit code 0 = all checks passed, 1 = at least one violation, 2 = usage/setup error.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DESIGN_DIR = REPO_ROOT / "design"
TASKS_PATH = REPO_ROOT / "TASKS.md"
DEFAULT_BASE = "ecb095aa26c872f9a477475edc50e6247262cfcb"

REQUIRED_HEADER_FIELDS = ("Task ID:", "Status:", "Owner approval:", "Gate:")
ALLOWED_STATUS = ("DRAFT_PENDING_INDEPENDENT_QA", "IMPLEMENTED_PARTIAL")

# Reference facts for DIN-G03-001, read by the builder from daltonbr/Match3 at this commit.
REFERENCE_COMMIT = "026af1f6663e8656e8d12616d4d5873c8a308aa0"
REFERENCE_HEADER = ("Level", "Kind", "Board (w x h)", "Colours", "Limit", "Win condition",
                    "1/2/3-star score", "Pre-placed blockers")
REFERENCE_ROWS = {
    "Level01": {"Kind": "Moves", "Board (w x h)": "6x7", "Colours": "6", "Limit": "14 moves",
                "1/2/3-star score": "15000/18000/21000", "Pre-placed blockers": "0"},
    "Level02": {"Kind": "Obstacle", "Board (w x h)": "9x9", "Colours": "6", "Limit": "15 moves",
                "1/2/3-star score": "10000/20000/30000", "Pre-placed blockers": "9"},
    "Level03": {"Kind": "Timer", "Board (w x h)": "8x8", "Colours": "6", "Limit": "90 seconds",
                "1/2/3-star score": "50000/60000/75000", "Pre-placed blockers": "0"},
}

# The TASKS.md licensing note that must stay unchanged (owner decision still open).
LICENCE_NOTE = "whose repo does not currently establish permission for code/asset reuse"
TASK_ROW_ID = "DIN-G03-001"

# Signs that Unity/C# source or scene YAML was pasted into a draft.
COPY_MARKERS = (
    re.compile(r"```\s*(csharp|cs|c#)\b", re.IGNORECASE),
    re.compile(r"\bMonoBehaviour\b"),
    re.compile(r"^--- !u!", re.MULTILINE),
    re.compile(r"\bnamespace\s+Match3\b"),
    re.compile(r"\bm_ObjectHideFlags\b"),
    re.compile(r"\busing\s+UnityEngine\b"),
    re.compile(r"\bpublic\s+(?:(?:sealed|static|abstract|partial|override)\s+)*(?:class|enum|void|int)\s+\w"),
    re.compile(r"\bguid:\s*[0-9a-fA-F]{8,}"),
    re.compile(r"\bfileID:\s*-?\d+"),
    re.compile(r"\b(?:initialPieces|numMoves|targetScore|timeInSeconds|score[123]Star)\s*:"),
)
CODE_FENCE = re.compile(r"^```[^\n]*\n(.*?)^```", re.MULTILINE | re.DOTALL)
CSHARP_KEYWORD = re.compile(
    r"\b(using|namespace|class|struct|enum|void|public|private|protected|static|override)\b")
CSHARP_PUNCT = re.compile(r"[;{}]\s*$", re.MULTILINE)

# Exact layouts: any single coordinate pair, inline x/y, row/column cell references,
# YAML-style x/y pairs, or a character grid (two or more consecutive grid-only lines).
LAYOUT_MARKERS = (
    ("coordinate pair", re.compile(r"[(\[]\s*\d+\s*[,;]\s*\d+\s*[)\]]")),
    ("inline x/y", re.compile(r"\bx\s*[=:]\s*\d+\s*[,;]?\s*y\s*[=:]\s*\d+", re.IGNORECASE)),
    ("row/column cell", re.compile(
        r"\b(?:row|column|col|cell|tile)s?\s*#?\d+\s*(?:,|/|and|x)\s*(?:(?:row|column|col)\s*#?)?\d+\b",
        re.IGNORECASE)),
    ("scene x/y layout", re.compile(r"^\s*-?\s*x:\s*\d+\s*\n\s*y:\s*\d+", re.MULTILINE)),
)
GRID_LINE = re.compile(r"^\s*(?:[.#*_oOxXB0-9]\s*){4,}$")

# Explicit disclaimer immediately before a reliance phrase, e.g. "does not rely on the MIT".
# Deliberately narrow: "or not", "whether or not" and other loose negations do NOT count.
RELIANCE_DISCLAIMER = re.compile(
    r"(?:\b(?:does|do|did|will|must|shall)\s+not|\b(?:doesn't|don't|never)|\bwithout)\s+$",
    re.IGNORECASE)
RELIANCE_VERB = re.compile(r"^(?:rel(?:y|ies|ying)|depend(?:s|ing)?|bas(?:e|ed|ing))\b", re.IGNORECASE)

# Policy (all docs): proposals must never enable ads, IAP, tracking or paid chance loot.
# Only an explicit disclaimer right before the verb ("do not show ads", "never add IAP") is skipped.
MONETIZATION_ENABLE = re.compile(
    r"\b(?:show|shows|showing|enable|enables|enabling|add|adds|adding|include|includes|insert|"
    r"inserts|offer|offers|offering|trigger|triggers|display|displays|use|uses|using|turn\s+on|"
    r"turns\s+on|sell|sells|selling|prompt\s+for|run|runs)\s+"
    r"(?:an?\s+|the\s+|some\s+|optional\s+)?"
    r"(?:rewarded\s+|interstitial\s+|banner\s+|video\s+)?"
    r"(?:ads?|adverts?|advertisements?|advertising|IAP|in-app\s+purchases?|purchases?|"
    r"purchase\s+prompts?|tracking|analytics|attribution|paid\s+(?:boosters?|eggs?|loot|chance))\b",
    re.IGNORECASE)
POLICY_DISCLAIMER = re.compile(
    r"(?:\b(?:do|does|did|will|must|shall|should|may|can)\s+not|\b(?:don't|doesn't|never|no))\s+$",
    re.IGNORECASE)
TIMED_DEFAULT_ON = re.compile(
    r"\b(?:timed|endless|timer)\s+(?:mode|play|levels?)\s+(?:is\s+|are\s+|stays?\s+|turned\s+)?"
    r"(?:on|enabled|active)\s+by\s+default\b", re.IGNORECASE)
# Timer adoption inside Dino level proposals (reference description elsewhere is allowed).
TIMER_TERMS = re.compile(
    r"\b(?:timers?|countdowns?|clocks?|time[- ]limit(?:ed|s)?|timed|stopwatch|"
    r"\d+\s*-?\s*(?:seconds?|secs?|minutes?|mins?))\b", re.IGNORECASE)
TIMER_DISCLAIMER = re.compile(r"(?:\b(?:no|without|never)|\bnot\s+a)\s+$", re.IGNORECASE)
NO_TIMER_STATEMENT = re.compile(r"\*\*No countdown clock\.\*\*")
FTUE_POLICY_STATEMENT = re.compile(
    r"\bno\s+ads\b[^.\n]*\bIAP\b[^.\n]*\btracking\b[^.\n]*\bforced\s+monetization\b", re.IGNORECASE)

APPROVAL_CLAIM = re.compile(
    r"owner[\s-]+approved"
    r"|approved\s+by\s+(?:the\s+)?owner"
    r"|owner\s+(?:has\s+)?(?:signed\s+off|accepted)"
    r"|signed\s+off\s+by\s+(?:the\s+)?owner"
    r"|owner\s+approval:\s*`?(?:granted|given|received|obtained|done|yes|approved|not\s+required)",
    re.IGNORECASE)

# Claims that the MIT licence is being relied on for reuse.
# "MIT" is matched case-sensitively as a whole word, so "time limit allows" is not a hit.
MIT_WORD = r"(?-i:\bMIT\b)"
MIT_RELIANCE = re.compile(
    MIT_WORD + r"[^.\n]{0,60}?\b(?:allows?|permits?|covers?|lets\s+us|grants?\s+us|"
    r"means\s+we\s+(?:can|may)|clears?\s+us|authori[sz]es?)\b"
    r"|" + MIT_WORD + r"[\s-]+licen[cs]ed\b[^.\n]{0,40}?\b(?:so|therefore|thus|hence)\b[^.\n]{0,20}?"
    r"\b(?:we|it|they)\b[^.\n]{0,20}?\b(?:import|reuse|copy|use|take|adopt|ship|include)\w*\b"
    r"|\b(?:rel(?:y|ies|ying)|depend(?:s|ing)?|bas(?:e|ed|ing))\s+on\s+(?:the\s+)?(?:upstream\s+)?"
    + MIT_WORD +
    r"|\bunder\s+(?:the\s+)?" + MIT_WORD + r"[^.\n]{0,30}?\bwe\s+(?:can|may|will|could)\b"
    r"|\b(?:we\s+)?(?:may|can|could)\s+now\s+(?:reuse|copy|import|use|ship|include)\b",
    re.IGNORECASE)

# Trademark screening aid (whole phrase, case-insensitive). Not exhaustive, not a clearance.
TRADEMARK_BLOCKLIST = ("jurassic park", "jurassic world", "land before time", "dino crisis",
                       "dinotrux", "barney")

MD_LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")


def _line(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _block(text: str, tag: str) -> str | None:
    match = re.search(rf"<!-- {tag}:BEGIN -->\n(.*?)<!-- {tag}:END -->", text, re.DOTALL)
    return match.group(1) if match else None


def _table_rows(block: str) -> list[list[str]]:
    rows = []
    for raw in block.splitlines():
        raw = raw.strip()
        if not raw.startswith("|") or re.fullmatch(r"\|[\s|:-]+\|", raw):
            continue
        rows.append([cell.strip() for cell in raw.strip("|").split("|")])
    return rows


def check_headers(name: str, text: str) -> list[str]:
    errors = []
    head = "\n".join(text.splitlines()[:25])
    for field in REQUIRED_HEADER_FIELDS:
        if not re.search(rf"^{re.escape(field)}", head, re.MULTILINE):
            errors.append(f"{name}: missing header field '{field}' in first 25 lines")
    status = re.search(r"^Status:\s*`?([A-Z_]+)", head, re.MULTILINE)
    if status and status.group(1) not in ALLOWED_STATUS:
        errors.append(f"{name}: status '{status.group(1)}' not in {ALLOWED_STATUS}")
    if not re.search(r"^Owner approval:\s*required\b", head, re.MULTILINE):
        errors.append(f"{name}: header must keep 'Owner approval: required'")
    return errors


def check_copy_markers(name: str, text: str) -> list[str]:
    errors = []
    for pattern in COPY_MARKERS:
        match = pattern.search(text)
        if match:
            errors.append(f"{name}:{_line(text, match.start())}: looks like copied Unity/C# "
                          f"source or scene data ({pattern.pattern})")
    for block in CODE_FENCE.finditer(text):
        body = block.group(1)
        if CSHARP_KEYWORD.search(body) and CSHARP_PUNCT.search(body):
            errors.append(f"{name}:{_line(text, block.start())}: code fence looks like C# source")
    return errors


def check_layouts(name: str, text: str) -> list[str]:
    errors = []
    for label, pattern in LAYOUT_MARKERS:
        for match in pattern.finditer(text):
            errors.append(f"{name}:{_line(text, match.start())}: looks like exact board layout "
                          f"data ({label}: '{match.group(0).strip()}')")
    run_start = None
    lines = text.splitlines() + [""]
    for number, line in enumerate(lines, 1):
        if GRID_LINE.match(line):
            run_start = run_start or number
            continue
        if run_start is not None and number - run_start >= 2:
            errors.append(f"{name}:{run_start}: looks like a character board grid "
                          f"({number - run_start} grid lines)")
        run_start = None
    return errors


def _preceded_by(text: str, start: int, pattern: re.Pattern) -> bool:
    return bool(pattern.search(text[max(0, start - 24):start]))


def check_approval_and_licence(name: str, text: str) -> list[str]:
    errors = []
    for match in APPROVAL_CLAIM.finditer(text):
        errors.append(f"{name}:{_line(text, match.start())}: claims owner approval "
                      f"('{match.group(0)}')")
    for match in MIT_RELIANCE.finditer(text):
        # Only an explicit disclaimer directly before a reliance verb is exempt,
        # e.g. "This note does not rely on the MIT licence".
        if RELIANCE_VERB.match(match.group(0)) and _preceded_by(text, match.start(), RELIANCE_DISCLAIMER):
            continue
        errors.append(f"{name}:{_line(text, match.start())}: relies on the MIT licence "
                      f"('{match.group(0)}'); that is an open owner decision")
    for term in TRADEMARK_BLOCKLIST:
        pattern = r"(?<![A-Za-z])" + r"[\s-]+".join(map(re.escape, term.split())) + r"(?![A-Za-z])"
        for match in re.finditer(pattern, text, re.IGNORECASE):
            errors.append(f"{name}:{_line(text, match.start())}: third-party mark '{term}'")
    return errors


def check_policy(name: str, text: str) -> list[str]:
    """Ads/IAP/tracking must never be enabled; timed play must never default to on."""
    errors = []
    for match in MONETIZATION_ENABLE.finditer(text):
        if _preceded_by(text, match.start(), POLICY_DISCLAIMER):
            continue
        errors.append(f"{name}:{_line(text, match.start())}: enables ads/IAP/tracking "
                      f"('{match.group(0)}'); that is owner-reserved and OFF")
    for match in TIMED_DEFAULT_ON.finditer(text):
        errors.append(f"{name}:{_line(text, match.start())}: timed play on by default "
                      f"('{match.group(0)}'); DIN-G12-011 keeps it OFF")
    return errors


def check_timer_not_adopted(name: str, text: str, proposals: str | None, mapping_rows) -> list[str]:
    """DIN-G03-001: the reference timer is never adopted for Dino levels."""
    errors = []
    if not NO_TIMER_STATEMENT.search(text):
        errors.append(f"{name}: L3 translation must keep '**No countdown clock.**'")
    if not FTUE_POLICY_STATEMENT.search(text):
        errors.append(f"{name}: must keep 'no ads, IAP prompts, tracking or forced monetization' "
                      "in the FTUE constraints")
    if proposals is not None:
        for match in TIMER_TERMS.finditer(proposals):
            if _preceded_by(proposals, match.start(), TIMER_DISCLAIMER):
                continue
            errors.append(f"{name}: Dino proposal adopts a timer ('{match.group(0)}')")
    timer_rows = [row for row in mapping_rows if re.search(r"\btime", row[0], re.IGNORECASE)]
    if not timer_rows:
        errors.append(f"{name}: ENGINE-MAPPING must keep the time-out row as 'Not adopted'")
    for row in timer_rows:
        if not row[-1].startswith("Not adopted"):
            errors.append(f"{name}: timer mapping '{row[0]}' must be 'Not adopted', got {row[-1]!r}")
    return errors


def check_links(name: str, text: str, base: Path) -> list[str]:
    errors = []
    for target in MD_LINK.findall(text):
        if re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
            continue
        if not (base / target).resolve().exists():
            errors.append(f"{name}: broken relative link '{target}'")
    return errors


def check_reference_doc(name: str, text: str) -> list[str]:
    """DIN-G03-001 specific: pinned commit, reference table, proposals, Engine mapping, licence."""
    errors = []
    if REFERENCE_COMMIT not in text:
        errors.append(f"{name}: reference commit {REFERENCE_COMMIT} not pinned")
    if "open owner decision" not in text.lower():
        errors.append(f"{name}: MIT finding must be recorded as an 'open owner decision'")

    table = _block(text, "REFERENCE-TABLE")
    if table is None:
        errors.append(f"{name}: REFERENCE-TABLE block missing")
    else:
        rows = _table_rows(table)
        if not rows or tuple(rows[0]) != REFERENCE_HEADER:
            errors.append(f"{name}: reference table header {rows[:1]} != {list(REFERENCE_HEADER)}")
        else:
            body = {row[0]: dict(zip(REFERENCE_HEADER, row)) for row in rows[1:]}
            if sorted(body) != sorted(REFERENCE_ROWS):
                errors.append(f"{name}: reference levels {sorted(body)} != {sorted(REFERENCE_ROWS)}")
            for level, expected in REFERENCE_ROWS.items():
                for column, value in expected.items():
                    got = body.get(level, {}).get(column)
                    if got != value:
                        errors.append(f"{name}: {level} '{column}' is {got!r}, expected {value!r}")

    proposals = _block(text, "DINO-PROPOSALS")
    if proposals is None:
        errors.append(f"{name}: DINO-PROPOSALS block missing")
    else:
        bullets = [line for line in proposals.splitlines() if line.lstrip().startswith("- ")]
        if not bullets:
            errors.append(f"{name}: DINO-PROPOSALS block has no proposals")
        for bullet in bullets:
            if "proposal pending owner approval" not in bullet:
                errors.append(f"{name}: proposal not marked 'proposal pending owner approval': "
                              f"{bullet.strip()[:70]}")

    mapping = _block(text, "ENGINE-MAPPING")
    errors += check_timer_not_adopted(name, text, proposals,
                                      _table_rows(mapping)[1:] if mapping else [])
    if mapping is None:
        errors.append(f"{name}: ENGINE-MAPPING block missing")
    else:
        if "not frozen" not in text.lower():
            errors.append(f"{name}: must state the Engine contract is not frozen")
        rows = _table_rows(mapping)[1:]
        if not rows:
            errors.append(f"{name}: ENGINE-MAPPING table is empty")
        for row in rows:
            status = row[-1]
            if not (status.startswith("NOT_VERIFIED") or status.startswith("Not adopted")):
                errors.append(f"{name}: Engine mapping '{row[0]}' has status {status!r}; "
                              "must be NOT_VERIFIED or Not adopted")
    return errors


def check_text(name: str, text: str, base: Path) -> list[str]:
    errors = []
    if name.lower() != "readme.md":
        errors += check_headers(name, text)
    errors += check_copy_markers(name, text)
    errors += check_layouts(name, text)
    errors += check_approval_and_licence(name, text)
    errors += check_policy(name, text)
    errors += check_links(name, text, base)
    if name.startswith(TASK_ROW_ID):
        errors += check_reference_doc(name, text)
    return errors


def check_tasks(base_text: str, new_text: str) -> list[str]:
    """TASKS.md may change only by appending a note to the DIN-G03-001 row, which stays [ ]."""
    errors = []
    old_lines, new_lines = base_text.splitlines(), new_text.splitlines()
    if len(old_lines) != len(new_lines):
        return [f"TASKS.md: line count changed {len(old_lines)} -> {len(new_lines)}"]
    changed = [i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b]
    for i in changed:
        old, new = old_lines[i], new_lines[i]
        if f"**{TASK_ROW_ID} " not in old:
            errors.append(f"TASKS.md:{i + 1}: only the {TASK_ROW_ID} row may change")
            continue
        if not new.startswith(old):
            errors.append(f"TASKS.md:{i + 1}: {TASK_ROW_ID} row must be append-only")
        if not new.startswith("- [ ] "):
            errors.append(f"TASKS.md:{i + 1}: {TASK_ROW_ID} row must stay unchecked '- [ ]'")
        added = new[len(old):]
        if "IMPLEMENTED_PARTIAL" not in added or "NOT_VERIFIED" not in added:
            errors.append(f"TASKS.md:{i + 1}: appended note must say IMPLEMENTED_PARTIAL and NOT_VERIFIED")
        # Only the gate phrase "independent PASS" (a prerequisite, not a claim) may mention PASS.
        if re.search(r"\bPASS\b", added.replace("independent PASS", "")):
            errors.append(f"TASKS.md:{i + 1}: appended note must not claim PASS")
    if not changed:
        errors.append(f"TASKS.md: {TASK_ROW_ID} status note not appended")
    if LICENCE_NOTE not in new_text:
        errors.append("TASKS.md: Daltonbr licensing note (line 63) was changed or removed")
    return errors


def run(design_dir: Path, base_rev: str) -> int:
    if not design_dir.is_dir():
        print(f"ERROR: design directory not found: {design_dir}", file=sys.stderr)
        return 2
    files = sorted(design_dir.glob("*.md"))
    if not files:
        print("ERROR: no design/*.md files", file=sys.stderr)
        return 2
    try:
        base_text = subprocess.run(["git", "-C", str(REPO_ROOT), "show", f"{base_rev}:TASKS.md"],
                                   check=True, capture_output=True).stdout.decode("utf-8")
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: cannot read TASKS.md at base {base_rev}: {exc}", file=sys.stderr)
        return 2
    errors = []
    for path in files:
        errors += check_text(path.name, path.read_text(encoding="utf-8"), path.parent)
    errors += check_tasks(base_text, TASKS_PATH.read_text(encoding="utf-8"))
    for err in errors:
        print("FAIL", err)
    print(f"checked {len(files)} design files and TASKS.md vs {base_rev[:7]}, {len(errors)} violations")
    return 1 if errors else 0


def _good_doc() -> str:
    header = ("Task ID: DIN-G03-001\nStatus: `IMPLEMENTED_PARTIAL`\n"
              "Owner approval: required\nGate: BLOCKED\n")
    table = "| " + " | ".join(REFERENCE_HEADER) + " |\n|" + "---|" * len(REFERENCE_HEADER) + "\n"
    for level, row in REFERENCE_ROWS.items():
        cells = [level] + [row.get(col, "x") for col in REFERENCE_HEADER[1:]]
        table += "| " + " | ".join(cells) + " |\n"
    return (header + f"Commit `{REFERENCE_COMMIT}`. MIT finding is an open owner decision.\n"
            "<!-- REFERENCE-TABLE:BEGIN -->\n" + table + "<!-- REFERENCE-TABLE:END -->\n"
            "<!-- DINO-PROPOSALS:BEGIN -->\n- **L1:** leaves (proposal pending owner approval).\n"
            "<!-- DINO-PROPOSALS:END -->\nL3: **No countdown clock.** Moves-limited.\n"
            "FTUE: no ads, IAP prompts, tracking or forced monetization.\n"
            "The Engine contract is not frozen.\n"
            "<!-- ENGINE-MAPPING:BEGIN -->\n| Ref | Engine | Status |\n|---|---|---|\n"
            "| Blockers | ClearObstacle | NOT_VERIFIED |\n| Timer | Timed mode | Not adopted |\n"
            "<!-- ENGINE-MAPPING:END -->\n")


def self_test() -> int:
    """Negative and positive cases: each bad sample must be rejected, the good one accepted."""
    base = DESIGN_DIR if DESIGN_DIR.is_dir() else REPO_ROOT
    doc = "DIN-G03-001_x.md"
    good = _good_doc()
    row = ("- [ ] **DIN-G03-001 Document first 3 reference objectives** `PLANNED/GATED`. x")
    other = "- [ ] **DIN-G03-002 Level 1 tutorial** `PLANNED/GATED`. y"
    tasks_base = f"intro {LICENCE_NOTE}.\n{row}\n{other}\n"
    note = " `IMPLEMENTED_PARTIAL` docs only; Unity `NOT_VERIFIED`; gated by ENG-M24 independent PASS."
    tasks_good = tasks_base.replace(row, row + note)
    doc_cases = [
        ("good reference doc", doc, good, False),
        ("missing header field", doc, good.replace("Gate: BLOCKED\n", ""), True),
        ("self-declared PASS status", doc, good.replace("`IMPLEMENTED_PARTIAL`", "`PASS`"), True),
        ("owner approval not required", doc,
         good.replace("Owner approval: required", "Owner approval: not required"), True),
        ("approval claimed in body", doc, good + "The leaves were owner-approved.\n", True),
        ("proposal not marked", doc, good.replace(" (proposal pending owner approval)", ""), True),
        ("wrong move count", doc, good.replace("14 moves", "16 moves"), True),
        ("wrong star thresholds", doc, good.replace("10000/20000/30000", "10000/20000/35000"), True),
        ("missing reference level", doc,
         re.sub(r"\| Level03 [^\n]*\n", "", good), True),
        ("reference commit not pinned", doc, good.replace(REFERENCE_COMMIT, "026af1f"), True),
        ("mapping claims VERIFIED", doc, good.replace("| NOT_VERIFIED |", "| VERIFIED |"), True),
        ("mapping frozen wording removed", doc,
         good.replace("The Engine contract is not frozen.", "The Engine contract is final."), True),
        ("relies on MIT", doc, good + "The MIT licence allows us to import the scenes.\n", True),
        ("negated MIT reliance is fine", doc, good + "This note does not rely on the MIT licence.\n", False),
        ("can now reuse", doc, good + "We can now reuse their prefabs.\n", True),
        # 1. Negation skip: only explicit disclaimers directly before a reliance verb.
        ("whether or not can now reuse", doc,
         good + "Whether or not we can now reuse the scenes is unclear.\n", True),
        ("not within 12 chars hides nothing", doc,
         good + "Maybe not. We can now import the prefabs.\n", True),
        ("or not relying on MIT", doc, good + "Whether or not relying on the MIT licence is fine.\n", True),
        ("never relies on MIT is fine", doc, good + "This draft never relies on the MIT licence.\n", False),
        ("without relying on MIT is fine", doc, good + "Written without relying on the MIT grant.\n", False),
        ("disclaimer does not cover other claims", doc,
         good + "We do not rely on it; the MIT licence permits reuse anyway.\n", True),
        # 2. Widened MIT patterns and word boundary.
        ("MIT covers", doc, good + "The MIT grant covers the level scenes.\n", True),
        ("MIT-licensed so we import", doc, good + "It is MIT-licensed, so we import the prefabs.\n", True),
        ("MIT licensed so it can ship", doc, good + "Upstream is MIT licensed, so it ships as is and we include it.\n", True),
        ("under MIT we can", doc, good + "Under MIT we can copy the levels.\n", True),
        ("based on the MIT", doc, good + "Reuse is based on the MIT licence.\n", True),
        ("time limit allows is not MIT", doc, good + "The reference time limit allows fast play.\n", False),
        ("submit covers is not MIT", doc, good + "Submit covers the form.\n", False),
        ("lowercase mit word is not MIT", doc, good + "Zeit mit allows nothing.\n", False),
        ("MIT decision not recorded", doc, good.replace("open owner decision", "settled"), True),
        ("copied C# fence", doc, good + "```csharp\nint a;\n```\n", True),
        ("unlabelled fence with C#", doc, good + "```\nint moves = 0;\nvoid Tick() {\n}\n```\n", True),
        ("public class in prose", doc, good + "see public class LevelMoves\n", True),
        ("scene YAML header", doc, good + "--- !u!114 &1\n", True),
        ("scene field pasted", doc, good + "  numMoves: 14\n", True),
        ("Unity guid", doc, good + "guid: 0123456789abcdef0123456789abcdef\n", True),
        ("exact coordinate layout", doc, good + "Blockers at (1,4) (3,4) (5,4).\n", True),
        ("YAML x/y layout", doc, good + "    x: 1\n    y: 4\n", True),
        # 3. Coordinates: any single pair or grid is an exact layout.
        ("single coordinate pair", doc, good + "One blocker at (4,4).\n", True),
        ("single bracket pair", doc, good + "Egg starts at [2, 7].\n", True),
        ("inline x/y", doc, good + "Place it at x=3, y=5.\n", True),
        ("row/column cell", doc, good + "Blocker in row 4, column 1.\n", True),
        ("cell reference", doc, good + "See cell 3/6 for the rock.\n", True),
        ("character grid", doc, good + "```\nX . X . X\n. X . X .\n```\n", True),
        ("board size is not a layout", doc, good + "A 9x9 board, rows and columns vary.\n", False),
        ("single numeric line is not a grid", doc, good + "2026\n", False),
        ("trademark title", doc, good + "Feels like Jurassic Park.\n", True),
        ("trademark with hyphen", doc, good + "jurassic-world style\n", True),
        ("period word alone is fine", doc, good + "A Jurassic setting.\n", False),
        ("plain command fence is not C#", doc,
         good + "```\npython tools/check_design_docs.py --self-test\n```\n", False),
        ("broken link", doc, good + "[x](does-not-exist.md)\n", True),
        # 4. Policy: ads/IAP/tracking never enabled; timer never adopted for Dino levels.
        ("show rewarded ads", doc, good + "After a loss, show rewarded ads for an extra move.\n", True),
        ("offer IAP", doc, good + "L4 can offer IAP for boosters.\n", True),
        ("enable tracking", doc, good + "Enable analytics on tutorial steps.\n", True),
        ("sell paid eggs", doc, good + "We sell paid eggs in the hatchery.\n", True),
        ("whether or not show ads", doc, good + "Whether or not we show ads is open.\n", True),
        ("do not show ads is fine", doc, good + "Tutorials do not show ads.\n", False),
        ("never add IAP is fine", doc, good + "We never add IAP to FTUE.\n", False),
        ("FTUE policy line removed", doc,
         good.replace("FTUE: no ads, IAP prompts, tracking or forced monetization.\n", ""), True),
        ("timed mode on by default", doc, good + "Timed mode is on by default for L3.\n", True),
        ("no countdown statement removed", doc, good.replace("**No countdown clock.** ", ""), True),
        ("proposal adopts timer", doc, good.replace(
            "- **L1:** leaves (proposal pending owner approval).",
            "- **L1:** leaves with a 60-second timer (proposal pending owner approval)."), True),
        ("proposal adopts countdown", doc, good.replace(
            "- **L1:** leaves (proposal pending owner approval).",
            "- **L1:** leaves, countdown on the nest (proposal pending owner approval)."), True),
        ("proposal says no timer is fine", doc, good.replace(
            "- **L1:** leaves (proposal pending owner approval).",
            "- **L1:** leaves, no timer (proposal pending owner approval)."), False),
        ("timer mapping adopted", doc, good.replace("| Timer | Timed mode | Not adopted |",
                                                     "| Timer | Timed mode | NOT_VERIFIED |"), True),
        ("timer mapping removed", doc, good.replace("| Timer | Timed mode | Not adopted |\n", ""), True),
        ("reference timer description is fine", doc,
         good + "Reference Level03 runs under a 90-second clock.\n", False),
    ]
    task_cases = [
        ("tasks good append", tasks_base, tasks_good, False),
        ("tasks no change", tasks_base, tasks_base, True),
        ("tasks row checked", tasks_base, tasks_good.replace("- [ ] **DIN-G03-001", "- [x] **DIN-G03-001"), True),
        ("tasks other row changed", tasks_base, tasks_good.replace(other, other + " edited"), True),
        ("tasks licence note changed", tasks_base,
         tasks_good.replace(LICENCE_NOTE, "whose repo is MIT licensed"), True),
        ("tasks row rewritten not appended", tasks_base,
         tasks_good.replace("`PLANNED/GATED`. x", "`IN_PROGRESS`. x"), True),
        ("tasks note without NOT_VERIFIED", tasks_base, tasks_good.replace("`NOT_VERIFIED`", ""), True),
        ("tasks note claims PASS", tasks_base, tasks_good.replace("docs only", "QA PASS"), True),
        ("tasks line added", tasks_base, tasks_good + "extra\n", True),
    ]
    failures = 0
    for label, name, text, expect in doc_cases:
        got = check_text(name, text, base)
        ok = bool(got) == expect
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} self-test: {label} -> {len(got)} violation(s)")
    for label, old, new, expect in task_cases:
        got = check_tasks(old, new)
        ok = bool(got) == expect
        failures += 0 if ok else 1
        print(f"{'PASS' if ok else 'FAIL'} self-test: {label} -> {len(got)} violation(s)")
    total = len(doc_cases) + len(task_cases)
    print(f"self-test: {total - failures}/{total} cases behaved as expected")
    return 1 if failures else 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return self_test()
    if not argv:
        return run(DESIGN_DIR, DEFAULT_BASE)
    if len(argv) == 2 and argv[0] == "--base":
        return run(DESIGN_DIR, argv[1])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
