# Customization

## Custom characters

Put your own `.gif` or `.png` characters in the sprites directory
(`~/.config/claude-monitor/sprites` by default, or `--sprites <dir>`). Each
agent picks, in order:

1. the file named after its agent type: `general-purpose.gif`, `Explore.png`,
   `my-agent.gif`, and `session.gif` for the main agent;
2. otherwise one of the files not named after an agent type in use, chosen by a
   stable hash of the agent id;
3. otherwise the default character, `assets/character.gif`.

Animated GIFs keep their frame delays. A missing directory or a broken file
never stops the monitor.

These files stay on your machine. Keep them in the sprites directory, not in
this repository: `sprites/` is in `.gitignore`.

## Custom office

office draws the built-in room with no setup. To use your own, put an
`office.png` in `~/.config/claude-monitor/office/`, or pass `--office DIR`.
Beside it, `office.json` says where everything is. Without one, the built-in
layout is used, which suits a repaint of the built-in room
(`assets/forest.png` is one: try `--office` on a folder holding it as
`office.png`).

office never looks at the picture's pixels to find its way. The layout is a
walk graph: named points (nodes) in the picture's pixels, and corridors
between them. Characters walk only along corridors, so a door is just a node
in the doorway with a corridor through it. Some nodes have a role:

| Key | What it is |
|-----|------------|
| `size` | `[width, height]`: the pixels the coordinates are in (the picture is scaled to it) |
| `character_height` | a character's height as a share of the picture's (optional, default `0.07`) |
| `nodes` | `[name, x, y]` each |
| `corridors` | `[name, name]` each, walkable both ways |
| `exit` | where agents walk in and out |
| `lead_desk` | the desk of the most recently active lead |
| `desks` | the other work places, filled in this order |
| `chairs` | more work places, once the desks are taken (the meeting room) |
| `rest` | rest rooms, each a list of its seats: idle agents take a seat of each room in turn |
| `pet_stops` | where the pet strolls |

Visitors wait at any other node that keeps a character's width clear of every
place.

The quickest start is the built-in room itself:

```sh
office layout init ~/.config/claude-monitor/office   # its office.png and office.json
office layout ~/.config/claude-monitor/office        # check it, draw office-preview.png
```

Edit the picture and the json, then run `office layout DIR` again. It names
the first mistake it finds (a corridor or role naming no node, a node off
the picture or named twice, no desk, a place no corridor reaches from the
exit). When it is usable, it draws the graph over your picture into
`DIR/office-preview.png`: corridors red, desks blue, meeting chairs cyan,
rest seats green (ticked by the order they fill), visitor stops magenta, the
exit yellow and the pet's stops in orange rings. office itself refuses to
start on a layout `office layout` rejects, and says why.

## Art and licensing

The room is `assets/office.png`, the default character is
`assets/character.gif` and the pet is `assets/pet.gif`, all built into the
binary. Custom sprites are loaded only
from your local directory at run time and are never copied anywhere; only use
art you have the right to use.
