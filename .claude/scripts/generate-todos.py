#!/usr/bin/env python3
"""
Generate Todos.md from Build-Plan files in a sprint folder.

Scans the most recent sprint folder (or the one specified as an argument),
reads all Build-Plan Markdown files, and produces a structured Todos.md with:
  - Remaining: unchecked Verification and Open Questions items, grouped by epic
  - Done: tickets marked status: done in frontmatter
  - Release Day Checklist: aggregated Deployment Checklist items across all tickets

Usage:
    python3 generate-todos.py                  # most recent sprint
    python3 generate-todos.py "Sprint 12"      # specific sprint folder

Configuration: edit the three constants below to match your project.
"""

import sys
import re
from pathlib import Path
from datetime import datetime
from collections import OrderedDict

# ── Configure these for your project ──────────────────────────────────────────
VAULT = Path.home() / "vault"                          # path to your Obsidian vault
JIRA  = "https://your-org.atlassian.net/browse"        # Jira base URL for ticket links
KEY   = "MYAPP"                                        # your Jira project key
# ──────────────────────────────────────────────────────────────────────────────

SPRINTS = VAULT / "Sprints"


def find_sprint(arg=None):
    if arg:
        p = SPRINTS / arg
        if p.is_dir():
            return p
    dirs = sorted(
        [d for d in SPRINTS.iterdir() if d.is_dir() and re.match(r"^Sprint \d+$", d.name)],
        key=lambda d: int(d.name.split()[-1]),
    )
    return dirs[-1] if dirs else None


def parse_fm(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    fm = {}
    for line in text[4:end].split("\n"):
        if ":" in line:
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
    return fm


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*$", text, re.MULTILINE)
    if not m:
        return ""
    start = m.end()
    nxt = re.search(r"^## ", text[start:], re.MULTILINE)
    return text[start : start + nxt.start()] if nxt else text[start:]


def unchecked(sec):
    return [l.strip() for l in sec.split("\n") if l.strip().startswith("- [ ]")]


def parse_deploy(sec):
    cats = OrderedDict()
    cur = None
    for line in sec.split("\n"):
        s = line.strip()
        if s.startswith("### "):
            cur = s[4:].strip()
            cats[cur] = []
        elif cur and (s.startswith("- [ ]") or s.startswith("- [x]")):
            cats[cur].append(s)
    return cats


def epic_order(sprint):
    ov = sprint / "docs" / "Sprint-Overview.md"
    if not ov.exists():
        return []
    return re.findall(rf"### Epic: \[({re.escape(KEY)}-\d+)\]", ov.read_text())


def main():
    arg = " ".join(sys.argv[1:]).strip() or None
    sprint = find_sprint(arg)
    if not sprint:
        print("No sprint folder found", file=sys.stderr)
        sys.exit(1)

    plans = sorted(sprint.glob(f"{KEY}-*.md"))
    if not plans:
        print(f"No Build-Plans in {sprint.name}", file=sys.stderr)
        sys.exit(1)

    tickets = []
    for p in plans:
        txt = p.read_text()
        fm = parse_fm(txt)
        if not fm.get("ticket"):
            continue
        tickets.append(
            {
                "ticket": fm["ticket"],
                "feature": fm.get("feature", ""),
                "status": fm.get("status", ""),
                "epic": fm.get("epic", ""),
                "epic_name": fm.get("epic-name", ""),
                "branch": fm.get("sprint-branch", ""),
                "uv": unchecked(section(txt, "Verification")),
                "uq": unchecked(section(txt, "Open Questions")),
                "deploy": parse_deploy(section(txt, "Deployment Checklist")),
            }
        )

    order = epic_order(sprint)
    sk = lambda eid: order.index(eid) if eid in order else 999

    remaining, done = OrderedDict(), OrderedDict()
    for t in tickets:
        eid = t["epic"] or "Unepiced"
        (done if t["status"] == "done" else remaining).setdefault(eid, []).append(t)

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    o = []
    o.append(f"# Sprint Todos\n")
    o.append(f"> Last updated: {now}")
    o.append(f"> Sprint: [[Sprints/{sprint.name}/docs/Sprint-Overview]]\n")

    # Remaining
    o.append("## Remaining\n")
    rt, ri = 0, 0
    for eid in sorted(remaining, key=sk):
        grp = remaining[eid]
        with_items = [t for t in grp if t["uv"] or t["uq"]]
        if not with_items:
            continue
        ename = grp[0]["epic_name"]
        branch = grp[0]["branch"]
        o.append(
            f"### [{eid}]({JIRA}/{eid}) — {ename}"
            if eid != "Unepiced"
            else "### Unepiced"
        )
        if branch:
            o.append(f"*Branch: `{branch}`*\n")
        for t in with_items:
            rt += 1
            tid = t["ticket"]
            o.append(f"#### [{tid}]({JIRA}/{tid}) — {t['feature']}\n")
            if t["uv"]:
                o.append("**Verification:**")
                for item in t["uv"]:
                    o.append(item)
                    ri += 1
                o.append("")
            if t["uq"]:
                o.append("**Open Questions:**")
                for item in t["uq"]:
                    o.append(item)
                    ri += 1
                o.append("")
    o.append("---\n")

    # Done
    o.append("## Done\n")
    dc = 0
    for eid in sorted(done, key=sk):
        grp = done[eid]
        ename = grp[0]["epic_name"]
        o.append(
            f"### [{eid}]({JIRA}/{eid}) — {ename}\n"
            if eid != "Unepiced"
            else "### Unepiced\n"
        )
        for t in grp:
            dc += 1
            tid = t["ticket"]
            o.append(f"- [x] [{tid}]({JIRA}/{tid}) — {t['feature']}")
        o.append("")
    o.append("---\n")

    # Release Day Checklist
    o.append("## Release Day Checklist\n")
    o.append(
        "> Run through this before merging the sprint PR. Aggregated from all tickets.\n"
    )
    all_deps = OrderedDict()
    for t in tickets:
        for cat, items in t["deploy"].items():
            all_deps.setdefault(cat, [])
            for item in items:
                all_deps[cat].append((item, t["ticket"]))
    if all_deps:
        for cat, entries in all_deps.items():
            o.append(f"### {cat}")
            seen = set()
            for item, tid in entries:
                if item not in seen:
                    seen.add(item)
                    o.append(f"{item} *({tid})*" if tid not in item else item)
            o.append("")
    else:
        o.append("No deployment dependencies recorded yet.\n")

    (sprint / "Todos.md").write_text("\n".join(o))
    print(f"Todos.md updated → Sprints/{sprint.name}/Todos.md")
    print()
    print(f"Remaining: {rt} tickets, {ri} open items")
    print(f"Done:      {dc} tickets")


if __name__ == "__main__":
    main()
