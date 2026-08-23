# Testing the `/etc` skill

The suite separates two questions:

1. **Trigger precision:** `trigger-evals.json` contains positive cases and hard
   negatives such as Unix paths, ordinary `etc.`, embedded markers, ellipses,
   list items that happen to be `/etc`, and explicit exhaustive instructions.
2. **Behavioral value:** `evals.json` contains paired prompts. `prompt` uses the
   marker; `baseline_prompt` asks for the same named checks without it.

Run `python3 scripts/check_skill.py` from the skill directory (or pass the full
path from the repository root) before every release. It validates the skill,
plugin metadata, eval fixtures, publishing-case counts, and repository links.

For a behavioral comparison, execute each `prompt` and `baseline_prompt` in
separate clean agent sessions using the same model and settings. Save the final
responses under an iteration directory, then grade both against the case's
`expectations`. The useful signal is not merely a longer answer. The marker run
should cover the named examples, infer the correct broader category, include
materially different and orthogonal concerns, prioritize what matters first, and
identify what went beyond the list. It should also stop at a proportionate review
boundary: a short snippet should produce focused checks and stated unknowns, not
an invented full audit.

Behavioral expectations intentionally accept equivalent evidence rather than
requiring magic words such as “beyond the list.” For explicit reporting, grade
whether the response makes the requested checks and additional checks
distinguishable through headings, sequencing, an explanation, or another clear
mapping. For breadth, count only distinct dimensions tied to the supplied facts;
multiple synonyms or more variants of the same named item do not count as
orthogonal coverage. For prioritization, look for a meaningful ordering or
blocker-versus-follow-up distinction, not just a long unranked checklist.

Use at least three repetitions before treating a difference as stable. Models
can naturally broaden a review even without the marker, so compare consistency,
category diversity, prioritization, and scope discipline rather than expecting
every baseline to fail. Keep generated run outputs in the iteration workspace;
they are evidence for analysis, not fixtures in this tracked eval directory.
