# docs/agent-logs — Session Proof-of-Work

Every session ends with a per-session log file. No log = work did not happen.

- **File:** `docs/agent-logs/<handle>/YYYY-MM-DD-HHmm.md` (handle = `git config udis.contributor`,
  timestamp = session END, 24h).
- **Format:** exact header + sections per `AGENTRULES.md` §3. Enforced by `scripts/lint-logs.mjs`.
- **Roster:** [`CONTRIBUTORS.md`](./CONTRIBUTORS.md) — add your handle row in your first session.
- **Backlog:** [`KNOWN_ISSUES.md`](./KNOWN_ISSUES.md) — pre-existing failures; never silently add
  new ones.
- Never edit another contributor's file or rewrite history. One session = one new file, shipped in
  the session's last commit.
