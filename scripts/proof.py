#!/usr/bin/env python3
"""assets/proof.svg: the proof strip, drawn as a retro game screen.

Top, a HUD with the real numbers:
  1UP · LV       years on GitHub is my level; the XP bar fills to the next birthday of the account
  SCORE          commits in the last 12 months, rolling up like an arcade counter
  COINS          live sites (deployed and running)
  ITEMS          public repositories
  COMBO          best streak, in days
Below, a playfield: a little pixel coder runs through a scrolling Bangalore skyline, jumping
</> blocks (one colour per language I use) and collecting coins. All counts come from the GitHub API. Pure SMIL.
"""
import random
import sys
from datetime import datetime, timezone
from xml.sax.saxutils import escape

import common
import theme as t

USER = sys.argv[1] if len(sys.argv) > 1 else "Kaushik2210"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/proof.svg"
W, H = 830, 196
HUD = 66                     # HUD height
GY = 170                     # ground line
DH, DW = 30, 17              # odometer digit cell
RX = 170                     # where the runner stands
L = 830                      # length of one world segment
P = 9.0                      # seconds to scroll one segment
V = L / P
JUMP = .62                   # seconds in the air
PX = 3                       # pixel size of the sprite


def odometer(text, x0, y, delay, col, size=26):
    o = []
    for i, ch in enumerate(text):
        x = x0 + i * DW
        if not ch.isdigit():
            o.append(f'<text x="{x + DW / 2:.1f}" y="{y}" class="px" font-size="{size}" fill="{col}" text-anchor="middle">{escape(ch)}</text>')
            continue
        laps = 10 + int(ch)
        strip = "".join(f'<text x="{x + DW / 2:.1f}" y="{y + k * DH}" class="px" font-size="{size}" fill="{col}" text-anchor="middle">{k % 10}</text>'
                        for k in range(laps + 1))
        cid = f"od{int(x0)}_{i}"
        o.append(f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y - DH + 6}" width="{DW}" height="{DH}"/></clipPath>'
                 f'<g clip-path="url(#{cid})"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 {-laps * DH}" '
                 f'dur="{1.3 + i * .18:.2f}s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".25 .1 .1 1"/>{strip}</g></g>')
    return "".join(o)


def sprite(rows, colors, x, y):
    """Pixel art from strings: each char is a colour key, '.' is empty."""
    o = []
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                o.append(f'<rect x="{x + i * PX}" y="{y + j * PX}" width="{PX}" height="{PX}" fill="{colors[c]}"/>')
    return "".join(o)


# an original little coder: hoodie, visor, laptop-bag strap
HEAD = ["..hhhh..",
        ".hhhhhh.",
        ".hvvvvh.",
        ".hssssh.",
        "..ssss..",
        ".bbbbbb.",
        "bbbybbbb",
        "bbbybbbb",
        ".bbbbbb."]
LEGS_A = [".l....l.", "l......l"]
LEGS_B = ["..l..l..", "..l..l.."]


def coin(x, y, extra=""):
    return (f'<g transform="translate({x:.1f} {y:.1f})"{extra}><ellipse rx="6" ry="7" fill="{t.AMBER}">'
            '<animate attributeName="rx" values="6;1;6" dur="1s" repeatCount="indefinite"/></ellipse>'
            f'<ellipse rx="3" ry="4" fill="none" stroke="#a8721a" stroke-width="1.2">'
            '<animate attributeName="rx" values="3;.5;3" dur="1s" repeatCount="indefinite"/></ellipse></g>')


def main():
    u = common.user_graph(USER)
    rp = common.repos(USER)
    ds = common.days(u)
    cc = u["contributionsCollection"]
    _, longest = common.streaks(ds)
    live = sum(1 for r in rp if (r.get("homepage") or "").strip())
    created = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    years = (datetime.now(timezone.utc) - created).days / 365.25
    level, xp = int(years), years - int(years)
    commits = cc["totalCommitContributions"]
    langs = [l for l, _ in sorted(((l, sum(1 for r in rp if r.get("language") == l)) for l in {r.get("language") for r in rp if r.get("language")}),
                                  key=lambda p: -p[1])][:6] or ["Python"]
    rnd = random.Random(9)

    alt = (f"Proof strip as a game screen: level {level} ({years:.1f} years on GitHub), score {commits:,} commits in the last 12 months, "
           f"{live} coins for live sites, {len(rp)} items for repositories, best combo {longest} days in a row. "
           "A pixel coder runs through a scrolling skyline, jumping code blocks and collecting coins.")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">',
         f"<title>{escape(USER)}: proof</title>",
         t.defs(f'<style>.px{{font-family:{t.MONO};font-weight:800;letter-spacing:1px}}'
                '.lb{font-family:' + t.MONO + ';font-size:9.5px;font-weight:700;letter-spacing:1.6px}'
                '@keyframes pop{0%{opacity:0;transform:scale(.2)}70%{opacity:1;transform:scale(1.25)}100%{opacity:1;transform:scale(1)}}'
                '.pop{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .45s ease-out forwards}'
                '@media (prefers-reduced-motion: reduce){.pop{animation:none;opacity:1}}</style>'
                f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
                f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1022"/><stop offset="1" stop-color="#1a1440"/></linearGradient>'
                f'<linearGradient id="xp" x1="0" x2="1"><stop offset="0" stop-color="{t.A1}"/><stop offset="1" stop-color="{t.A2}"/></linearGradient>'
                f'<pattern id="brick" width="24" height="12" patternUnits="userSpaceOnUse"><rect width="24" height="12" fill="#3a2a5c"/>'
                f'<path d="M0 .5H24M0 6.5H24M12 0V6M0 6V12M24 6V12" stroke="#1d1433" stroke-width="1.2"/></pattern>'
                '<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern>'),
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # ---------------------------------------------------------------- playfield
    for _ in range(45):
        x, y = rnd.uniform(0, W), rnd.uniform(HUD + 6, GY - 60)
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="2" height="2" fill="{t.STAR_BG}" opacity=".5">'
                 f'<animate attributeName="opacity" values=".1;.8;.1" dur="{rnd.uniform(1.5, 4):.1f}s" begin="-{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/></rect>')
    o.append(f'<circle cx="760" cy="84" r="10" fill="#f5e6b8" opacity=".85"/><circle cx="765" cy="81" r="9" fill="#0f1128"/>')

    def layer(seed, speed, base, hmin, hmax, fill, win):
        r2 = random.Random(seed)
        bld, x = [], 0
        while x < L:
            w = r2.choice([24, 30, 36, 42])
            h = r2.uniform(hmin, hmax)
            bld.append((x, w, h))
            x += w + r2.choice([0, 3, 6])
        def one(off):
            s = []
            for bx, w, h in bld:
                s.append(f'<rect x="{bx + off}" y="{base - h:.0f}" width="{w}" height="{h:.0f}" fill="{fill}"/>')
                if win:
                    for wy in range(int(base - h + 6), base - 6, 9):
                        for wx in range(bx + 5, bx + w - 4, 8):
                            if r2.random() < .3:
                                s.append(f'<rect x="{wx + off}" y="{wy}" width="3" height="3" fill="{t.AMBER}" opacity="{r2.uniform(.4, .9):.2f}"/>')
            return "".join(s)
        return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{-L} 0" dur="{P * speed:.1f}s" repeatCount="indefinite"/>'
                + one(0) + one(L) + "</g>")
    o.append(layer(3, 3, GY, 30, 70, "#161130", False))
    o.append(layer(4, 1.8, GY, 18, 50, "#221a45", True))

    # the world: ground, code blocks, coins
    blocks = [130 + k * (L / 5) + rnd.uniform(-20, 20) for k in range(5)]
    hits = [(bx - RX) / V for bx in blocks]                  # when each block reaches the runner
    world = []

    def segment(off, first):
        s = [f'<rect x="{off}" y="{GY}" width="{L}" height="{H - GY}" fill="url(#brick)"/>'
             f'<rect x="{off}" y="{GY}" width="{L}" height="3" fill="{t.A2}" opacity=".7"/>']
        for k, bx in enumerate(blocks):
            col = t.lang_color(langs[k % len(langs)])
            s.append(f'<g transform="translate({bx + off:.1f} {GY - 18})"><rect width="18" height="18" rx="2" fill="#0d0a1c" stroke="{col}" stroke-width="2"/>'
                     f'<text x="9" y="12.5" class="px" font-size="8" fill="{col}" text-anchor="middle">&lt;/&gt;</text></g>')
            cx, cy = bx + off + 9, GY - 60
            if first:  # collected as the runner passes; reappears when the world wraps
                tk = hits[k] / P
                s.append(f'<g>{coin(cx, cy)}<animate attributeName="opacity" values="1;0" keyTimes="0;{tk:.4f}" calcMode="discrete" dur="{P}s" repeatCount="indefinite"/></g>')
            else:
                s.append(coin(cx, cy))
        return "".join(s)
    world.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{-L} 0" dur="{P}s" repeatCount="indefinite"/>'
                 + segment(0, True) + segment(L, False) + "</g>")
    o += world

    # "+1" pops over the runner as each coin is grabbed
    for k, h in enumerate(hits):
        a = h / P
        b = min(.999, a + .5 / P)
        o.append(f'<text x="{RX + 12}" y="{GY - 74}" class="px" font-size="11" fill="{t.AMBER}" opacity="0">+1 LIVE'
                 f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{a:.4f};{a + .005:.4f};{b:.4f};1" dur="{P}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{GY - 74};{GY - 74};{GY - 92};{GY - 92}" keyTimes="0;{a:.4f};{b:.4f};1" dur="{P}s" repeatCount="indefinite"/></text>')

    # the runner: jumps over every block, legs cycle while on the ground
    kt, kv = ["0"], ["0 0"]
    for h in hits:
        up, top, dn = (h - JUMP / 2) / P, h / P, (h + JUMP / 2) / P
        kt += [f"{up:.4f}", f"{top:.4f}", f"{dn:.4f}"]
        kv += ["0 0", "0 -52", "0 0"]
    kt.append("1")
    kv.append("0 0")
    colors = {"h": t.A2, "v": t.A1, "s": "#f1c9a5", "b": "#4b3a8c", "y": t.AMBER, "l": "#e9e5ff"}
    body = sprite(HEAD, colors, 0, 0)
    ly = len(HEAD) * PX
    legs = (f'<g>{sprite(LEGS_A, colors, 0, ly)}<animate attributeName="opacity" values="1;0" dur=".24s" calcMode="discrete" repeatCount="indefinite"/></g>'
            f'<g opacity="0">{sprite(LEGS_B, colors, 0, ly)}<animate attributeName="opacity" values="0;1" dur=".24s" calcMode="discrete" repeatCount="indefinite"/></g>')
    sh = (len(HEAD) + 2) * PX
    o.append(f'<ellipse cx="{RX + 12}" cy="{GY + 1}" rx="10" ry="2.5" fill="#000" opacity=".35"/>'
             f'<g transform="translate({RX} {GY - sh})"><g><animateTransform attributeName="transform" type="translate" values="{";".join(kv)}" '
             f'keyTimes="{";".join(kt)}" dur="{P}s" repeatCount="indefinite"/>{body}{legs}</g></g>')

    # ---------------------------------------------------------------- HUD
    o.append(f'<rect width="{W}" height="{HUD}" fill="#07060f" opacity=".92"/><line x1="0" y1="{HUD}" x2="{W}" y2="{HUD}" stroke="{t.A2}" stroke-opacity=".5"/>')
    # 1UP / level / XP
    o.append(f'<text x="22" y="24" class="px" font-size="13" fill="{t.BEACON[0]}">1UP<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></text>'
             f'<text x="60" y="24" class="px" font-size="13" fill="{t.TEXT}">KAUSHIK</text>'
             f'<rect x="22" y="33" width="38" height="17" rx="3" fill="{t.A1}"/><text x="41" y="46" class="px" font-size="11" fill="#07060f" text-anchor="middle">LV{level}</text>'
             f'<rect x="66" y="37" width="140" height="9" rx="2" fill="#1b1830" stroke="{t.HAIRLINE}"/>'
             f'<rect x="67" y="38" width="0" height="7" rx="1.5" fill="url(#xp)"><animate attributeName="width" values="0;{138 * xp:.1f}" dur="1.6s" begin=".4s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".25 .1 .1 1"/></rect>'
             f'<text x="22" y="61" class="lb" fill="{t.TEXT3}">{years:.1f} YRS ON GITHUB · XP {xp * 100:.0f}% TO LV{level + 1}</text>')
    # score
    score = f"{commits:07d}"
    sx = 300
    o.append(f'<text x="{sx}" y="18" class="lb" fill="{t.A3}">SCORE · COMMITS, LAST 12 MONTHS</text>')
    o.append(odometer(score, sx - 2, 48, .3, t.TEXT))
    # counters: coins, items, combo
    def counter(x, icon, val, label, col, delay):
        top, sub = label.split(" · ")
        return (f'{icon}<text x="{x + 22}" y="36" class="px" font-size="18" fill="{t.TEXT}">×<tspan class="pop" style="animation-delay:{delay}s" fill="{t.TEXT}">{val}</tspan></text>'
                f'<text x="{x}" y="50" class="lb" fill="{col}">{top}</text>'
                f'<text x="{x}" y="61" class="lb" fill="{t.TEXT3}" style="letter-spacing:.6px">{sub}</text>')
    cx0 = 556
    o.append(counter(cx0, coin(cx0 + 8, 30), live, "COINS · live sites", t.AMBER, 1.2))
    chest = (f'<g transform="translate({cx0 + 92} 21)"><rect width="16" height="14" rx="2" fill="#8a5a2b"/><rect width="16" height="5" rx="2" fill="#a96f36"/>'
             f'<rect x="6.5" y="4" width="3" height="4" fill="{t.AMBER}"/></g>')
    o.append(counter(cx0 + 92, chest, len(rp), "ITEMS · repos", t.A1, 1.4))
    flame = (f'<g transform="translate({cx0 + 186} 20)"><path d="M8 0 C12 6 16 9 14 14 C12 18 4 18 2 14 C0 9 5 7 8 0Z" fill="{t.BEACON[0]}">'
             '<animate attributeName="opacity" values="1;.6;1" dur=".5s" repeatCount="indefinite"/></path>'
             f'<path d="M8 6 C10 9 12 11 11 14 C10 16 6 16 5 14 C4 11 6 10 8 6Z" fill="{t.AMBER}"/></g>')
    o.append(counter(cx0 + 186, flame, longest, "COMBO · best streak", t.BEACON[0], 1.6))

    # CRT scanlines and an insert-coin blink
    o.append(f'<rect width="{W}" height="{H}" fill="url(#scan)"/>')
    o.append(f'<text x="{W - 20}" y="{H - 8}" class="lb" fill="{t.TEXT}" text-anchor="end" opacity=".7">PRESS ★ TO FOLLOW'
             '<animate attributeName="opacity" values=".7;.7;0;0" keyTimes="0;.6;.6;1" dur="1.4s" repeatCount="indefinite"/></text>')
    o.append("</g>")
    o.append(t.card_border(W, H))
    o.append("</svg>")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print(f"wrote {OUT}: LV{level}, score {commits}, {live} coins, {len(rp)} items, combo {longest}")


if __name__ == "__main__":
    main()
