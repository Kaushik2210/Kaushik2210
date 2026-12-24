#!/usr/bin/env python3
"""assets/ctf.svg: the vault panel above the CTF.

A vault door with three combination rings, one per stage. On a 14 s loop a terminal types
the break-in: lock 1 spins and clicks open (its bolts slide back), lock 2 spins and jams,
lock 3 only rattles, the handle won't turn, and ACCESS DENIED is stamped across the door.
The flag behind the door stays redacted, its letters churning.
The solver count and first blood come from ctf/solvers.json, so the panel updates when
someone cracks it. Holds no part of stages 2-3 or the flag. No network. Pure SMIL.
Usage: ctf_panel.py [out]
"""
import json
import math
import os
import random
import sys
from xml.sax.saxutils import escape

import theme as t

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "ctf.svg")
W, H = 830, 356
RED, GOLD, OK = t.BEACON[0], t.A3, t.GREEN


def main():
    try:
        solvers = json.load(open(os.path.join(HERE, "..", "ctf", "solvers.json"), encoding="utf-8"))
    except (OSError, ValueError):
        solvers = []
    n = len(solvers)
    rnd = random.Random(1337)
    alt = (f"The vault: a terminal tries to crack a vault door with three combination locks. Lock 1 opens, lock 2 jams, lock 3 won't move, and the flag behind the door stays redacted. "
           f"{n} operator{'s have' if n != 1 else ' has'} cracked it so far.")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">',
         "<title>The vault</title>",
         t.defs(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
                '<radialGradient id="door" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#3b4352"/><stop offset=".6" stop-color="#222833"/><stop offset="1" stop-color="#151a22"/></radialGradient>'
                '<linearGradient id="steelc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6ebf2"/><stop offset=".5" stop-color="#7c8796"/><stop offset="1" stop-color="#c3cbd6"/></linearGradient>'
                '<pattern id="sgrid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#5af0c0" stroke-opacity=".08"/></pattern>'
                '<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".3"/></pattern>'),
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="{t.CANVAS}"/>']

    # background: faint hex noise drifting down
    for c in range(26):
        x = 12 + c * 32
        col = "".join(f'<tspan x="{x}" dy="14">{rnd.choice("0123456789abcdef")}{rnd.choice("0123456789abcdef")}</tspan>' for _ in range(40))
        dur = rnd.uniform(14, 30)
        o.append(f'<text class="mono" font-size="9" fill="{OK}" opacity=".07" y="-560">{col}'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;0 560" dur="{dur:.0f}s" begin="-{rnd.uniform(0, dur):.0f}s" repeatCount="indefinite"/></text>')

    # header
    o.append(f'<circle cx="30" cy="32" r="4" fill="{RED}"><animate attributeName="opacity" values="1;.15;1" dur="1s" repeatCount="indefinite"/></circle>'
             f'<text x="42" y="36" class="mono" font-size="11" font-weight="700" letter-spacing="2" fill="{t.TEXT}">VAULT · 3 LOCKS</text>'
             f'<text x="{W - 28}" y="36" class="mono" font-size="10" fill="{t.TEXT3}" text-anchor="end">stage 1 is public · stages 2-3 are yours to find · status: SEALED</text>'
             f'<line x1="28" y1="48" x2="{W - 28}" y2="48" stroke="{t.HAIRLINE}"/>')

    # ---------- left: the vault ----------
    C = 14.0
    kt = lambda *ts: ";".join(f"{x / C:.4f}" for x in ts)
    vx, vy = 190, 178
    o.append(f'<circle cx="{vx + 4}" cy="{vy + 6}" r="116" fill="#000" opacity=".45" filter="url(#glow)"/>'
             f'<circle cx="{vx}" cy="{vy}" r="114" fill="url(#door)" stroke="#5b6474" stroke-width="2"/>'
             f'<circle cx="{vx}" cy="{vy}" r="104" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="3"/>')
    # locking bolts round the rim; the first third slides back when lock 1 opens
    for k in range(12):
        ang = math.radians(k * 30 - 90)
        bx, by = vx + 109 * math.cos(ang), vy + 109 * math.sin(ang)
        dx, dy = -9 * math.cos(ang), -9 * math.sin(ang)
        mv = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{dx:.1f} {dy:.1f};{dx:.1f} {dy:.1f};0 0" keyTimes="{kt(0, 4.0, 4.4, 13.4, 14)}" dur="{C}s" repeatCount="indefinite"/>'
              if k < 4 else "")
        o.append(f'<g><rect x="{bx - 5:.1f}" y="{by - 5:.1f}" width="10" height="10" rx="2" fill="url(#steelc)" stroke="#2a2f38" transform="rotate({k * 30} {bx:.1f} {by:.1f})"/>{mv}</g>')

    def ring(r, w, col_end, spin, flash, label):
        ticks = "".join(f'<line x1="{vx}" y1="{vy - r - w / 2 + 2}" x2="{vx}" y2="{vy - r - w / 2 + (7 if q % 5 == 0 else 4)}" stroke="#c9d1d9" stroke-opacity=".6" '
                        f'transform="rotate({q * 6} {vx} {vy})"/>' for q in range(60))
        nums = "".join(f'<text x="{vx}" y="{vy - r + 3.5}" class="mono" font-size="7" fill="#c9d1d9" fill-opacity=".7" text-anchor="middle" transform="rotate({q * 36} {vx} {vy})">{q * 10:02d}</text>' for q in range(10))
        vals, keys = spin
        return (f'<g><animateTransform attributeName="transform" type="rotate" values="{vals}" keyTimes="{keys}" dur="{C}s" repeatCount="indefinite"/>'
                f'<circle cx="{vx}" cy="{vy}" r="{r}" fill="none" stroke="#1b212b" stroke-width="{w}"/>'
                f'<circle cx="{vx}" cy="{vy}" r="{r}" fill="none" stroke="{t.TEXT3}" stroke-opacity=".5" stroke-width="{w}">'
                f'<animate attributeName="stroke" values="{t.TEXT3};{t.TEXT3};{col_end};{col_end};{t.TEXT3}" keyTimes="{flash}" dur="{C}s" calcMode="discrete" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values=".35;.35;.9;.9;.35" keyTimes="{flash}" dur="{C}s" calcMode="discrete" repeatCount="indefinite"/></circle>'
                f'{ticks}{nums}</g>')
    # lock 1 spins and settles open; lock 2 spins, then jams; lock 3 only rattles
    o.append(ring(90, 16, OK, (f"0 {vx} {vy};0 {vx} {vy};-320 {vx} {vy};-276 {vx} {vy};-288 {vx} {vy};-288 {vx} {vy};0 {vx} {vy}", kt(0, 2.6, 3.5, 3.85, 4.0, 13.4, 14)), kt(0, 4.0, 4.0, 13.4, 14), "1"))
    o.append(ring(66, 14, GOLD, (f"0 {vx} {vy};0 {vx} {vy};250 {vx} {vy};236 {vx} {vy};244 {vx} {vy};238 {vx} {vy};242 {vx} {vy};242 {vx} {vy};0 {vx} {vy}", kt(0, 5.8, 7.0, 7.2, 7.35, 7.5, 7.65, 13.4, 14)), kt(0, 7.6, 7.6, 13.4, 14), "2"))
    o.append(ring(44, 12, RED, (f"0 {vx} {vy};0 {vx} {vy};-8 {vx} {vy};7 {vx} {vy};-6 {vx} {vy};5 {vx} {vy};0 {vx} {vy};0 {vx} {vy}", kt(0, 9.2, 9.5, 9.8, 10.1, 10.4, 10.6, 14)), kt(0, 10.6, 10.6, 13.4, 14), "3"))
    # the indicator notch and the handle wheel that tries, and fails, to turn
    o.append(f'<path d="M{vx - 6} {vy - 112} L{vx + 6} {vy - 112} L{vx} {vy - 100} z" fill="{GOLD}"/>')
    spokes = "".join(f'<line x1="{vx}" y1="{vy}" x2="{vx}" y2="{vy - 30}" stroke="url(#steelc)" stroke-width="5" stroke-linecap="round" transform="rotate({q * 60} {vx} {vy})"/>'
                     f'<circle cx="{vx}" cy="{vy - 30}" r="4.5" fill="url(#steelc)" transform="rotate({q * 60} {vx} {vy})"/>' for q in range(6))
    o.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {vx} {vy};0 {vx} {vy};16 {vx} {vy};11 {vx} {vy};16 {vx} {vy};0 {vx} {vy};0 {vx} {vy}" keyTimes="{kt(0, 11.0, 11.3, 11.45, 11.6, 11.9, 14)}" dur="{C}s" repeatCount="indefinite"/>'
             f'{spokes}<circle cx="{vx}" cy="{vy}" r="12" fill="#1b212b" stroke="url(#steelc)" stroke-width="3"/>'
             f'<path d="M{vx} {vy - 5} a3 3 0 1 1 .01 0 M{vx - 2} {vy - 1} h4 l1.4 6 h-6.8 z" fill="{GOLD}"/></g>')
    # status lamps under the door
    for i, (lab, col, on) in enumerate((("L1", OK, 4.0), ("L2", GOLD, 7.6), ("L3", RED, 10.6))):
        lx = vx - 50 + i * 50
        o.append(f'<circle cx="{lx}" cy="{vy + 132}" r="5" fill="{col}" opacity=".18"><animate attributeName="opacity" values=".18;.18;1;1;.18" keyTimes="{kt(0, on, on, 13.4, 14)}" dur="{C}s" calcMode="discrete" repeatCount="indefinite"/></circle>'
                 f'<text x="{lx + 9}" y="{vy + 135.5}" class="mono" font-size="9" fill="{t.TEXT3}">{lab}</text>')
    # ACCESS DENIED stamp
    o.append(f'<g opacity="0" transform="rotate(-10 {vx} {vy})"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt(0, 11.9, 12.0, 13.2, 13.3, 14)}" dur="{C}s" repeatCount="indefinite"/>'
             f'<rect x="{vx - 92}" y="{vy - 19}" width="184" height="38" rx="6" fill="{t.CANVAS}" fill-opacity=".88" stroke="{RED}" stroke-width="2.5"/>'
             f'<text x="{vx}" y="{vy + 7}" class="mono" font-size="18" font-weight="800" letter-spacing="3" fill="{RED}" text-anchor="middle">ACCESS DENIED</text></g>')

    # ---------- right: the break-in, typed out ----------
    px, py, pw = 340, 62, 462
    o.append(f'<rect x="{px}" y="{py}" width="{pw}" height="176" rx="10" fill="#05090e" stroke="{t.HAIRLINE}"/>'
             f'<rect x="{px}" y="{py}" width="{pw}" height="22" rx="10" fill="{t.SURFACE}"/><rect x="{px}" y="{py + 12}" width="{pw}" height="10" fill="{t.SURFACE}"/>'
             f'<circle cx="{px + 14}" cy="{py + 11}" r="3.5" fill="{RED}"/><circle cx="{px + 26}" cy="{py + 11}" r="3.5" fill="{GOLD}"/><circle cx="{px + 38}" cy="{py + 11}" r="3.5" fill="{OK}"/>'
             f'<text x="{px + pw / 2}" y="{py + 15}" class="mono" font-size="9.5" fill="{t.TEXT3}" text-anchor="middle">operator@vault: ~</text>')
    lines = [("$ nc vault.kaushik2210 1337", 0.3, 0.9, t.TEXT),
             ("[+] connected · 3 locks on the door", 1.4, 0, t.TEXT2),
             ("$ ./crack --lock 1 --with base64", 2.0, 1.0, t.TEXT),
             ("[✓] lock 1 open · a clue falls out", 4.0, 0, OK),
             ("$ ./crack --lock 2 --with ???", 4.8, 1.0, t.TEXT),
             ("[✗] lock 2 holds · read the clue again", 7.6, 0, GOLD),
             ("$ ./crack --lock 3", 8.4, 0.8, t.TEXT),
             ("[✗] lock 3 won't move until lock 2 does", 10.6, 0, RED)]
    cw = 6.6
    for i, (txt, st, d, col) in enumerate(lines):
        y = py + 40 + i * 16
        full = len(txt) * cw + 2
        if d:
            steps = len(txt)
            vals = ";".join(["0"] + [f"{full * q / steps:.1f}" for q in range(steps + 1)] + [f"{full:.1f}", "0"])
            keys = ";".join(["0"] + [f"{(st + d * q / steps) / C:.4f}" for q in range(steps + 1)] + [f"{13.4 / C:.4f}", "1"])
        else:
            vals, keys = f"0;0;{full:.1f};{full:.1f};0", kt(0, st, st, 13.4, 14)
        o.append(f'<clipPath id="tl{i}"><rect x="{px + 12}" y="{y - 11}" height="15" width="0"><animate attributeName="width" values="{vals}" keyTimes="{keys}" dur="{C}s" calcMode="discrete" repeatCount="indefinite"/></rect></clipPath>'
                 f'<text x="{px + 14}" y="{y}" class="mono" font-size="11" fill="{col}" clip-path="url(#tl{i})">{escape(txt)}</text>')
    o.append(f'<rect x="{px + 14}" y="{py + 40 + 8 * 16 - 10}" width="7" height="12" fill="{OK}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>'
             f'<text x="{px + 26}" y="{py + 40 + 8 * 16}" class="mono" font-size="11" fill="{t.TEXT3}">your turn</text>')

    # the flag: shape known, contents churning
    fy = py + 214
    o.append(f'<text x="{px}" y="{fy - 16}" class="mono" font-size="9.5" letter-spacing="1.5" fill="{t.TEXT3}">BEHIND THE DOOR</text>'
             f'<rect x="{px}" y="{fy - 8}" width="{pw}" height="38" rx="8" fill="{t.SURFACE}" stroke="{GOLD}" stroke-opacity=".5"/>'
             f'<text x="{px + 14}" y="{fy + 17}" class="mono" font-size="16" font-weight="700" fill="{GOLD}">KAUSHIK{{</text>')
    glyph = "ABCDEFGHIJKLMNOPQRSTUVWXYZ_0123456789#$%&"
    for j in range(14):
        cx = px + 104 + j * 15
        for k in range(4):
            o.append(f'<text x="{cx}" y="{fy + 17}" class="mono" font-size="16" font-weight="700" fill="{t.TEXT2}" opacity="0">{escape(rnd.choice(glyph))}'
                     f'<animate attributeName="opacity" values="{";".join("1" if q == k else "0" for q in range(4))}" calcMode="discrete" dur="{.4 + j % 3 * .1:.1f}s" repeatCount="indefinite"/></text>')
    o.append(f'<text x="{px + 104 + 14 * 15}" y="{fy + 17}" class="mono" font-size="16" font-weight="700" fill="{GOLD}">}}</text>'
             f'<text x="{px + pw - 14}" y="{fy + 16}" class="mono" font-size="9.5" fill="{t.TEXT3}" text-anchor="end">redacted · 3 locks</text>')

    # footer: the scoreboard
    first = solvers[0] if solvers else None
    score = (f"{n} operator{'s' if n != 1 else ''} cracked it" + (f" · first blood @{first['login']} ({first['date']})" if first else " · first blood is still up for grabs"))
    o.append(f'<line x1="28" y1="{H - 34}" x2="{W - 28}" y2="{H - 34}" stroke="{t.HAIRLINE}"/>'
             f'<text x="28" y="{H - 14}" class="mono" font-size="10.5" fill="{t.TEXT2}"><tspan fill="{GOLD}">◆</tspan> {escape(score)}</text>'
             f'<text x="{W - 28}" y="{H - 14}" class="mono" font-size="10.5" font-weight="700" fill="{OK}" text-anchor="end">YOUR MOVE ▶'
             f'<animate attributeName="opacity" values="1;.35;1" dur="1.4s" repeatCount="indefinite"/></text>')
    o += ["</g>", t.card_border(W, H), "</svg>"]
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("".join(o))
    print(f"wrote {OUT}: {n} solvers")


if __name__ == "__main__":
    main()
