# Phase 7 — Filing issues

## Structure

```
[Outside review 2026-12-16] <project>            ← master issue
├── [Review · Security] 3 findings               ← lens parent (sub-issue of master)
│   ├── SEC-01 Parameterize the export query     ← finding (sub-issue of lens parent)
│   └── ...
├── [Review · Data model] 2 findings
└── ...
```

The lens layer keeps the master readable and stays within GitHub's limit of 100 sub-issues per parent (the script splits a lens into "part 2" if needed). Lenses with no filed findings get no parent issue.

## Which findings are filed

By default: `accept` → filed. `discuss` → filed with the `review:discussion` label. `defer` → not filed unless the maintainer asks (`--include defer`), since DECISIONS.md already records it. `reject` → never filed.

## GitHub (default)

Requirements: the `gh` CLI, authenticated with permission to create issues on the target repository (`gh auth status`).

Dry run first — it prints every issue title and the hierarchy, creates nothing:

```
python <skill>/scripts/file_issues.py .review/runs/<date>/findings.json --repo owner/name
```

Show the maintainer the output and ask for a clear yes. Creating issues publishes content to a shared tracker, and other people may get notifications. Then:

```
python <skill>/scripts/file_issues.py .review/runs/<date>/findings.json --repo owner/name --apply [--labels] [--include defer]
```

- `--labels` creates and applies labels: `review`, `review:<lens>`, `severity:<level>`, `review:discussion`.
- The script writes each created issue's number, ID and URL back into `findings.json` after every call, so if it stops halfway, re-running continues where it left off instead of duplicating.
- Sub-issue links use the REST endpoint `POST /repos/{owner}/{repo}/issues/{number}/sub_issues` with the child's numeric issue **ID** (not its number). If the repository's plan or settings do not support sub-issues, the script falls back to a task list of links in the parent's body and says so.

## Other trackers

```
python <skill>/scripts/file_issues.py .review/runs/<date>/findings.json --format markdown --out .review/runs/<date>/issues
```

This writes one Markdown file per issue (master, lens parents, findings) with the same bodies and a `hierarchy.md` index, ready to paste or import into GitLab, Jira or another tracker. If the maintainer has a connector for their tracker in this session, you can create the issues through it instead, following the same dry-run-then-confirm rule.

## Issue body (findings)

The script builds it from `findings.json`: summary, severity/confidence/effort line, locations, evidence, why it matters, recommendation, acceptance criteria as a checklist, regression guard, the maintainer's note, and a footer with the finding ID, review date and related findings. Edit `findings.json` (not the script) if a body needs changing before filing.
