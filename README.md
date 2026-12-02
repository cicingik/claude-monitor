# claude-monitor

A terminal app that watches your Claude Code agents. It shows what each session
and subagent is doing, how they interact (spawn, message, handback), and how
many tokens each one used. It reads the transcripts under `~/.claude*/projects`
and never calls Claude.

The office view draws every session as pixel-art characters in one office.
Agents that work sit at desks, idle ones rest in the lounges, and agents that
wait for you show an orange `?`. Click an agent to see what it did.

![The office: six sessions at once. The lead works at the manager's desk, idle agents doze in the lounges and the kitchen, a visitor walks in past reception, and the pet sits in the lobby.](docs/office.png)

Press `v` for the tree view. It lists sessions and their subagents, with each
agent's activity, interactions, and token usage. Press `p` there to open a
session in Claude Code's own terminal.

![The tree view: three sessions, one with a running subagent selected, one waiting on a question. The session panel sits under the tree, and the selected agent's activity is on the right.](docs/tree.png)

## Install

Build from source with Rust 1.85 or newer:

```sh
git clone <this repository> claude-monitor
cd claude-monitor
cargo build --release
./target/release/office
```

For release archives, checksums, Windows, and terminal support, see
[Install](docs/install.md).

## Docs

- [Install](docs/install.md): release archives, building from source, and
  cross-building with `build.sh`.
- [Usage](docs/usage.md): flags, the office, keys, the tree view, the session
  panel, and the waiting-status hook.
- [Customization](docs/customization.md): your own characters and office
  layout.
- [Data sources](docs/data-sources.md): which files office reads and how it
  derives usage and links.
- [Development](docs/development.md): build, test, and the code map.
