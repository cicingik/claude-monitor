"""Render docs/tree.png: the tree view over made-up sessions.

Writes demo transcripts into a temporary HOME, runs office there in a
detached tmux pane (half blocks, no network), switches to the tree, and
paints the pane's text and colours into a PNG.

    python3 tools/tree_shot.py [OUT.png]

Needs tmux, Pillow and a release build (cargo build --release).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
COLS, ROWS = 150, 42
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FG, BG = (220, 220, 220), (24, 24, 27)
NOW = datetime.now(timezone.utc)


def at(minutes_ago):
    return (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def user(t, text, cwd=None):
    line = {"type": "user", "timestamp": at(t), "message": {"content": text}}
    if cwd:
        line["cwd"] = cwd
    return line


def result(t, tool_id, text):
    return {"type": "user", "timestamp": at(t), "message": {"content": [{"type": "tool_result", "tool_use_id": tool_id, "content": text}]}}


def say(t, mid, model, content, out=400):
    usage = {"input_tokens": 1200, "output_tokens": out, "cache_read_input_tokens": 18000}
    return {"type": "assistant", "timestamp": at(t), "message": {"id": mid, "model": model, "usage": usage, "content": content}}


def text(s):
    return [{"type": "text", "text": s}]


def tool(tool_id, name, **inp):
    return [{"type": "tool_use", "id": tool_id, "name": name, "input": inp}]


def write(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(l) + "\n" for l in lines))


OPUS, SONNET, HAIKU = "claude-opus-4-5", "claude-sonnet-4-5", "claude-haiku-4-5"


def sessions(projects):
    """Three sessions: one with a running subagent, one waiting on you, one idle."""
    shop = projects / "-home-you-shop"
    write(shop / "s-shop.jsonl", [
        user(9, "add a rate limiter to the checkout API", cwd="/home/you/shop"),
        {"type": "ai-title", "aiTitle": "Rate limit the checkout API"},
        say(8.8, "m1", OPUS, text("I'll map the routes first, then write the limiter with tests.")),
        say(8.7, "m2", OPUS, tool("t1", "Agent", description="map the API routes", subagent_type="Explore")),
        result(6, "t1", "12 routes, checkout lives in src/api/checkout.rs"),
        say(5.9, "m3", OPUS, tool("t2", "Agent", description="write limiter tests", subagent_type="general-purpose")),
        say(5.8, "m4", OPUS, tool("t3", "Edit", file_path="src/api/limit.rs")),
        result(5.7, "t3", "ok"),
        say(0.2, "m5", OPUS, tool("t4", "Bash", command="cargo test limit")),
    ])
    subs = shop / "s-shop" / "subagents"
    write(subs / "agent-a1.jsonl", [
        say(8.6, "x1", HAIKU, tool("u1", "Grep", pattern="Router::new")),
        result(8.5, "u1", "src/api/mod.rs"),
        say(8.4, "x2", HAIKU, tool("u2", "Read", file_path="src/api/checkout.rs")),
        result(8.3, "u2", "..."),
        say(6.1, "x3", HAIKU, text("12 routes, checkout lives in src/api/checkout.rs")),
    ])
    (subs / "agent-a1.meta.json").write_text(json.dumps({"agentType": "Explore", "description": "map the API routes", "toolUseId": "t1", "finished": True}))
    write(subs / "agent-a2.jsonl", [
        say(5.6, "y1", SONNET, tool("v1", "Write", file_path="tests/limit.rs")),
        result(5.5, "v1", "ok"),
        say(0.3, "y2", SONNET, tool("v2", "Bash", command="cargo test --test limit")),
    ])
    (subs / "agent-a2.meta.json").write_text(json.dumps({"agentType": "general-purpose", "description": "write limiter tests", "toolUseId": "t2"}))

    blog = projects / "-home-you-blog"
    write(blog / "s-blog.jsonl", [
        user(4, "move the blog to the new theme", cwd="/home/you/blog"),
        {"type": "ai-title", "aiTitle": "Move the blog to the new theme"},
        say(3.5, "b1", SONNET, text("Two themes fit. Which one?")),
        say(3.4, "b2", SONNET, tool("q1", "AskUserQuestion", questions=[{"question": "Which theme?", "options": [{"label": "Paper"}, {"label": "Ink"}]}])),
    ])

    notes = projects / "-home-you-notes"
    write(notes / "s-notes.jsonl", [
        user(50, "summarise this week's notes", cwd="/home/you/notes"),
        {"type": "ai-title", "aiTitle": "Summarise this week's notes"},
        say(49, "n1", HAIKU, tool("r1", "Glob", pattern="2026-*/*.md")),
        result(48.9, "r1", "7 files"),
        say(47, "n2", HAIKU, text("Done: notes/week.md has the summary.")),
    ])
    # Waiting needs a few quiet seconds after the last write.
    old = time.time() - 200
    os.utime(blog / "s-blog.jsonl", (old, old))
    os.utime(notes / "s-notes.jsonl", (old - 2600, old - 2600))


def sh(*args, **kw):
    return subprocess.run(args, check=True, capture_output=True, text=True, **kw).stdout


def capture(home):
    name = f"tree-shot-{os.getpid()}"
    office = REPO / "target" / "release" / "office"
    cmd = f"HOME={home} TERM=xterm-256color {office} --protocol halfblocks --font 10x20 --offline --quiet"
    sh("tmux", "new-session", "-d", "-s", name, "-x", str(COLS), "-y", str(ROWS), cmd)
    try:
        time.sleep(2)
        sh("tmux", "send-keys", "-t", name, "v")
        time.sleep(1)
        sh("tmux", "send-keys", "-t", name, "j", "j")  # select the running subagent
        time.sleep(1.5)
        return sh("tmux", "capture-pane", "-t", name, "-e", "-p")
    finally:
        subprocess.run(["tmux", "kill-session", "-t", name], capture_output=True)


def xterm256(n):
    base = [(0, 0, 0), (205, 49, 49), (13, 188, 121), (229, 229, 16), (36, 114, 200), (188, 63, 188), (17, 168, 205), (229, 229, 229),
            (102, 102, 102), (241, 76, 76), (35, 209, 139), (245, 245, 67), (59, 142, 234), (214, 112, 214), (41, 184, 219), (255, 255, 255)]
    if n < 16:
        return base[n]
    if n < 232:
        n -= 16
        steps = [0, 95, 135, 175, 215, 255]
        return steps[n // 36], steps[n // 6 % 6], steps[n % 6]
    v = 8 + (n - 232) * 10
    return v, v, v


def colour(params, i):
    """The colour starting at params[i] (after 38 or 48), and how many params it used."""
    if params[i] == 5:
        return xterm256(params[i + 1]), 2
    return tuple(params[i + 1:i + 4]), 4


def parse(dump):
    """Rows of (char, fg, bg, bold) cells from tmux capture-pane -e."""
    rows = []
    fg, bg, bold, rev = FG, BG, False, False
    for line in dump.split("\n")[:ROWS]:
        cells = []
        for m in re.finditer(r"\x1b\[([0-9;]*)m|(.)", line):
            if m.group(2) is not None:
                a, b = (bg, fg) if rev else (fg, bg)
                cells.append((m.group(2), a, b, bold))
                continue
            ps = [int(p) if p else 0 for p in m.group(1).split(";")]
            i = 0
            while i < len(ps):
                p = ps[i]
                if p == 0:
                    fg, bg, bold, rev = FG, BG, False, False
                elif p == 1:
                    bold = True
                elif p == 22:
                    bold = False
                elif p == 7:
                    rev = True
                elif p == 27:
                    rev = False
                elif 30 <= p <= 37 or 90 <= p <= 97:
                    fg = xterm256(p - 30 if p < 90 else p - 82)
                elif 40 <= p <= 47 or 100 <= p <= 107:
                    bg = xterm256(p - 40 if p < 100 else p - 92)
                elif p == 39:
                    fg = FG
                elif p == 49:
                    bg = BG
                elif p in (38, 48):
                    c, used = colour(ps, i + 1)
                    fg, bg = (c, bg) if p == 38 else (fg, c)
                    i += used
                i += 1
        rows.append(cells)
    return rows


def paint(rows, out):
    font, bold = ImageFont.truetype(FONT, 16), ImageFont.truetype(FONT_BOLD, 16)
    cw, ch = round(font.getlength("M")), 20
    img = Image.new("RGB", (COLS * cw, ROWS * ch), BG)
    d = ImageDraw.Draw(img)
    for y, cells in enumerate(rows):
        for x, (c, fg, bg, b) in enumerate(cells[:COLS]):
            box = (x * cw, y * ch, (x + 1) * cw, (y + 1) * ch)
            if bg != BG:
                d.rectangle(box, fill=bg)
            if c == "▀":
                d.rectangle((box[0], box[1], box[2], box[1] + ch // 2), fill=fg)
            elif c == "▄":
                d.rectangle((box[0], box[1] + ch // 2, box[2], box[3]), fill=fg)
            elif c == "█":
                d.rectangle(box, fill=fg)
            elif c != " ":
                d.text((box[0], box[1] + 1), c, fill=fg, font=bold if b else font)
    img.save(out, optimize=True)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "docs" / "tree.png"
    with tempfile.TemporaryDirectory() as home:
        sessions(Path(home) / ".claude" / "projects")
        dump = capture(home)
    paint(parse(dump), out)
    print(out)


if __name__ == "__main__":
    main()
