# Data sources

office is read-only. It reads transcript files under `~/.claude/projects` and every
`~/.claude-*/projects` (so the sessions of several accounts show together). Its
only network call is the one that shows each account's plan limits in the
tree's Usage tab (see [Accounts](usage.md#accounts)), made once that tab is shown;
`--offline` turns it off. It never calls Claude.

Transcripts are under `--root` (default `~/.claude/projects` and every
`~/.claude-*/projects`). Besides them, office reads these files of each account
(`~/.claude` and every `~/.claude-*`), and never writes them except where noted:

| File | For |
|------|-----|
| `.credentials.json` | the [Accounts](usage.md#accounts) limits |
| `sessions/<pid>.json` | which sessions a running Claude Code process holds, and whether in the background (`claude attach` takes its job id) |
| `settings.json` | `office hook install` and `uninstall` write it |

- `<project>/<sessionId>.jsonl`: the main session, one JSON object per line.
  The project directory is the session cwd with `/` replaced by `-`; the UI
  shows the last segment of the cwd.
- `<project>/<sessionId>/subagents/agent-<agentId>.jsonl`: a subagent
  transcript, same schema.
- `<project>/<sessionId>/subagents/agent-<agentId>.meta.json`: `agentType`,
  `description`, `toolUseId`, `finished`.

Line types used: `assistant` (model, usage, `tool_use` and `text` blocks),
`user` (prompts, `tool_result`, handback notices), `ai-title` and
`permission-mode`. Other types, unknown fields and malformed lines are skipped.

How the numbers and links are derived:

- **Usage.** Claude Code writes one assistant line per content block and repeats
  the full usage on each, so usage is counted once per `message.id`. Turns are
  distinct `message.id`s. A row's tokens are input + output + cache read +
  cache write for that agent alone.
- **Spawn edge.** A subagent's `meta.toolUseId` is the id of the `Agent` (or
  `Task`) tool_use that started it. Its parent is whichever transcript holds
  that id: the session or another subagent. If none does, the parent is the
  session.
- **Message edge.** A `SendMessage` tool_use, from the agent whose transcript
  holds it to `input.to` (an agent id, or a name given at spawn).
- **Handback edge.** A user line containing `<agent-message from="<agentId>"`,
  from that agent to the transcript owner.

The tree and `--dump` show short summaries: tool names with a short argument,
and at most 60 characters of any prompt or reply. The session panel shows the
session's prompts and replies whole (up to 4000 characters each, the last 50
events), as Claude Code's own window does. Transcripts can hold secrets, so
mind who sees your screen while the panel is open.
