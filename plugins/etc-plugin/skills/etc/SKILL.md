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

3. **Expand in every direction, not just nearby.** The most common miss is
   finding near-neighbors of the examples and stopping. If the listed items are
   all one kind, look for the other kinds. For each named item, ask: "what is it
   NOT covering?" Where relevant, consider:
   - edge cases and boundary conditions
   - failure and error paths — especially things that fail silently
   - hostile, malformed, or unexpected input
   - behavior at scale (10x or 100x more data, users, traffic)
   - concurrency, timing, and ordering
   - interactions between components, not just each part in isolation
   - the opposite of what the examples suggest
4. **Enumerate before acting.** Before doing the work, state what you will
   check — including candidates not in the user's list — so anchoring is
   visible and correctable.
5. **Report beyond-the-list findings explicitly.** After acting, call out what
   you found outside the user's list. If you found nothing extra, say what you
   checked beyond the list anyway.
6. **Ask if unclear.** If the general category is ambiguous, ask one clarifying
   question before defaulting to only the listed examples.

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
