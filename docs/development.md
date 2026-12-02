# Development

```sh
cargo build --release && cargo test && cargo clippy -- -D warnings
```

Some tests read `assets/office.png` and check the built-in layout,
`assets/office.json`, against its walls. `office layout DIR` draws a layout
over its picture (see [Custom office](customization.md#custom-office)).

`assets/forest.png` is the same room painted as a forest camp, every place
where `assets/office.json` expects it. `python3 tools/forest_map.py [OUT.png]`
repaints it (needs Pillow and numpy).

The pictures in `docs/` are made by commands, not by hand:

- `office.png`, `office-manager.png` and `office-lobby.png` are `office --snapshot`
  renders with the default character (`--sprites` pointed at an empty directory).
- `tree.png` is `python3 tools/tree_shot.py`. It runs the release build over
  made-up sessions in a temporary `HOME`, in a tmux pane, and paints the pane
  (needs tmux and Pillow).

## Code map

| File | What it does |
|------|--------------|
| `src/main.rs` | startup, the frame loop, `--dump` and `--snapshot` |
| `src/cli.rs` | flags and the usage text |
| `src/terminal.rs` | the terminal's graphics protocol, and restoring it on exit |
| `src/patch.rs` | iTerm2 incremental painting: only the cells that changed |
| `src/scene.rs` | where the room sits in the pane, and the character sprites |
| `src/cast.rs` | custom characters from the sprites directory |
| `src/actors.rs` | who sits where; `actors/layout.rs` layout files, `actors/graph.rs` the walk graph, `actors/walk.rs` movement, `actors/paint.rs` drawing |
| `src/scan.rs` | the scan of every projects directory; `scan/transcript.rs` one transcript, `scan/text.rs` text and time helpers |
| `src/ui.rs` | app state and keys; `ui/draw.rs` the tree view, `ui/panel.rs` the session panel, `ui/card.rs` the office card, `ui/select.rs` mouse selection |
| `src/bridge.rs` | the permission hook, who holds a session, and starting `claude` |
| `src/embed.rs` | Claude Code's terminal in the panel: `claude attach` in a pseudo-terminal |
| `src/edit.rs` | the new-session picker's line being typed |
| `src/markdown.rs` | replies rendered as in Claude Code |
| `src/limits.rs` | the accounts' plan limits |
| `src/format.rs` | times, durations and labels as printed |
