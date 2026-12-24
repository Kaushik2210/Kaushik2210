#!/usr/bin/env python3
"""assets/div-*.svg: the section dividers, drawn as metro stations on the header's purple line.

Each divider is a station: a name board whose amber LED display flickers the section title on,
the section's own animated emblem, and a line map of all six stations with YOU ARE HERE on this
one. Below, a three-car purple-line train pulls into the platform, opens its doors and leaves,
each station on its own timing. Pure SMIL + CSS, no JavaScript.
"""
import sys
from xml.sax.saxutils import escape

import theme as t

USER = sys.argv[1] if len(sys.argv) > 1 else "Kaushik2210"
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "assets"
W, H = 830, 56
NAME = "Kaushik"
ROLES = ["Full-stack developer.", "Security tinkerer.", "I build things, then I break them."]

DIVIDERS = [  # (file, number, label, act, emblem)
    ("div-pillars", "01", "What I build", "WORK", "pillars"),
    ("div-builds", "02", "Mission select: every project, in action", "WORK", "ship"),
    ("div-dossier", "03", "Operator dossier", "ACTIVITY", "scan"),
    ("div-launch", "04", "Launch log", "ACTIVITY", "rocket"),
    ("div-badge", "05", "My badge", "INTERACTIVE", "badge"),
    ("div-ctf", "06", "The vault", "INTERACTIVE", "lock"),
]
ACT_COL = {"WORK": t.A1, "ACTIVITY": t.A2, "INTERACTIVE": t.A3}


def emblem(kind, col, cx, cy):
    """A tiny looping animation that says what the section is."""
    if kind == "pillars":
        return "".join(f'<rect x="{cx - 11 + i * 8}" y="{cy + 10}" width="5" height="0" rx="1" fill="{col}">'
                       f'<animate attributeName="height" values="0;{10 + i * 5};{10 + i * 5};0" keyTimes="0;.3;.85;1" dur="3s" begin="{i * .2}s" repeatCount="indefinite"/>'
                       f'<animate attributeName="y" values="{cy + 10};{cy - i * 5};{cy - i * 5};{cy + 10}" keyTimes="0;.3;.85;1" dur="3s" begin="{i * .2}s" repeatCount="indefinite"/></rect>'
                       for i in range(3))
    if kind == "ship":
        return (f'<g><animateTransform attributeName="transform" type="translate" values="0 2;0 -2;0 2" dur="1.6s" repeatCount="indefinite"/>'
                f'<path d="M{cx + 9} {cy} L{cx - 7} {cy - 7} L{cx - 3} {cy} L{cx - 7} {cy + 7} Z" fill="{t.TEXT}" stroke="{col}" stroke-width="1"/>'
                f'<path d="M{cx - 5} {cy - 2} L{cx - 13} {cy} L{cx - 5} {cy + 2} Z" fill="{t.A3}"><animate attributeName="opacity" values="1;.3;1" dur=".2s" repeatCount="indefinite"/></path></g>'
                + "".join(f'<line x1="{cx + 14}" y1="{cy - 8 + i * 8}" x2="{cx + 18}" y2="{cy - 8 + i * 8}" stroke="{col}" stroke-opacity=".6">'
                          f'<animateTransform attributeName="transform" type="translate" values="0 0;-34 0" dur=".9s" begin="{i * .3}s" repeatCount="indefinite"/></line>' for i in range(3)))
    if kind == "scan":
        rings = "".join(f'<path d="M{cx - r} {cy + 4} a{r} {r + 2} 0 0 1 {2 * r} 0" fill="none" stroke="{col}" stroke-opacity=".7" stroke-width="1.3"/>' for r in (3, 6, 9, 12))
        return (rings + f'<rect x="{cx - 14}" y="{cy - 12}" width="28" height="2" fill="{t.GREEN}" opacity=".9">'
                f'<animate attributeName="y" values="{cy - 12};{cy + 12};{cy - 12}" dur="2s" repeatCount="indefinite"/></rect>')
    if kind == "rocket":
        return (f'<g><animateTransform attributeName="transform" type="translate" values="0 6;0 -3;0 6" dur="2.4s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".4 0 .6 1;.4 0 .6 1"/>'
                f'<path d="M{cx} {cy - 13} C{cx + 6} {cy - 7} {cx + 5} {cy + 3} {cx + 4} {cy + 6} H{cx - 4} C{cx - 5} {cy + 3} {cx - 6} {cy - 7} {cx} {cy - 13} Z" fill="{t.TEXT}"/>'
                f'<circle cx="{cx}" cy="{cy - 4}" r="2" fill="{col}"/>'
                f'<path d="M{cx - 3} {cy + 7} L{cx} {cy + 14} L{cx + 3} {cy + 7} Z" fill="{t.BEACON[0]}"><animate attributeName="opacity" values="1;.4;1" dur=".25s" repeatCount="indefinite"/></path></g>')
    if kind == "badge":
        return (f'<g><animateTransform attributeName="transform" type="rotate" values="-10 {cx} {cy - 14};10 {cx} {cy - 14};-10 {cx} {cy - 14}" dur="2.6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
                f'<line x1="{cx}" y1="{cy - 14}" x2="{cx}" y2="{cy - 8}" stroke="{col}" stroke-width="1.5"/>'
                f'<rect x="{cx - 8}" y="{cy - 8}" width="16" height="20" rx="3" fill="{t.RAISED}" stroke="{col}" stroke-width="1.4"/>'
                f'<circle cx="{cx}" cy="{cy - 1}" r="3.2" fill="{col}"/><rect x="{cx - 5}" y="{cy + 5}" width="10" height="2" rx="1" fill="{t.TEXT3}"/></g>')
    # lock: a padlock whose shackle pops open, then snaps shut
    return (f'<path d="M{cx - 5} {cy - 1} v-4 a5 5 0 0 1 10 0 v4" fill="none" stroke="{col}" stroke-width="2">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -4;0 -4;0 0" keyTimes="0;.5;.58;.85;1" dur="3s" repeatCount="indefinite"/></path>'
            f'<rect x="{cx - 8}" y="{cy - 1}" width="16" height="12" rx="2.5" fill="{col}"/>'
            f'<circle cx="{cx}" cy="{cy + 5}" r="1.8" fill="{t.CANVAS}"/>')


def train(idx, col):
    """A three-car purple-line train that pulls in, opens its doors, and leaves."""
    cyc, off = 10.0, -(idx * 1.7)
    cars = []
    for c in range(3):
        x0 = c * 124
        win = "".join(f'<rect x="{x0 + 12 + w * 18}" y="53" width="12" height="6" rx="1.5" fill="#ffe9b0" opacity=".85"/>' for w in range(6) if w not in (2,))
        doors = "".join(
            f'<rect x="{x0 + dx}" y="52" width="10" height="14" rx="1" fill="#2a1747" stroke="#c9b6ff" stroke-opacity=".5">'
            f'<animate attributeName="fill" values="#2a1747;#2a1747;#ffd98a;#ffd98a;#2a1747;#2a1747" keyTimes="0;.32;.34;.52;.54;1" dur="{cyc}s" begin="{off}s" repeatCount="indefinite"/></rect>'
            for dx in (46, 82))
        nose = (f'<path d="M{x0 + 118} 50 h4 q8 0 8 8 v8 h-12 z" fill="#5a2f91"/><circle cx="{x0 + 126}" cy="62" r="1.8" fill="#fff6d0"/>' if c == 2 else "")
        cars.append(f'<rect x="{x0}" y="49" width="120" height="18" rx="4" fill="#6c3fb0"/>'
                    f'<rect x="{x0}" y="61" width="120" height="2" fill="#f2f0ff" opacity=".7"/>{win}{doors}{nose}'
                    f'<rect x="{x0 + 120}" y="55" width="4" height="6" fill="#2a1747"/>')
    body = "".join(cars)
    return (f'<g><animateTransform attributeName="transform" type="translate" values="-400 0;-400 0;250 0;250 0;{W + 20} 0;{W + 20} 0" '
            f'keyTimes="0;.02;.24;.6;.78;1" calcMode="spline" keySplines="0 0 1 1;.1 .7 .25 1;0 0 1 1;.6 0 .9 .4;0 0 1 1" dur="{cyc}s" begin="{off}s" repeatCount="indefinite"/>'
            f'{body}</g>')


def divider(num, label, act, kind):
    col = ACT_COL.get(act, t.A1)
    idx = int(num)
    tw = len(label) * 9.7 + 8               # rough title width, for the typing reveal
    H2 = 76
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H2}" width="{W}" height="{H2}" role="img" aria-label="{escape(f"Station {num} of 6: {label}")}">',
         f"<title>{escape(label)}</title>",
         t.defs(f'<clipPath id="bar"><rect width="{W}" height="{H2}" rx="12"/></clipPath>'
                f'<clipPath id="type"><rect x="116" y="0" width="0" height="44"><animate attributeName="width" values="0;{tw + 60:.0f}" dur="{.9 + len(label) * .025:.2f}s" begin=".2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".3 0 .3 1"/></rect></clipPath>'
                '<pattern id="led" width="2.2" height="2.2" patternUnits="userSpaceOnUse"><circle cx="1.1" cy="1.1" r="1.02" fill="#ffb648"/></pattern>'
                f'<linearGradient id="tunnel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07090d"/><stop offset="1" stop-color="#11141b"/></linearGradient>'
                '<pattern id="tactile" width="6" height="4" patternUnits="userSpaceOnUse"><rect width="6" height="4" fill="#d9a425"/><circle cx="3" cy="2" r="1" fill="#f6cf55"/></pattern>'),
         f'<g clip-path="url(#bar)"><rect width="{W}" height="{H2}" fill="{t.SURFACE}"/>',
         # the station name board
         f'<rect width="{W}" height="44" fill="#0b1020"/><rect y="43" width="{W}" height="1" fill="{t.HAIRLINE}"/>',
         f'<rect width="4" height="44" fill="{col}"/>',
         f'<rect x="14" y="6" width="32" height="32" rx="8" fill="{t.CANVAS}" stroke="{col}" stroke-opacity=".55"/>',
         f'<g transform="translate(30 22) scale(.78) translate(-36 -28)">{emblem(kind, col, 36, 28)}</g>',
         f'<text x="56" y="18" class="mono" font-size="8" letter-spacing="1.6" fill="{t.TEXT3}">STATION {num}</text>',
         f'<text x="56" y="34" class="mono" font-size="13" font-weight="800" fill="{col}">{num}</text>']
    # LED destination display: the title flickers on in amber dot-matrix, then a cursor blinks
    o.append(f'<g clip-path="url(#type)"><g><animate attributeName="opacity" values="0;1;.4;1;.7;1" keyTimes="0;.1;.15;.2;.25;1" dur="1.4s" begin=".2s" fill="freeze"/>'
             f'<text x="118" y="29" font-size="{t.T_HEAD + 4}" font-weight="800" fill="#ffb648" opacity=".22" filter="url(#glow)">{escape(label)}</text>'
             f'<text x="118" y="29" font-size="{t.T_HEAD + 4}" font-weight="800" fill="url(#led)">{escape(label)}</text></g></g>')
    o.append(f'<rect x="{118 + len(label) * 9.05 + 4:.0f}" y="14" width="2.5" height="18" fill="#ffb648" opacity="0">'
             f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.01;.5;.51;1" dur="1s" begin="{1.1 + len(label) * .025:.2f}s" repeatCount="indefinite"/></rect>')
    # the line map: six stations on the purple line, this one marked YOU ARE HERE
    nx0, gap = W - 196, 30
    o.append(f'<line x1="{nx0}" y1="24" x2="{nx0 + 5 * gap}" y2="24" stroke="#6c3fb0" stroke-opacity=".35" stroke-width="4" stroke-linecap="round"/>'
             f'<line x1="{nx0}" y1="24" x2="{nx0 + (idx - 1) * gap}" y2="24" stroke="#8957e5" stroke-width="4" stroke-linecap="round"/>')
    for k in range(6):
        x = nx0 + k * gap
        if k == idx - 1:
            o.append(f'<circle cx="{x}" cy="24" r="9" fill="none" stroke="{col}" stroke-width="1.4"><animate attributeName="r" values="6;12;6" dur="1.8s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="1;0;1" dur="1.8s" repeatCount="indefinite"/></circle>'
                     f'<circle cx="{x}" cy="24" r="6" fill="#fff" stroke="{col}" stroke-width="3"/>'
                     f'<text x="{x}" y="40" class="mono" font-size="7" letter-spacing=".8" fill="{col}" text-anchor="middle">YOU ARE HERE</text>')
        else:
            done = k < idx - 1
            o.append(f'<circle cx="{x}" cy="24" r="4" fill="{"#8957e5" if done else t.CANVAS}" stroke="{"#c9b6ff" if done else "#6c3fb0"}" stroke-width="1.6"/>'
                     f'<text x="{x}" y="12" class="mono" font-size="7" fill="{t.TEXT3}" text-anchor="middle">{k + 1:02d}</text>')
    if idx > 1:
        o.append(f'<circle r="2.4" fill="#fff"><animateMotion path="M{nx0},24 H{nx0 + (idx - 1) * gap}" dur="{.5 * idx:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="{.5 * idx:.1f}s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="{nx0 - 18}" y="28" class="label" text-anchor="end" style="fill:{col}">{escape(act)}</text>')
    # the platform: tunnel, ceiling lights, the track, a train, and the yellow tactile strip
    o.append(f'<rect y="44" width="{W}" height="26" fill="url(#tunnel)"/>')
    for k in range(14):
        lx = 20 + k * 60
        o.append(f'<rect x="{lx}" y="45" width="26" height="1.6" rx=".8" fill="#dfe6ff" opacity=".35"><animate attributeName="opacity" values=".35;.55;.35" dur="{2 + k % 3 * .6:.1f}s" repeatCount="indefinite"/></rect>')
    o.append(f'<rect y="67" width="{W}" height="2" fill="#3a3f4a"/>')
    o.append(f'<text x="{W - 12}" y="62" class="mono" font-size="8" fill="{t.TEXT3}" text-anchor="end" opacity=".8">mind the gap</text>')
    o.append(train(idx, col))
    o.append(f'<rect y="69" width="{W}" height="7" fill="url(#tactile)" opacity=".85"/>')
    o.append("</g>")
    o += [t.card_border(W, H2, 12), "</svg>"]
    return "\n".join(o)


def main():
    for fn, num, label, act, kind in DIVIDERS:
        with open(f"{OUTDIR}/{fn}.svg", "w", encoding="utf-8") as f:
            f.write(divider(num, label, act, kind))
    print(f"wrote {len(DIVIDERS)} dividers")


if __name__ == "__main__":
    main()
