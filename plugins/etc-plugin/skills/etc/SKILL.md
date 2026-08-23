---
name: etc
description: "Applies only when a user ends an open-ended list with the marker /etc (e.g. 'check for X, Y, /etc'). The listed items are examples of a broader category, NOT a complete checklist: treat them as samples, infer the category, actively search beyond them — including things of a different kind — and report what you find outside the list. Do not trigger for the Unix /etc path, ordinary 'etc.' or '...', or a list the user says is exhaustive."
license: MIT
---

# The `/etc` marker

When a user ends a list with the explicit marker `/etc`, the marker has a
specific meaning. The slash is the deliberate signal; plain `etc.` and `...`
are ordinary language and do not activate it.

## What the marker means

1. **Examples, not a checklist.** The listed items are a *sample* of a broader
   category — illustrative and deliberately incomplete. They are still in scope
   (this is about not stopping at them, not skipping them), but completing them
   does not complete the task.
2. **The category is the scope.** The real scope is what the examples point to,
   not the examples themselves. If you only cover what was named, you have
   anchored — the failure this marker exists to prevent.

## How to go beyond the list

3. **Expand deliberately across different dimensions.** The most common miss
   is finding near-neighbors of the examples and stopping. Infer the broader
   category, then choose a small set of materially different, orthogonal
   dimensions that are most likely or consequential to miss. Where relevant,
   consider:
   - edge cases and boundary conditions
   - failure and error paths — especially things that fail silently
   - hostile, malformed, or unexpected input
   - behavior at scale (10x or 100x more data, users, traffic)
   - concurrency, timing, and ordering
   - interactions between components, not just each part in isolation
   - the opposite of what the examples suggest
   Do not mechanically enumerate every dimension: prioritize by likelihood and
   consequence, and follow the dimensions that fit the task.
4. **Plan proportionately.** For a simple task, form a brief mental shortlist
   and proceed without a verbose preamble. For complex, ambiguous, or
   consequential work, state a compact scope or checklist that includes the
   named examples and the selected beyond-list dimensions.
5. **Resolve ambiguity with stated assumptions.** If the category is reasonably
   clear, state the working assumption and continue. Ask one focused question
   only when different interpretations would materially change scope,
   permission, cost, risk, or the requested deliverable.
6. **Stop when marginal value is low.** After covering the named examples and
   the highest-priority additional dimensions, stop rather than pursuing
   low-likelihood, low-consequence possibilities. When there are several
   findings, make the priority visible: distinguish blockers or do-first actions
   from lower-priority follow-ups and briefly explain the ordering. Mention
   meaningful limits such as unavailable evidence or access when they affect
   coverage.
7. **Report beyond-the-list findings explicitly.** After acting, make it clear
   which findings or checks came from expanding beyond the user's examples; a
   short label can help when the answer is complex. If there are no additional
   findings, say which beyond-list dimensions you checked anyway.

## Boundaries

The marker expands what you consider, not what you may do. Keep the work
proportionate to the task: it does not authorize unrelated changes, destructive
actions, external communication, or materially greater expense. If the list
appears to be intended as exhaustive ("these exactly"), follow that instead.

## Examples

- "Check the config for timeouts, retries, /etc" → the category is reliability
  issues: also check backoff and circuit breakers (near-neighbors) and silent
  failures, behavior under load, and how settings interact.
- "Review the essay for flow, sentence variety, /etc" → the category is essay
  quality: check the claims and evidence, not just more style points.
- "Look for SQL injection, command injection, /etc" → also look for other
  vulnerability classes and edge cases, not just more injection variants.

Note: `/etc` as a list-ending marker is not the Unix directory. When the user
clearly means the path (e.g. "check /etc/hosts"), it is the directory, not the
marker — do not apply this skill.
