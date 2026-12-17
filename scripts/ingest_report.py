#!/usr/bin/env python3
"""Read the maintainer's answers from REPORT.md back into findings.json.

Usage: ingest_report.py path/to/REPORT.md [--findings path/to/findings.json]

For every finding, reads the ticked decision box and the note; for every
question, reads the answer. Prints findings that are unanswered or have more
than one box ticked, and unanswered questions. Exit status 0 even when items
are missing — the orchestrator asks the maintainer about them.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CHOICE_MAP = {
    "accept": "accept", "accepter": "accept", "accepté": "accept", "accepte": "accept",
    "reject": "reject", "rejeter": "reject", "rejeté": "reject", "rejette": "reject",
    "defer": "defer", "reporter": "defer", "reporté": "defer", "reporte": "defer",
    "discuss": "discuss", "discuter": "discuss",
}

DECISION_RE = re.compile(r"<!--\s*decision:(?P<id>[^\s>]+)\s*-->(?P<body>.*?)<!--\s*/decision:(?P=id)\s*-->", re.S)
ANSWER_RE = re.compile(r"<!--\s*answer:(?P<id>[^\s>]+)\s*-->(?P<body>.*?)<!--\s*/answer:(?P=id)\s*-->", re.S)
BOX_RE = re.compile(r"^\s*[-*]\s*\[(?P<mark>[ xX✓✔])\]\s*(?P<label>\S+)", re.M)
NOTE_RE = re.compile(r"\*\*Note\s*:?\s*\*\*\s*:?(?P<text>.*)", re.S)
ANS_RE = re.compile(r"\*\*(?:Answer|Réponse|Reponse)\s*:?\s*\*\*\s*:?(?P<text>.*)", re.S)


def parse_decision(body):
    ticked = []
    for m in BOX_RE.finditer(body):
        if m.group("mark").strip():
            label = m.group("label").strip().lower().rstrip(".,;:")
            ticked.append(CHOICE_MAP.get(label, label))
    note = ""
    nm = NOTE_RE.search(body)
    if nm:
        note = nm.group("text").strip()
    return ticked, note


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report")
    ap.add_argument("--findings", help="default: findings.json next to the report")
    args = ap.parse_args()

    report_path = Path(args.report)
    findings_path = Path(args.findings) if args.findings else report_path.with_name("findings.json")
    text = report_path.read_text(encoding="utf-8")
    data = json.loads(findings_path.read_text(encoding="utf-8"))

    by_id = {f["id"]: f for f in data.get("findings", [])}
    q_by_id = {q["id"]: q for q in data.get("questions", [])}

    unanswered, ambiguous, unknown, seen = [], [], [], set()
    counts = {"accept": 0, "reject": 0, "defer": 0, "discuss": 0}

    for m in DECISION_RE.finditer(text):
        fid = m.group("id")
        seen.add(fid)
        f = by_id.get(fid)
        if f is None:
            unknown.append(fid)
            continue
        ticked, note = parse_decision(m.group("body"))
        f["maintainer_note"] = note
        valid = [t for t in ticked if t in counts]
        if len(valid) == 1:
            f["decision"] = valid[0]
            counts[valid[0]] += 1
        elif len(valid) == 0:
            f["decision"] = ""
            unanswered.append(fid)
        else:
            f["decision"] = ""
            ambiguous.append(f"{fid} ({', '.join(valid)})")

    missing_blocks = [fid for fid in by_id if fid not in seen]

    q_unanswered = []
    for m in ANSWER_RE.finditer(text):
        qid = m.group("id")
        q = q_by_id.get(qid)
        if q is None:
            unknown.append(qid)
            continue
        am = ANS_RE.search(m.group("body"))
        answer = am.group("text").strip() if am else m.group("body").strip()
        q["answer"] = answer
        if not answer:
            q_unanswered.append(qid)

    findings_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Updated {findings_path}")
    print("Decisions: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    notes = sum(1 for f in data.get("findings", []) if f.get("maintainer_note"))
    print(f"Findings with a maintainer note: {notes} (read every one)")
    if unanswered:
        print(f"No box ticked ({len(unanswered)}): {', '.join(unanswered)}")
    if ambiguous:
        print(f"More than one box ticked ({len(ambiguous)}): {'; '.join(ambiguous)}")
    if q_unanswered:
        print(f"Unanswered questions ({len(q_unanswered)}): {', '.join(q_unanswered)}")
    if missing_blocks:
        print(f"Findings whose decision block was not found in the report (markers removed?): {', '.join(missing_blocks)}")
    if unknown:
        print(f"IDs in the report but not in findings.json: {', '.join(unknown)}")
    rejected_without_reason = [f["id"] for f in data.get("findings", [])
                               if f.get("decision") in ("reject", "defer") and not f.get("maintainer_note")]
    if rejected_without_reason:
        print(f"Rejected/deferred without a reason (ask for one line each): {', '.join(rejected_without_reason)}")


if __name__ == "__main__":
    main()
