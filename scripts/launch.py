#!/usr/bin/env python3
"""assets/launch.svg: the launch log, drawn as a mission-control departure board and a launch pad.

Left:  a split-flap MISSION MANIFEST. Every project I started in the last 12 months gets a row;
       the letters flap into place, then the board re-flips every 18 s.
         DATE   = when I created it
         FLIGHT = how long I kept building it (created -> last push)
         STATUS = IN ORBIT (has a live demo) · BURNING (pushed in the last 14 days) · PARKED
Right: the newest project sits on the pad, counts down, and lifts off on a loop.
Under: a 12-month timeline with a tick for every launch.
"""
import json
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

import common
import theme as t

USER = sys.argv[1] if len(sys.argv) > 1 else "Kaushik2210"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/launch.svg"
W, H = 830, 420
CW, CH = 11.4, 20             # one flap tile
BX, BY, ROWH = 38, 104, 27    # board origin and row pitch
ROWS = 9
CYCLE = 18.0                  # the board re-flips this often
FLAP = .065                   # seconds per flap frame
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
COLS = [("DATE", 6), ("MISSION", 16), ("STK", 3), ("FLIGHT", 4), ("STATUS", 8)]
STK = {"Python": "PY", "TypeScript": "TS", "JavaScript": "JS", "Java": "JV", "HTML": "WEB", "CSS": "WEB", "MDX": "MDX",
       "Go": "GO", "Rust": "RS", "C": "C", "C++": "CPP", "Jupyter Notebook": "NB", "Shell": "SH"}


def _ctf_desc():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ctf", "desc.hex")
    return open(f, encoding="utf-8").read().strip() if os.path.exists(f) else ""


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def col_x(ci):
    return BX + sum(w + 1 for _, w in COLS[:ci]) * CW


def flip_field(x, y, final, start, color, rnd, weight="600"):
    """One board field: a few random frames, then the real text; re-flips every CYCLE seconds."""
    xs = " ".join(f"{x + i * CW + CW / 2:.1f}" for i in range(len(final)))
    k = lambda v: f"{v / CYCLE:.4f}"
    n = 3 + rnd.randint(0, 2)
    end = start + n * FLAP
    out = []
    for i in range(n):
        junk = "".join(c if c == " " and rnd.random() < .5 else rnd.choice(CHARS) for c in final)
        a, b = start + i * FLAP, start + (i + 1) * FLAP
        out.append(f'<text x="{xs}" y="{y}" class="flap" fill="{t.TEXT2}" opacity="0">{escape(junk)}'
                   f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{k(a)};{k(b)}" calcMode="discrete" dur="{CYCLE}s" repeatCount="indefinite"/></text>')
    out.append(f'<text x="{xs}" y="{y}" class="flap" fill="{color}" font-weight="{weight}">{escape(final)}'
               f'<animate attributeName="opacity" values="1;0;1" keyTimes="0;{k(start)};{k(end)}" calcMode="discrete" dur="{CYCLE}s" repeatCount="indefinite"/></text>')
    return "".join(out)


def tiles(x, y, n):
    return f'<rect x="{x:.1f}" y="{y}" width="{n * CW:.1f}" height="{CH}" fill="url(#flaps)"/>'


def main():
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=365)
    rs = [r for r in common.repos(USER)
          if r["name"].lower() != USER.lower() and r.get("size", 0) > 0 and when(r["created_at"]) >= start]
    rs.sort(key=lambda r: r["created_at"])
    for r in rs:
        r["_age"] = max(1, (when(r["pushed_at"]) - when(r["created_at"])).days)
        r["_live"] = bool((r.get("homepage") or "").strip())
        r["_orbit"] = (now - when(r["pushed_at"])).days <= 14
    live = sum(r["_live"] for r in rs)
    burning = sum(r["_orbit"] and not r["_live"] for r in rs)
    parked = len(rs) - live - burning

    # the board lists the newest real projects, never coursework
    cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "projects.json"), encoding="utf-8"))
    skip = {n.lower() for n in cfg.get("exclude_more", [])}
    prefixes = tuple(p.lower() for p in cfg.get("exclude_prefix_more", []))
    featured = {f["repo"].lower() for f in cfg.get("featured", [])}
    board = [r for r in reversed(rs) if r["name"].lower() not in skip and not r["name"].lower().startswith(prefixes)
             and (r.get("description") or "").strip() and (r["name"].lower() in featured or r["_live"] or r["_age"] >= 7)][:ROWS]
    pad = board[0] if board else (rs[-1] if rs else None)

    rnd = random.Random(23)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="{escape(f"Launch log: a split-flap mission board of the {len(board)} newest of {len(rs)} projects started in the last 12 months, with a rocket lifting off for the newest. {live} are in orbit with live demos, {burning} are still burning.")}">',
         "<title>Launch log</title>",
         f"<desc>{_ctf_desc()}</desc>",  # CTF stage 2 lives here (hex, from ctf/desc.hex)
         t.defs('<style>'
                '.flap{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13.5px;text-anchor:middle}'
                '@keyframes pop{0%{opacity:0;transform:scale(0)}70%{opacity:1;transform:scale(1.8)}100%{opacity:1;transform:scale(1)}}'
                '.pop{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .4s ease-out forwards}'
                '@media (prefers-reduced-motion: reduce){.pop{animation:none;opacity:1}}</style>'
                f'<pattern id="flaps" width="{CW}" height="{CH}" patternUnits="userSpaceOnUse">'
                f'<rect x=".7" y=".5" width="{CW - 1.4}" height="{CH - 1}" rx="1.6" fill="#0a0d13" stroke="#1b2130" stroke-width=".6"/>'
                f'<line x1=".7" y1="{CH / 2}" x2="{CW - .7}" y2="{CH / 2}" stroke="#000" stroke-opacity=".85" stroke-width=".9"/></pattern>'
                f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t.CANVAS}"/><stop offset="1" stop-color="{t.SURFACE}"/></linearGradient>'
                f'<linearGradient id="flame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d5"/><stop offset=".35" stop-color="{t.A3}"/><stop offset="1" stop-color="{t.BEACON[0]}" stop-opacity="0"/></linearGradient>'
                f'<linearGradient id="hull" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfd6e4"/><stop offset=".45" stop-color="#f4f6fb"/><stop offset="1" stop-color="#8c96aa"/></linearGradient>'
                f'<radialGradient id="padglow" cx=".5" cy="1" r=".6"><stop offset="0" stop-color="{t.A3}" stop-opacity=".55"/><stop offset="1" stop-color="{t.A3}" stop-opacity="0"/></radialGradient>'
                '<clipPath id="frame"><rect width="830" height="420" rx="16"/></clipPath>'
                '<clipPath id="padclip"><rect x="572" y="66" width="240" height="292" rx="10"/></clipPath>'),
         '<g clip-path="url(#frame)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # ---------------------------------------------------------------- the board
    o.append(f'<rect x="20" y="66" width="540" height="292" rx="10" fill="#06080c" stroke="{t.HAIRLINE}"/>'
             f'<rect x="20" y="66" width="540" height="292" rx="10" fill="none" stroke="{t.A1}" stroke-opacity=".18" stroke-width="3"/>')
    for i in range(4):  # rivets
        x, y = (28, 532)[i % 2], (74, 350)[i // 2]
        o.append(f'<circle cx="{x}" cy="{y}" r="2" fill="{t.HAIRLINE}"/>')
    for ci, (name, w) in enumerate(COLS):
        o.append(f'<text x="{col_x(ci):.1f}" y="92" class="mono" font-size="9.5" letter-spacing="1.5" fill="{t.A3}">{name}</text>')
    o.append(f'<line x1="30" y1="97" x2="550" y2="97" stroke="{t.HAIRLINE}"/>')
    for ri in range(ROWS):
        y = BY + ri * ROWH
        for ci, (_, w) in enumerate(COLS):
            o.append(tiles(col_x(ci), y, w))
        if ri >= len(board):
            continue
        r = board[ri]
        status, scol = (("IN ORBIT", t.GREEN) if r["_live"] else ("BURNING", t.A3) if r["_orbit"] else ("PARKED", t.TEXT3))
        name = r["name"].rstrip("-_").replace("_", "-").upper()
        name = name if len(name) <= 16 else name[:15] + "."
        vals = [when(r["created_at"]).strftime("%d %b").upper(), name.ljust(16),
                STK.get(r.get("language") or "", "---").ljust(3), f'{min(r["_age"], 999)}D'.rjust(4), status.ljust(8)]
        cols = [t.TEXT2, t.TEXT, t.A1, t.TEXT2, scol]
        for ci, v in enumerate(vals):
            o.append(flip_field(col_x(ci), y + 14.6, v, .35 + ri * .18 + ci * .09, cols[ci], rnd, "700" if ci in (1, 4) else "600"))
        # status lamp
        lamp = f'<circle cx="{BX - 9}" cy="{y + CH / 2}" r="3.4" fill="{scol}"'
        if r["_orbit"] and not r["_live"]:
            lamp += '><animate attributeName="opacity" values="1;.25;1" dur="1.1s" repeatCount="indefinite"/></circle>'
        elif ri == 0:
            lamp += '><animate attributeName="r" values="3.4;5;3.4" dur="1.6s" repeatCount="indefinite"/></circle>'
        else:
            lamp += "/>"
        o.append(lamp)
        o.append(f'<rect x="{BX - 16}" y="{y - 2}" width="{col_x(len(COLS)) - BX + 14:.0f}" height="{CH + 4}" fill="transparent">'
                 f'<title>{escape(r["name"])}: launched {r["created_at"][:10]}, {r["_age"]} days of work, {status.lower()}</title></rect>')
    # a scan bar sweeping the board after each re-flip
    o.append(f'<rect x="22" y="98" width="536" height="2" fill="{t.A1}" opacity="0">'
             f'<animate attributeName="y" values="98;350;350" keyTimes="0;.14;1" dur="{CYCLE}s" begin="1.6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0;.5;0;0" keyTimes="0;.02;.14;1" dur="{CYCLE}s" begin="1.6s" repeatCount="indefinite"/></rect>')
    more = len(rs) - len(board)
    o.append(f'<text x="30" y="350" class="mono" font-size="9.5" fill="{t.TEXT3}">+ {more} more launches this year · board re-flips every {int(CYCLE)} s</text>')

    # ---------------------------------------------------------------- the pad
    o.append(f'<rect x="572" y="66" width="240" height="292" rx="10" fill="#070a10" stroke="{t.HAIRLINE}"/><g clip-path="url(#padclip)">')
    for _ in range(40):
        x, y = rnd.uniform(578, 806), rnd.uniform(72, 250)
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([.5, .8, 1])}" fill="{t.STAR_BG}" opacity=".5">'
                 f'<animate attributeName="opacity" values=".1;.8;.1" dur="{rnd.uniform(2, 5):.1f}s" begin="-{rnd.uniform(0, 4):.1f}s" repeatCount="indefinite"/></circle>')
    LC = 9.0  # launch cycle
    k = lambda v: f"{v / LC:.4f}"
    px, gy = 664, 330   # rocket centre x, ground y
    o.append(f'<ellipse cx="{px}" cy="{gy}" rx="120" ry="40" fill="url(#padglow)" opacity="0">'
             f'<animate attributeName="opacity" values="0;0;1;.6;0;0" keyTimes="0;{k(1.5)};{k(2)};{k(3.4)};{k(4.6)};1" dur="{LC}s" repeatCount="indefinite"/></ellipse>')
    o.append(f'<rect x="572" y="{gy}" width="240" height="30" fill="{t.SURFACE}"/><line x1="572" y1="{gy}" x2="812" y2="{gy}" stroke="{t.HAIRLINE}"/>'
             f'<rect x="{px - 34}" y="{gy - 6}" width="68" height="6" fill="{t.RAISED}" stroke="{t.HAIRLINE}"/>')
    # tower
    tx = 722
    o.append(f'<g stroke="{t.TEXT3}" stroke-width="1.2" fill="none"><path d="M{tx} {gy} V178 M{tx + 16} {gy} V178"/>')
    for y in range(gy, 178, -16):
        o.append(f'<path d="M{tx} {y} L{tx + 16} {y - 16} M{tx + 16} {y} L{tx} {y - 16} M{tx} {y} H{tx + 16}"/>')
    o.append(f'</g><rect x="{tx - 2}" y="172" width="20" height="6" fill="{t.TEXT3}"/>'
             f'<circle cx="{tx + 8}" cy="168" r="2.5" fill="{t.BEACON[0]}"><animate attributeName="opacity" values="1;.1;1" dur="1s" repeatCount="indefinite"/></circle>')
    # gantry arm swings away before liftoff
    o.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {tx} 226;0 {tx} 226;-58 {tx} 226;-58 {tx} 226;0 {tx} 226" '
             f'keyTimes="0;{k(.9)};{k(1.5)};{k(7.6)};1" dur="{LC}s" repeatCount="indefinite"/>'
             f'<rect x="{px + 12}" y="222" width="{tx - px - 12}" height="7" fill="{t.TEXT3}"/></g>')
    # smoke billows
    for i in range(9):
        sx = px + rnd.uniform(-10, 10)
        dx = rnd.choice([-1, 1]) * rnd.uniform(30, 70)
        b0 = 1.5 + i * .12
        o.append(f'<circle cx="{sx:.0f}" cy="{gy - 4}" r="6" fill="#aab3c5" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;.55;0;0" keyTimes="0;{k(b0)};{k(b0 + .2)};{k(b0 + 2.4)};1" dur="{LC}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="r" values="6;6;10;{rnd.uniform(24, 34):.0f};6" keyTimes="0;{k(b0)};{k(b0 + .2)};{k(b0 + 2.4)};1" dur="{LC}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cx" values="{sx:.0f};{sx:.0f};{sx:.0f};{sx + dx:.0f};{sx:.0f}" keyTimes="0;{k(b0)};{k(b0 + .2)};{k(b0 + 2.4)};1" dur="{LC}s" repeatCount="indefinite"/></circle>')
    # rocket: waits, lifts off accelerating, vanishes, rolls back onto the pad
    o.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -330;0 -330;0 0;0 0" '
             f'keyTimes="0;{k(1.8)};{k(4.6)};{k(7.4)};{k(7.41)};1" calcMode="spline" keySplines="0 0 1 1;.55 0 .9 .5;0 0 1 1;0 0 1 1;0 0 1 1" '
             f'dur="{LC}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{k(7.4)};{k(7.41)};{k(8)};1" dur="{LC}s" repeatCount="indefinite"/>'
             # flame
             f'<path d="M{px - 8} {gy - 8} Q{px} {gy + 40} {px + 8} {gy - 8} Z" fill="url(#flame)" opacity="0">'
             f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{k(1.45)};{k(1.6)};{k(4.6)};{k(4.65)};1" dur="{LC}s" repeatCount="indefinite"/>'
             f'<animate attributeName="d" values="M{px - 8} {gy - 8} Q{px} {gy + 40} {px + 8} {gy - 8} Z;M{px - 9} {gy - 8} Q{px} {gy + 62} {px + 9} {gy - 8} Z;M{px - 8} {gy - 8} Q{px} {gy + 40} {px + 8} {gy - 8} Z" dur=".18s" repeatCount="indefinite"/></path>'
             # body
             f'<path d="M{px - 13} {gy - 104} Q{px} {gy - 150} {px + 13} {gy - 104} V{gy - 14} H{px - 13} Z" fill="url(#hull)"/>'
             f'<path d="M{px - 13} {gy - 104} Q{px} {gy - 150} {px + 13} {gy - 104} Z" fill="{t.A1}"/>'
             f'<circle cx="{px}" cy="{gy - 92}" r="5" fill="{t.CANVAS}" stroke="{t.A2}" stroke-width="1.5"/>'
             f'<path d="M{px - 13} {gy - 40} L{px - 25} {gy - 10} H{px - 13} Z M{px + 13} {gy - 40} L{px + 25} {gy - 10} H{px + 13} Z" fill="{t.A2}"/>'
             f'<rect x="{px - 9}" y="{gy - 14}" width="18" height="6" fill="#59627a"/>'
             f'<rect x="{px - 13}" y="{gy - 66}" width="26" height="3" fill="{t.A3}"/></g>')
    # countdown readout
    steps = [("T-3", 0, .6), ("T-2", .6, 1.2), ("T-1", 1.2, 1.8), ("LIFTOFF", 1.8, 4.2)]
    for label, a, b in steps:
        col = t.A3 if label == "LIFTOFF" else t.TEXT
        o.append(f'<text x="{px}" y="112" class="mono" font-size="{22 if label == "LIFTOFF" else 26}" font-weight="700" fill="{col}" text-anchor="middle" opacity="0">{label}'
                 f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{k(a)};{k(b)}" calcMode="discrete" dur="{LC}s" repeatCount="indefinite"/></text>')
    o.append(f'<text x="{px}" y="112" class="mono" font-size="12" fill="{t.TEXT3}" text-anchor="middle" opacity="0">NEXT WINDOW…'
             f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{k(4.6)};{k(8.4)}" calcMode="discrete" dur="{LC}s" repeatCount="indefinite"/></text>')
    o.append("</g>")
    if pad:
        nm = pad["name"].rstrip("-_")
        nm = nm if len(nm) <= 22 else nm[:21] + "…"
        o.append(f'<text x="584" y="84" class="mono" font-size="9" letter-spacing="1.5" fill="{t.TEXT3}">ON THE PAD</text>'
                 f'<text x="584" y="140" font-size="13" font-weight="700" fill="{t.TEXT}">{escape(nm)}</text>'
                 f'<text x="584" y="154" class="mono" font-size="9.5" fill="{t.TEXT3}">launched {when(pad["created_at"]).strftime("%d %b").lstrip("0")} · {pad["_age"]}d of work</text>')

    # ---------------------------------------------------------------- the timeline
    x0, x1, ty = 38, 792, 386
    span = (now - start).total_seconds()
    tx_ = lambda d: x0 + (x1 - x0) * (d - start).total_seconds() / span
    o.append(f'<line x1="{x0}" y1="{ty}" x2="{x1}" y2="{ty}" stroke="{t.HAIRLINE}" stroke-width="2"/>')
    m = datetime(start.year, start.month, 1, tzinfo=timezone.utc)
    while m <= now:
        if m >= start:
            x = tx_(m)
            o.append(f'<line x1="{x:.1f}" y1="{ty - 4}" x2="{x:.1f}" y2="{ty + 4}" stroke="{t.TEXT3}"/>'
                     f'<text x="{x + 3:.1f}" y="{ty + 16}" class="mono" font-size="9" fill="{t.TEXT3}">{m.strftime("%b").upper()}</text>')
        m = datetime(m.year + (m.month == 12), m.month % 12 + 1, 1, tzinfo=timezone.utc)
    for i, r in enumerate(rs):
        x = tx_(when(r["created_at"]))
        col = t.GREEN if r["_live"] else t.A3 if r["_orbit"] else t.TEXT3
        hgt = 6 + min(16, r["_age"] / 6)
        o.append(f'<g class="pop" style="animation-delay:{.3 + 2.6 * i / max(1, len(rs) - 1):.2f}s"><title>{escape(r["name"])} · {r["created_at"][:10]}</title>'
                 f'<line x1="{x:.1f}" y1="{ty}" x2="{x:.1f}" y2="{ty - hgt:.1f}" stroke="{col}" stroke-width="1.6" stroke-opacity=".8"/>'
                 f'<circle cx="{x:.1f}" cy="{ty - hgt:.1f}" r="2.2" fill="{col}"/></g>')
    o.append(f'<circle cx="{x1}" cy="{ty}" r="4" fill="{t.A3}"/><circle cx="{x1}" cy="{ty}" r="4" fill="none" stroke="{t.A3}">'
             f'<animate attributeName="r" values="4;12;4" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0;1" dur="2s" repeatCount="indefinite"/></circle>'
             f'<text x="{x1}" y="{ty - 28}" class="mono" font-size="9" font-weight="700" fill="{t.A3}" text-anchor="end">TODAY</text>')

    # ---------------------------------------------------------------- header
    o.append(f'<rect x="0" y="0" width="{W}" height="54" fill="{t.CANVAS}" fill-opacity=".6"/>'
             f'<circle cx="28" cy="27" r="3.5" fill="{t.BEACON[0]}"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
             f'<text x="40" y="31" class="label" style="fill:{t.TEXT2}">LAUNCH LOG</text>'
             f'<text x="142" y="31" class="mono" font-size="10.5" fill="{t.TEXT3}">mission manifest · {len(rs)} launches in 12 months</text>')
    lx = W - 28
    for col, name, nval in ((t.TEXT3, "parked", parked), (t.A3, "burning", burning), (t.GREEN, "in orbit", live)):
        label = f"{nval} {name}"
        lx -= len(label) * 6.3 + 26
        o.append(f'<circle cx="{lx + 5}" cy="27" r="4" fill="{col}"/>'
                 f'<text x="{lx + 14}" y="31" class="mono" font-size="10.5" fill="{t.TEXT2}"><tspan fill="{col}" font-weight="700">{nval}</tspan> {name}</text>')
    o.append(f'<line x1="0" y1="54" x2="{W}" y2="54" stroke="{t.HAIRLINE}"/>')
    o += ["</g>", t.card_border(W, H, 16), "</svg>"]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("".join(o))
    print(f"wrote {OUT}: {len(rs)} launches ({len(board)} on the board), {live} live, {burning} burning")


if __name__ == "__main__":
    main()
