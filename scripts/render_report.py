#!/usr/bin/env python3
"""Render REPORT.md from a consolidated findings.json.

Usage: render_report.py path/to/findings.json [--out REPORT.md]

The report contains machine-readable markers (HTML comments) around each
decision and answer block, so ingest_report.py can read the maintainer's
answers back. Do not remove the markers when editing the report.
"""
import argparse
import json
import sys
from pathlib import Path

LENS_ORDER = ["stack", "architecture", "data-model", "science", "tests", "security", "ux", "docs"]
SEVERITIES = ["critical", "high", "medium", "low"]

LABELS = {
    "en": {
        "title": "Outside review",
        "how": ("**How to answer.** For each finding, tick exactly one box (`[x]`) and add a note "
                "if useful: a reason for a rejection, a narrower scope for an acceptance, context the "
                "reviewers lacked. Answer the questions under **Answer:**. Keep the `<!-- ... -->` "
                "markers. Then tell the reviewer you are done."),
        "brief_ok": "Brief confirmed by the maintainer.",
        "brief_not": "**The brief was not confirmed by the maintainer** — judgments rest on an unconfirmed scope.",
        "summary": "Summary", "lens": "Lens", "questions": "Questions", "total": "Total",
        "top": "Most important findings", "assessments": "Assessments by lens",
        "strengths": "Strengths", "limitations": "Limitations",
        "findings": "Findings", "none": "No findings above the threshold.",
        "where": "Where", "evidence": "Evidence", "impact": "Why it matters here",
        "rec": "Recommendation", "standard": "Standard", "guard": "Regression guard",
        "related": "Related", "merged": "Merged from", "challenges": "Challenges decision",
        "verif": "Verification", "conf": "confidence", "effort": "effort",
        "decision": "Decision", "note": "Note:", "answer": "Answer:",
        "q_section": "Questions for the maintainer", "why": "Why it matters",
        "assume": "Assumption if unanswered",
        "appendix": "Appendix", "dropped": "Dropped by verification or threshold",
        "prev": "Previously decided (not re-raised)", "notes": "Unverified cross-lens notes",
        "choices": ["accept", "reject", "defer", "discuss"],
        "lens_names": {"stack": "Stack & dependencies", "architecture": "Architecture & code",
                       "data-model": "Data model", "science": "Scientific grounding", "tests": "Tests & verification", "security": "Security",
                       "ux": "User flows & visual design", "docs": "Documentation"},
        "sev": {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low"},
    },
    "fr": {
        "title": "Revue externe",
        "how": ("**Comment répondre.** Pour chaque constat, cochez une seule case (`[x]`) et ajoutez "
                "une note au besoin : la raison d'un rejet, une portée plus étroite pour une acceptation, "
                "un contexte qui manquait aux réviseurs. Répondez aux questions sous **Réponse :**. "
                "Conservez les marqueurs `<!-- ... -->`. Puis indiquez au réviseur que vous avez terminé."),
        "brief_ok": "Cadrage confirmé par le mainteneur.",
        "brief_not": "**Le cadrage n'a pas été confirmé par le mainteneur** — les jugements reposent sur une portée non confirmée.",
        "summary": "Sommaire", "lens": "Angle", "questions": "Questions", "total": "Total",
        "top": "Constats les plus importants", "assessments": "Évaluation par angle",
        "strengths": "Points forts", "limitations": "Limites",
        "findings": "Constats", "none": "Aucun constat au-dessus du seuil.",
        "where": "Où", "evidence": "Preuve", "impact": "Pourquoi c'est important ici",
        "rec": "Recommandation", "standard": "Référence", "guard": "Garde-fou contre la régression",
        "related": "Liés", "merged": "Fusionné à partir de", "challenges": "Remet en cause la décision",
        "verif": "Vérification", "conf": "confiance", "effort": "effort",
        "decision": "Décision", "note": "Note :", "answer": "Réponse :",
        "q_section": "Questions au mainteneur", "why": "Pourquoi c'est important",
        "assume": "Hypothèse en l'absence de réponse",
        "appendix": "Annexe", "dropped": "Écartés par la vérification ou le seuil",
        "prev": "Déjà tranchés (non soulevés à nouveau)", "notes": "Notes transversales non vérifiées",
        "choices": ["accepter", "rejeter", "reporter", "discuter"],
        "lens_names": {"stack": "Pile et dépendances", "architecture": "Architecture et code",
                       "data-model": "Modèle de données", "science": "Ancrage scientifique", "tests": "Tests et vérification", "security": "Sécurité",
                       "ux": "Parcours et design visuel", "docs": "Documentation"},
        "sev": {"critical": "Critique", "high": "Élevée", "medium": "Moyenne", "low": "Faible"},
    },
}


def lens_sort_key(lens):
    return LENS_ORDER.index(lens) if lens in LENS_ORDER else len(LENS_ORDER)


def finding_sort_key(f):
    sev = SEVERITIES.index(f.get("severity", "low")) if f.get("severity") in SEVERITIES else 9
    effort = {"S": 0, "M": 1, "L": 2}.get(f.get("effort", "M"), 1)
    return (sev, -int(f.get("confidence", 0)), effort, f.get("id", ""))


def fmt_locations(locs):
    out = []
    for loc in locs or []:
        path = loc.get("path", "?")
        lines = loc.get("lines", "")
        out.append(f"`{path}:{lines}`" if lines else f"`{path}`")
    return ", ".join(out) if out else "—"


def block(text):
    """Indent multi-line evidence so it renders as a quote."""
    text = (text or "").strip()
    if not text:
        return "—"
    if "\n" in text and not text.startswith("```"):
        return "\n" + "\n".join("> " + line for line in text.splitlines())
    return text


def render(data):
    lang = data.get("review", {}).get("language", "en")
    L = LABELS.get(lang, LABELS["en"])
    rv = data.get("review", {})
    findings = data.get("findings", [])
    questions = data.get("questions", [])
    lenses_present = sorted({f.get("lens") for f in findings} | set(data.get("lenses", {}).keys()),
                            key=lens_sort_key)
    lname = lambda k: L["lens_names"].get(k, k)
    out = []
    w = out.append

    w(f"# {L['title']} — {rv.get('project', '?')} ({rv.get('date', '?')})\n")
    w(L["brief_ok"] if rv.get("brief_confirmed") else L["brief_not"])
    w("")
    w(L["how"])
    w("")

    # Summary table
    w(f"## {L['summary']}\n")
    head = [L["lens"]] + [L["sev"][s] for s in SEVERITIES] + [L["questions"]]
    w("| " + " | ".join(head) + " |")
    w("|" + "---|" * len(head))
    totals = [0] * (len(SEVERITIES) + 1)
    for lens in lenses_present:
        row = [sum(1 for f in findings if f.get("lens") == lens and f.get("severity") == s) for s in SEVERITIES]
        row.append(sum(1 for q in questions if q.get("lens") == lens))
        totals = [a + b for a, b in zip(totals, row)]
        w("| " + " | ".join([lname(lens)] + [str(x) for x in row]) + " |")
    w("| " + " | ".join([f"**{L['total']}**"] + [f"**{x}**" for x in totals]) + " |")
    w("")

    top = sorted(findings, key=finding_sort_key)[:5]
    if top:
        w(f"### {L['top']}\n")
        for f in top:
            w(f"1. **{f['id']}** ({L['sev'].get(f.get('severity'), f.get('severity'))}) — {f.get('title', '')}")
        w("")

    # Assessments
    w(f"## {L['assessments']}\n")
    for lens in lenses_present:
        info = data.get("lenses", {}).get(lens, {})
        w(f"### {lname(lens)}\n")
        w((info.get("assessment") or "—").strip())
        w("")
        if info.get("strengths"):
            w(f"**{L['strengths']}:**")
            for s in info["strengths"]:
                w(f"- {s}")
            w("")
        if (info.get("limitations") or "").strip():
            w(f"**{L['limitations']}:** {info['limitations'].strip()}")
            w("")

    # Findings
    w(f"## {L['findings']}\n")
    for lens in lenses_present:
        lf = sorted([f for f in findings if f.get("lens") == lens], key=finding_sort_key)
        w(f"### {lname(lens)}\n")
        if not lf:
            w(f"_{L['none']}_\n")
            continue
        for f in lf:
            sev = L["sev"].get(f.get("severity"), f.get("severity", "?"))
            w(f"#### {f['id']} — {f.get('title', '')}\n")
            meta = f"**{sev}** · {L['conf']} {f.get('confidence', '?')} · {L['effort']} {f.get('effort', '?')} · {f.get('kind', '')}"
            ver = f.get("verification") or {}
            if ver.get("verdict"):
                meta += f" · {L['verif']}: {ver['verdict']}"
            w(meta + "\n")
            w(f"**{L['where']}:** {fmt_locations(f.get('locations'))}\n")
            w(f"**{L['evidence']}:** {block(f.get('evidence'))}\n")
            w(f"**{L['impact']}:** {(f.get('impact') or '—').strip()}\n")
            w(f"**{L['rec']}:** {(f.get('recommendation') or '—').strip()}\n")
            if f.get("standard_ref"):
                w(f"**{L['standard']}:** {f['standard_ref']}\n")
            if f.get("regression_guard"):
                w(f"**{L['guard']}:** {f['regression_guard']}\n")
            if f.get("related"):
                w(f"**{L['related']}:** {', '.join(f['related'])}\n")
            if f.get("merged_from"):
                w(f"**{L['merged']}:** {', '.join(f['merged_from'])}\n")
            if f.get("challenges_decision"):
                w(f"**{L['challenges']}:** {f['challenges_decision']}\n")
            if ver.get("note"):
                w(f"_{L['verif']}: {ver['note']}_\n")
            w(f"<!-- decision:{f['id']} -->")
            w(f"**{L['decision']}**\n")
            current = f.get("decision", "")
            for i, choice in enumerate(L["choices"]):
                canonical = LABELS["en"]["choices"][i]
                mark = "x" if current == canonical else " "
                w(f"- [{mark}] {choice}")
            w("")
            w(f"**{L['note']}** {f.get('maintainer_note', '')}".rstrip())
            w(f"<!-- /decision:{f['id']} -->\n")

    # Questions
    if questions:
        w(f"## {L['q_section']}\n")
        for q in questions:
            w(f"#### {q['id']} ({lname(q.get('lens', ''))})\n")
            w(q.get("question", "").strip() + "\n")
            if q.get("why_it_matters"):
                w(f"*{L['why']}:* {q['why_it_matters']}\n")
            if q.get("assumption_if_unanswered"):
                w(f"*{L['assume']}:* {q['assumption_if_unanswered']}\n")
            if q.get("locations"):
                w(f"*{L['where']}:* {fmt_locations(q['locations'])}\n")
            w(f"<!-- answer:{q['id']} -->")
            w(f"**{L['answer']}** {q.get('answer', '')}".rstrip())
            w(f"<!-- /answer:{q['id']} -->\n")

    # Appendix
    dropped = data.get("dropped", [])
    prev = data.get("previously_decided", [])
    notes = data.get("unverified_notes", [])
    if dropped or prev or notes:
        w(f"## {L['appendix']}\n")
        if dropped:
            w(f"### {L['dropped']}\n")
            for d in dropped:
                w(f"- **{d.get('id')}** {d.get('title', '')} — {d.get('reason', '')}")
            w("")
        if prev:
            w(f"### {L['prev']}\n")
            for p in prev:
                w(f"- **{p.get('id')}** {p.get('title', '')} — {p.get('decision_ref', '')}")
            w("")
        if notes:
            w(f"### {L['notes']}\n")
            for n in notes:
                w(f"- ({lname(n.get('from_lens', '?'))} → {lname(n.get('for_lens', '?'))}) {n.get('note', '')}")
            w("")
    return "\n".join(out).rstrip() + "\n"


def validate(data):
    errors = []
    ids = set()
    for f in data.get("findings", []):
        fid = f.get("id")
        if not fid:
            errors.append("finding without id")
            continue
        if fid in ids:
            errors.append(f"duplicate id {fid}")
        ids.add(fid)
        if not f.get("locations"):
            errors.append(f"{fid}: no locations")
        if not (f.get("evidence") or "").strip():
            errors.append(f"{fid}: empty evidence")
        if f.get("severity") not in SEVERITIES:
            errors.append(f"{fid}: bad severity {f.get('severity')!r}")
        if not f.get("lens"):
            errors.append(f"{fid}: no lens")
    for q in data.get("questions", []):
        if q.get("id") in ids:
            errors.append(f"question id {q.get('id')} collides with a finding")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("findings")
    ap.add_argument("--out", help="output path (default: REPORT.md next to findings.json)")
    args = ap.parse_args()
    path = Path(args.findings)
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        print("findings.json has problems — fix them before rendering:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)
    out = Path(args.out) if args.out else path.with_name("REPORT.md")
    out.write_text(render(data), encoding="utf-8")
    n_f, n_q = len(data.get("findings", [])), len(data.get("questions", []))
    print(f"Wrote {out} ({n_f} findings, {n_q} questions)")


if __name__ == "__main__":
    main()
