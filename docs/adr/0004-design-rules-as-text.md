# ADR 0004: Third-party design rules only as copied text, not as skill or plugin

Status: accepted, 2026-12-21

## Context
The dashboard should not look like typical AI output. Ready-made agent skills exist for this:
Leonxlnx/taste-skill (MIT), pbakaus/impeccable (Apache-2.0), claudiusararu/unslop-ui-skill (MIT).
The usual integration is a Claude Code plugin or a skill folder under `.claude/skills/`.

Checked on 2026-12-21:
- taste-skill ships Node scripts, an `install.sh` and, in the frontmatter of `SKILL.md`, a **Stop hook** that starts Node.
- impeccable ships a CLI, a downloaded Rust binary, hooks and browser extensions.
- unslop-ui-skill is plain Markdown.

## Decision
- We copy **only the rule texts** (taste-skill `SKILL.md`; unslop `SKILL.md` and `TELLS.md`) unchanged to
  `docs/design/vendor/`, pinned to a commit (`SOURCE`), with license text and origin (`vendor/README.md`).
- No plugin, no skill folder, no cloning, nothing is executed. The texts are reading context while designing.
- Our own concept (`docs/design/CONCEPT.md`) takes precedence where the rules contradict it or do not fit.
- impeccable is not used: too much executable code for a static page.

## Reasons
- **Security:** Skills and hooks run with the agent's rights on this machine. The taste-skill Stop hook
  would start code after every answer. For a few design rules that is an unnecessary supply-chain risk.
- **Effort:** The value is in the text (which patterns look generated). Scripts, browser checks and generators
  are not needed for a single static page.
- **Traceability:** A pinned commit does not change unnoticed; a plugin updates itself.
- **License:** Both sources are MIT. Copying is allowed if the copyright notice and license text are included.

## Consequences
- `docs/design/vendor/taste-skill/SKILL.md` must **never** be copied to `.claude/skills/` (otherwise the hook runs too).
- Updates of the sources do not arrive automatically. If needed: fetch new files from the desired commit, read them, adjust `SOURCE`.
- The rules only work if the agent reads them while designing. So refer to them explicitly when building the page.
