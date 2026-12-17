# outside-review

An agent skill for running an independent, whole-codebase "outside review" of a software project: a maintainer interview, seven review lenses (stack, architecture, data model, tests, security, UX, docs) plus a science lens for research software, an evidence-backed report the maintainer answers, and filing accepted findings as a master issue with sub-issues.

See [SKILL.md](SKILL.md) for the full workflow.

## Install

Clone the repo and link it into your agent's skills folder, so `git pull` updates it:

```bash
git clone https://github.com/jeandavidt/outside-review.git ~/Developer/jeandavidt/outside-review
ln -s ~/Developer/jeandavidt/outside-review ~/.claude/skills/outside-review        # Claude Code
ln -s ~/Developer/jeandavidt/outside-review ~/.gemini/antigravity/skills/outside-review  # Antigravity
```

Update:

```bash
git -C ~/Developer/jeandavidt/outside-review pull
```
