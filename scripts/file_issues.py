#!/usr/bin/env python3
"""File accepted review findings as a master issue with sub-issues.

Usage:
  file_issues.py findings.json --repo owner/name            # dry run (default)
  file_issues.py findings.json --repo owner/name --apply    # create on GitHub via `gh`
  file_issues.py findings.json --format markdown --out DIR  # Markdown drafts for other trackers

Options:
  --include defer          also file deferred findings (discuss is filed by default)
  --labels                 create/apply labels review, review:<lens>, severity:<level>

Structure: master issue -> one parent per lens -> one sub-issue per finding.
Issue numbers are written back into findings.json after each creation, so an
interrupted run can be resumed without duplicates.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

LENS_ORDER = ["stack", "architecture", "data-model", "science", "tests", "security", "ux", "docs"]
LENS_NAMES = {"stack": "Stack & dependencies", "architecture": "Architecture & code",
              "data-model": "Data model", "science": "Scientific grounding", "tests": "Tests & verification", "security": "Security",
              "ux": "User flows & visual design", "docs": "Documentation"}
SEVERITIES = ["critical", "high", "medium", "low"]
MAX_SUB = 100  # GitHub limit of sub-issues per parent
LABEL_COLORS = {"review": "5319e7", "review:discussion": "fbca04", "severity:critical": "b60205",
                "severity:high": "d93f0b", "severity:medium": "fbca04", "severity:low": "0e8a16"}


# ---------------------------------------------------------------- selection

def select(data, include):
    wanted = {"accept", "discuss"} | set(include)
    picked = [f for f in data.get("findings", []) if f.get("decision") in wanted]
    groups = {}
    for f in sorted(picked, key=lambda f: (SEVERITIES.index(f.get("severity", "low")), f["id"])):
        groups.setdefault(f["lens"], []).append(f)
    ordered = sorted(groups.items(), key=lambda kv: LENS_ORDER.index(kv[0]) if kv[0] in LENS_ORDER else 99)
    # split lenses with more than MAX_SUB findings into parts
    parts = []
    for lens, fs in ordered:
        chunks = [fs[i:i + MAX_SUB] for i in range(0, len(fs), MAX_SUB)]
        for n, chunk in enumerate(chunks):
            parts.append((lens, n, len(chunks), chunk))
    return parts


# ---------------------------------------------------------------- bodies

def loc_list(locs):
    return "\n".join(f"- `{l.get('path')}{':' + l['lines'] if l.get('lines') else ''}`" for l in locs or []) or "—"


def finding_title(f):
    return f"{f['id']} {f.get('title', '')}".strip()


def fenced(text):
    text = (text or "").strip()
    if not text:
        return "—"
    if "\n" in text and not text.startswith("```"):
        return "```\n" + text + "\n```"
    return text


def finding_body(f, review):
    ver = f.get("verification") or {}
    lines = [
        f"**{f.get('severity', '?').capitalize()}** · confidence {f.get('confidence', '?')} · "
        f"effort {f.get('effort', '?')} · {f.get('kind', '')}"
        + (f" · verified: {ver['verdict']}" if ver.get("verdict") else ""),
        "",
        "### Where", loc_list(f.get("locations")), "",
        "### Evidence", fenced(f.get("evidence")), "",
        "### Why it matters", (f.get("impact") or "—").strip(), "",
        "### Recommendation", (f.get("recommendation") or "—").strip(), "",
    ]
    if f.get("maintainer_note"):
        lines += ["### Maintainer's note", f["maintainer_note"].strip(), ""]
    if f.get("acceptance_criteria"):
        lines += ["### Acceptance criteria"] + [f"- [ ] {c}" for c in f["acceptance_criteria"]] + [""]
    if f.get("regression_guard"):
        lines += ["### Regression guard", f["regression_guard"].strip(), ""]
    if f.get("standard_ref"):
        lines += [f"**Standard:** {f['standard_ref']}", ""]
    if f.get("decision") == "discuss":
        lines += ["> This finding needs a discussion before work starts.", ""]
    footer = f"Outside review {review.get('date', '')} · finding {f['id']}"
    if f.get("related"):
        footer += f" · related: {', '.join(f['related'])}"
    if f.get("merged_from"):
        footer += f" · merged from: {', '.join(f['merged_from'])}"
    lines += ["---", f"<sub>{footer}</sub>"]
    return "\n".join(lines)


def lens_title(lens, part, nparts, count, review):
    suffix = f" (part {part + 1}/{nparts})" if nparts > 1 else ""
    return f"[Review · {LENS_NAMES.get(lens, lens)}] {count} finding{'s' if count != 1 else ''}{suffix}"


def lens_body(lens, data):
    info = data.get("lenses", {}).get(lens, {})
    lines = ["### Assessment", (info.get("assessment") or "—").strip(), ""]
    if info.get("strengths"):
        lines += ["### Strengths to protect"] + [f"- {s}" for s in info["strengths"]] + [""]
    if (info.get("limitations") or "").strip():
        lines += ["### Limitations of this review", info["limitations"].strip(), ""]
    lines += ["The findings are linked below as sub-issues."]
    return "\n".join(lines)


def master_title(data):
    rv = data.get("review", {})
    return f"[Outside review {rv.get('date', '')}] {rv.get('project', '')}".strip()


def master_body(data, parts):
    rv = data.get("review", {})
    fs = data.get("findings", [])
    count = lambda d: sum(1 for f in fs if f.get("decision") == d)
    lines = [
        f"Outside review of **{rv.get('project', '')}**, {rv.get('date', '')}.", "",
        f"- Findings reported: {len(fs)} (accepted {count('accept')}, to discuss {count('discuss')}, "
        f"deferred {count('defer')}, rejected {count('reject')})",
        f"- Dropped by verification or threshold: {len(data.get('dropped', []))}",
        f"- Brief confirmed by maintainer: {'yes' if rv.get('brief_confirmed') else 'no'}", "",
        "Each lens below is a sub-issue holding its findings. Rejected and deferred findings are "
        "recorded in `.review/DECISIONS.md`; the full report is in `.review/runs/" + rv.get("date", "") + "/REPORT.md`.",
    ]
    return "\n".join(lines)


def labels_for(f):
    labels = ["review", f"review:{f['lens']}", f"severity:{f.get('severity', 'low')}"]
    if f.get("decision") == "discuss":
        labels.append("review:discussion")
    return labels


# ---------------------------------------------------------------- GitHub via gh

class GH:
    def __init__(self, repo):
        self.repo = repo
        self.sub_issue_fallback = False

    def api(self, method, path, payload=None, allow_fail=False):
        cmd = ["gh", "api", "--method", method, path, "-H", "Accept: application/vnd.github+json"]
        if payload is not None:
            cmd += ["--input", "-"]
        r = subprocess.run(cmd, input=json.dumps(payload) if payload is not None else None,
                           capture_output=True, text=True)
        if r.returncode != 0:
            if allow_fail:
                return None, (r.stderr or r.stdout).strip()
            sys.exit(f"gh api {method} {path} failed:\n{(r.stderr or r.stdout).strip()}")
        return (json.loads(r.stdout) if r.stdout.strip() else {}), None

    def ensure_labels(self, names):
        for name in sorted(names):
            color = LABEL_COLORS.get(name, "c5def5")
            _, err = self.api("POST", f"repos/{self.repo}/labels", {"name": name, "color": color}, allow_fail=True)
            if err and "already_exists" not in err and "422" not in err:
                print(f"  warning: could not create label {name}: {err}")

    def create_issue(self, title, body, labels=None):
        payload = {"title": title, "body": body}
        if labels:
            payload["labels"] = labels
        res, _ = self.api("POST", f"repos/{self.repo}/issues", payload)
        return {"number": res["number"], "id": res["id"], "url": res["html_url"]}

    def link(self, parent, child):
        if not self.sub_issue_fallback:
            _, err = self.api("POST", f"repos/{self.repo}/issues/{parent['number']}/sub_issues",
                              {"sub_issue_id": child["id"]}, allow_fail=True)
            if err is None:
                return
            if "already" in err.lower():
                return
            print(f"  sub-issue link failed ({err.splitlines()[0] if err else 'unknown'}); "
                  "falling back to task lists in parent bodies")
            self.sub_issue_fallback = True
        res, _ = self.api("GET", f"repos/{self.repo}/issues/{parent['number']}")
        body = res.get("body") or ""
        line = f"- [ ] #{child['number']}"
        if line not in body:
            self.api("PATCH", f"repos/{self.repo}/issues/{parent['number']}", {"body": body + "\n" + line})


# ---------------------------------------------------------------- main flows

def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def dry_run(data, parts, repo):
    filing = data.get("filing") or {}
    total = sum(len(p[3]) for p in parts)
    print(f"DRY RUN — nothing will be created. Target: {repo or '(no repo given)'}")
    m = filing.get("master")
    print(f"{master_title(data)}" + (f"   [exists #{m['number']}]" if m else "   [new]"))
    for lens, part, nparts, fs in parts:
        existing = (filing.get("lens_parents", {}).get(lens) or [None] * nparts)
        ex = existing[part] if part < len(existing) else None
        print(f"├── {lens_title(lens, part, nparts, len(fs), data.get('review', {}))}"
              + (f"   [exists #{ex['number']}]" if ex else "   [new]"))
        for f in fs:
            tag = f"   [exists #{f['issue']['number']}]" if f.get("issue") else "   [new]"
            extra = " (discussion)" if f.get("decision") == "discuss" else ""
            print(f"│   ├── {finding_title(f)}{extra}{tag}")
    print(f"\n{total} finding issue(s), {len(parts)} lens parent(s), 1 master.")
    if total == 0:
        print("Nothing to file: no finding has decision accept/discuss (did you run ingest_report.py?).")
    print("Re-run with --apply to create them.")


def apply_github(path, data, parts, repo, use_labels):
    gh = GH(repo)
    r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("gh is not authenticated: run `gh auth login` first.\n" + r.stderr)
    filing = data.setdefault("filing", {"master": None, "lens_parents": {}})
    filing.setdefault("lens_parents", {})
    if use_labels:
        names = {"review"} | {l for _, _, _, fs in parts for f in fs for l in labels_for(f)}
        gh.ensure_labels(names)

    if not filing.get("master"):
        filing["master"] = gh.create_issue(master_title(data), master_body(data, parts),
                                           ["review"] if use_labels else None)
        save(path, data)
        print(f"created master #{filing['master']['number']}")
    master = filing["master"]

    for lens, part, nparts, fs in parts:
        plist = filing["lens_parents"].setdefault(lens, [])
        while len(plist) <= part:
            plist.append(None)
        if not plist[part]:
            plist[part] = gh.create_issue(lens_title(lens, part, nparts, len(fs), data.get("review", {})),
                                          lens_body(lens, data),
                                          ["review", f"review:{lens}"] if use_labels else None)
            save(path, data)
            print(f"created lens parent #{plist[part]['number']} ({lens})")
        parent = plist[part]
        if not parent.get("linked"):
            gh.link(master, parent)
            parent["linked"] = True
            save(path, data)
        for f in fs:
            if not f.get("issue"):
                f["issue"] = gh.create_issue(finding_title(f), finding_body(f, data.get("review", {})),
                                             labels_for(f) if use_labels else None)
                save(path, data)
                print(f"created #{f['issue']['number']} {f['id']}")
            if not f["issue"].get("linked"):
                gh.link(parent, f["issue"])
                f["issue"]["linked"] = True
                save(path, data)
    print(f"\nDone. Master issue: {master['url']}")
    if gh.sub_issue_fallback:
        print("Note: sub-issues were not available, so parents list their children as task lists instead.")


def write_markdown(data, parts, out):
    out.mkdir(parents=True, exist_ok=True)
    rv = data.get("review", {})
    (out / "00-master.md").write_text(f"# {master_title(data)}\n\n{master_body(data, parts)}\n", encoding="utf-8")
    index = [f"# Issue hierarchy\n", f"- 00-master.md — {master_title(data)}"]
    for i, (lens, part, nparts, fs) in enumerate(parts, start=1):
        name = f"{i:02d}-{lens}{'-' + str(part + 1) if nparts > 1 else ''}.md"
        title = lens_title(lens, part, nparts, len(fs), rv)
        (out / name).write_text(f"# {title}\n\n{lens_body(lens, data)}\n", encoding="utf-8")
        index.append(f"  - {name} — {title}")
        for f in fs:
            fname = f"{f['id']}.md"
            labels = ", ".join(labels_for(f))
            (out / fname).write_text(f"# {finding_title(f)}\n\nLabels: {labels}\n\n{finding_body(f, rv)}\n",
                                     encoding="utf-8")
            index.append(f"    - {fname} — {finding_title(f)}")
    (out / "hierarchy.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(f"Wrote {sum(len(p[3]) for p in parts)} finding drafts, {len(parts)} lens parents and a master to {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("findings")
    ap.add_argument("--repo", help="owner/name on GitHub")
    ap.add_argument("--apply", action="store_true", help="actually create issues (default: dry run)")
    ap.add_argument("--format", choices=["github", "markdown"], default="github")
    ap.add_argument("--out", help="output folder for --format markdown")
    ap.add_argument("--include", nargs="*", default=[], choices=["defer"], help="extra decisions to file")
    ap.add_argument("--labels", action="store_true")
    args = ap.parse_args()

    path = Path(args.findings)
    data = json.loads(path.read_text(encoding="utf-8"))
    parts = select(data, args.include)

    if args.format == "markdown":
        out = Path(args.out) if args.out else path.with_name("issues")
        write_markdown(data, parts, out)
        return
    if not args.apply:
        dry_run(data, parts, args.repo)
        return
    if not args.repo:
        sys.exit("--repo owner/name is required with --apply")
    if not parts:
        sys.exit("Nothing to file.")
    apply_github(path, data, parts, args.repo, args.labels)


if __name__ == "__main__":
    main()
