# Usage

## Run

```sh
./target/release/office            # from any directory, no arguments needed
./target/release/office --dump     # scan once, print the tree as text
./target/release/office --snapshot room.png   # render the room to a PNG, exit
```

`assets/office.png` (the room) with its layout `assets/office.json`,
`assets/character.gif` (the default character) and `assets/pet.gif` (the pet)
are built into the binary at compile time, so it needs no files to run.

On Windows WezTerm from WSL, start it in a WezTerm window of its own:

```sh
./window.sh [office flags...]
```

The script builds the binary if needed. A window of its own keeps images out of
the `wezterm-mux-server`, which drops the whole domain when images are replaced
many times a second.

| Flag            | Default                    | Meaning |
|-----------------|----------------------------|---------|
| `--root DIR`    | `~/.claude/projects` and every `~/.claude-*/projects` | Projects directory; repeat for more |
| `--since DUR`   | `24h`                      | Only sessions whose transcript changed within DUR (`0` = all) |
| `--sprites DIR` | `$XDG_CONFIG_HOME/claude-monitor/sprites` (else `~/.config/claude-monitor/sprites`) | Custom character GIF/PNG files, see [Custom characters](customization.md#custom-characters) |
| `--dump`        | off                        | Scan once, print the tree, edges and usage as text, exit |
| `--snapshot OUT.png` | off                   | Scan once, render the room once a visitor has walked in (at most 30 s on), exit |
| `--offline`     | off                        | Never fetch the accounts' limits; the Usage tab's Accounts say `offline` |
| `--protocol P`  | `auto`                     | `auto`, `iterm2`, `kitty`, `sixel` or `halfblocks`; `auto` asks the terminal, else half blocks |
| `--font WxH`    | asked from the terminal    | Cell size in pixels when the terminal does not answer; with `--protocol`, nothing is asked (default `10x20`) |

`OFFICE_VIEW_TRACE=FILE` also appends every byte written to the terminal to
FILE, for debugging the image stream.

## One room

All sessions share one office. There are no session keys.

- **Rooms:** the office has work places and rest places.
  - *Work:* the manager's desk (right), the 3×3 desk grid of the open plan, and
    seven chairs round the meeting room's table (top right), taken once the nine
    desks are full.
  - *Rest:* the top-left lounge, the kitchen and dining table (left), the
    bottom-right lounge, and the sofa in the manager's office. Seats fill one
    room after another, so three idle agents sit in three rooms, not on one sofa.
  - The lobby, the washroom and the open plan's aisles are for walking and
    waiting. The copy room has no door on the picture, so nobody goes in.
- **Residents:** agents of active sessions take work and rest places. A
  session is active when a running Claude Code process holds it (its
  `sessions/<pid>.json` names it, so a quiet background session counts), or it
  has an agent that is running or active, or not done and busy in the last 5
  minutes. The most recently active lead gets the
  manager's desk; other leads and subagents take the desk grid, then the meeting
  room. Running and active agents work, idle ones rest and doze (`z`), done ones
  rest dimmed with a `✓` and walk out after 10 minutes. An agent waiting for
  you (a question, a plan to approve, or a permission prompt) stays at its desk
  with an orange `?` above its head, and its card says what it waits on.
  Residents beyond the
  free places walk around as visitors instead of overlapping.
- **Visitors:** agents of inactive sessions walk in from the entrance now and
  then, a few at a time, wander a short route through any room with a door
  (lounges, kitchen, washroom, meeting room, manager's office, lobby and open
  plan), and walk out again.
- **Pet:** a pet (`assets/pet.gif`) strolls round the lobby
  for good: along the aisles round the reception desk and to the lounge's and
  meeting room's doors, pausing 1 to 4 seconds at each stop, at half a
  visitor's pace. It never leaves the lobby, never goes to the entrance, and
  steps on when an agent stops where it waits. It is not an agent: it cannot be
  clicked or selected and has no links. It is sized so its usual frame is
  about 0.6 of a character's height (a jump in the GIF can reach higher).
- **Links:** a spawn, message or handback younger than 90 seconds is drawn as a
  still dotted line between the two agents, with a letter travelling along it.
  Visitors have no links.

The office shows no text except the card.

| The manager's office | The lobby |
|---|---|
| ![The lead at the manager's desk, a speech bubble over its head; another agent dozes on the sofa.](office-manager.png) | ![A visitor walks in through the entrance while the pet sits by the reception desk.](office-lobby.png) |

These pictures are `office --snapshot` renders with the default character,
so they hold no custom art.

## Keys

| Key                              | Action |
|----------------------------------|--------|
| click an agent (visitors too)    | select it and open its card: name, role (session lead, or subagent and its type), what it did, whom it dealt with |
| click elsewhere, `esc`           | close the card |
| `i`                              | open or close the card of the selected agent |
| `↑`/`↓`, `k`/`j`, `tab`, wheel   | select the previous or next agent |
| `enter`                          | open the selected agent in the tree view |
| `p`                              | open the tree on the selected agent, with its session in [Claude Code's terminal](#session-panel) |
| `v`                              | switch between the office and the tree view |
| `r`                              | rescan |
| `q`, `esc`, `ctrl+c`             | quit (`esc` closes an open card first) |

In the tree view, `enter`/`space` collapse and `tab`, `1` `2` `3` switch tabs.

## Tree view

Press `v` to switch between the office and the tree.

![The tree view: three sessions, one with a running subagent selected, one waiting on a question. The session panel sits under the tree, and the selected agent's activity is on the right.](tree.png)

### Screen

- **Header:** session, agent and running counts, last scan time, time window.
- **Left pane:** a collapsible tree of sessions and their subagents, nested
  subagents included. Each row shows status, title, agent type, model, the
  agent's own tokens and the age of its last activity. A running session's
  row also says how it runs: `bg` in the background, so `p` opens it in the
  panel; `tty` in a terminal of its own, which `p` cannot open.
- **Right pane, tab 1 Activity:** the selected agent's details and its last 50
  events, newest first. While it runs, `now:` shows the pending tool call.
- **Tab 2 Interactions:** edges into and out of the selected agent, plus an
  ASCII graph of its session with spawn labels, messages and handbacks.
- **Tab 3 Usage:** first the Accounts (below), then a token bar per agent in
  the session, totals by model and the session total.

### Accounts

The Usage tab starts with every account's plan limits, as bars like the
session's:

```
Accounts  fetched 01:21:43
default               token expired, open claude with this account
personal 5h           ███████████████████████ 100%  resets 02:00
         7d           ████████░░░░░░░░░░░░░░░  39%  resets Thu 18:00
work 5h               ███████████░░░░░░░░░░░░  52%  resets 03:40
     7d               ██░░░░░░░░░░░░░░░░░░░░░  12%  resets Sun 05:00
```

- An account is `~/.claude` (`default`) or a `~/.claude-<name>` directory
  (`<name>`) holding `.credentials.json` (`%USERPROFILE%` on Windows).
- The numbers come from `GET https://api.anthropic.com/api/oauth/usage` with
  the account's OAuth access token (`five_hour` and `seven_day`:
  `utilization` in percent and `resets_at`), the request Claude Code's own
  usage display makes. Reset times are local.
- The token is only read: never refreshed, written, shown or logged. An
  expired one is not sent; log in again by opening `claude` with that account.
- Fetching starts the first time the Usage tab shows, in the background, then
  runs once a minute per account, and again on `r` (never twice within 10 s).
  `--dump` and `--snapshot` never fetch, nor does `--offline`.
- A failure is one line instead of the bars: `offline`, `timeout`, `HTTP 429`,
  `token rejected (HTTP 401)`, and so on.

Status glyphs:

| Glyph | Status  | Rule                                                              |
|-------|---------|-------------------------------------------------------------------|
| `?`   | waiting | last tool_use has no tool_result, nothing written for 3s (up to 1h), and it stops for you: always for `AskUserQuestion` and `ExitPlanMode`; in `default` (manual) and `plan` mode for any tool but reads, searches and spawns; in `acceptEdits` for any of those but file edits; never in `auto` or `bypassPermissions`. Subagents use their session's mode. |
| `●`   | running | last tool_use has no tool_result yet and the file was written < 2m ago |
| `◐`   | active  | file written < 30s ago                                            |
| `○`   | idle    | otherwise                                                         |
| `✓`   | done    | subagent meta says `finished: true`                               |

When an agent turns `?`, office rings the terminal bell and sends a desktop
notification naming it and what it waits on (OSC 9: iTerm2, WezTerm, kitty,
Ghostty and others show it; other terminals ignore it, and Windows Terminal
plays or flashes the bell as its `bellStyle` says). It alerts once per wait,
and not for agents already waiting when office starts. `--quiet` turns it off.

The transcript records no line when a permission prompt opens or is answered,
so `?` is inferred: in a mode that asks, a command you already approved that
runs longer than 3 seconds also shows `?` until it finishes, and so does one
your settings allow without asking.

### Tree keys

| Key               | Action                     |
|-------------------|----------------------------|
| `↑`/`↓`, `k`/`j`  | move the selection         |
| `enter`, `space`  | collapse or expand a node  |
| `tab`             | next tab                   |
| `1` `2` `3`       | Activity, Interactions, Usage |
| `p`               | open the session in [Claude Code's terminal](#session-panel), resuming it in the background first if it is not running |
| `pgup` `pgdn`     | scroll the session's conversation |
| `n`               | start a [new session](#new-session) in a folder you pick |
| mouse drag        | select text inside one pane (tree, session or details) and copy it to the clipboard on release, through the terminal (OSC 52; in tmux, `set -g set-clipboard on`) |
| `v`               | switch to the office view  |
| `r`               | drop all state and rescan  |
| `q`, `ctrl+c`     | quit                       |

## Session panel

Under the tree sits a panel for the session of the selected row (a subagent's
row means its session). It shows the session's conversation as Claude Code
does, newest at the bottom: your prompts after `>`, its replies after `●`,
whole and wrapped, its tool calls on one line each. A question or a plan it
waits on shows under them. `pgup` and `pgdn` scroll it.

`p` opens the session in Claude Code's own terminal, inside the panel,
which then takes the full width. office runs `claude attach <id>` of the
session's background session in a pseudo-terminal. A session that is not
running is resumed first with `claude --resume <id> --bg`, in its folder and
under its config dir, and the terminal opens once it runs. Everything Claude
Code does works there: prompts, slash commands, permission dialogs,
questions.

Every key goes to Claude Code but `esc`, which detaches: the terminal closes
and the tree has the keys again. So Claude Code never sees `esc` here: use
`ctrl+c` to interrupt it, and pick an option to leave a dialog. The session
keeps running in the background, also after office quits.
`claude attach <id>` shows it in any terminal, and `claude stop <id>` ends it.

Only background sessions can be attached. For a session open in a terminal of
its own, the panel says so. Exit it there and press `p` to reopen it here.

A background session cannot ask whether to trust its folder, so Claude Code
refuses one in a folder that account has not trusted yet. The panel then says
so, with the command that trusts it, and `p` again runs `claude --resume <id>`
in the panel's terminal, in the foreground: answer Claude Code's trust prompt
there and use the session. Every key goes to it, `esc` too, and the panel
closes when you exit Claude. Once trusted, `p` opens it in the background.
office never marks a folder trusted itself.

Claude Code never saves trust for your home directory, so a session started
there never runs in the background. `p` runs it in the foreground in the
panel at once, and Claude Code asks for trust each time. Start sessions in a
project folder to avoid that.

## New session

`n` in the tree opens a picker over it. Pick the folder from those your
sessions ran in, most recent first (type to filter, `↑`/`↓` to pick), or type
a path starting with `/` or `~` (`tab` completes it). `ctrl+t` switches the
account, starting with the selected session's. `enter` takes the folder, then
type the first prompt: `enter` starts `claude --bg -- <prompt>` there, so the
prompt reaches the session as your own message. A session writes nothing
before its first prompt, so it needs one to show in the tree. Once a scan
shows it, it is selected and opens in Claude Code's terminal. `esc` goes back
a step.

A folder the account has not trusted yet cannot start in the background: the
note says so, and `p` starts it in the foreground in the panel's terminal
instead, where you answer Claude Code's trust prompt. In your home directory
it starts there at once.

## Waiting status

The transcript records no line when a permission prompt opens, so the tree
guesses `?` (waiting) from it. A hook makes it exact. Install it once, into
the `settings.json` of `~/.claude` and every `~/.claude-*` (a copy of the old
file is kept as `settings.json.bak-office`):

```sh
office hook install      # office hook uninstall removes it again
```

Run it with the `office` you keep, such as `~/.local/bin/office`: the hook
runs that very file, so a build directory that gets cleaned breaks it.
Installing again also removes the prompt waiter (`office hook wait`) that
older versions installed; until then, that waiter does nothing.

The `PermissionRequest` hook (`office hook permission`) files each request
while office runs, in `$XDG_STATE_HOME/claude-monitor/bridge` (else
`~/.local/state/claude-monitor/bridge`), and removes it once Claude Code's own
dialog is answered, or after 10 minutes. It never answers a request. When
office is not running, it returns at once. Headless runs (`claude -p`, the
Agent SDK) are left alone.
