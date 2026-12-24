#!/usr/bin/env python3
"""assets/prs.svg: my pull requests, drawn as a git graph.

Left:   the merged count rolls up, with the split of merged / in review / closed.
Right:  a main line; one branch forks off for every project outside my own account that merged
        my work. Each branch carries one commit dot per merged PR and merges back with a pulsing
        merge node. A light runs along main forever.
Bottom: the review queue: where my open PRs are waiting right now.
All counts come from the GitHub search API. Pure SMIL.
"""
import json
import sys
import urllib.parse
from collections import Counter
from xml.sax.saxutils import escape

import common
import theme as t

USER = sys.argv[1] if len(sys.argv) > 1 else "Kaushik2210"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/prs.svg"
W, H = 830, 300
MERGED, OPEN, CLOSED = "#a371f7", t.GREEN, "#f47067"   # GitHub's own PR state colours
DH, DW = 44, 26


def search(q, per_page=1):
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": q, "per_page": per_page})
    return json.loads(common._req(url))


def repos_of(q):
    items = search(q, 100).get("items", [])
    return Counter(i["repository_url"].split("/repos/")[1] for i in items)


def odometer(text, x0, y, delay, col):
    o = []
    for i, ch in enumerate(text):
        x = x0 + i * DW
        laps = 10 + int(ch)
        strip = "".join(f'<text x="{x + DW / 2:.1f}" y="{y + k * DH}" font-size="46" font-weight="800" fill="{col}" text-anchor="middle">{k % 10}</text>'
                        for k in range(laps + 1))
        o.append(f'<clipPath id="pr{i}"><rect x="{x}" y="{y - DH + 8}" width="{DW}" height="{DH}"/></clipPath>'
                 f'<g clip-path="url(#pr{i})"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 {-laps * DH}" '
                 f'dur="{1.4 + i * .3:.2f}s" begin="{delay}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".25 .1 .1 1"/>{strip}</g></g>')
    return "".join(o)


def merge_icon(x, y, s, col):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round">'
            '<circle cx="4" cy="4" r="2.6"/><circle cx="4" cy="20" r="2.6"/><circle cx="18" cy="14" r="2.6"/>'
            '<path d="M4 6.6V17.4M4 6.6C4 12 10 14 15.4 14"/></g>')


def short(repo):
    owner, name = repo.split("/")
    nick = {"NationalSecurityAgency": "NSA", "google-research": "Google Research", "pytorch": "PyTorch", "mandiant": "Mandiant"}
    return name, nick.get(owner, owner)


def main():
    a = f"is:pr author:{USER}"
    total = search(a)["total_count"]
    merged = search(a + " is:merged")["total_count"]
    open_ = search(a + " is:open")["total_count"]
    closed = search(a + " is:closed is:unmerged")["total_count"]
    up = repos_of(a + f" is:merged -user:{USER}")
    queue = repos_of(a + f" is:open -user:{USER}")
    upstream = sum(up.values())

    # famous upstreams first, then by count
    weight = lambda r: (r.split("/")[0] in ("NationalSecurityAgency", "google-research", "pytorch", "mandiant"), up[r])
    branches = sorted(up, key=weight, reverse=True)[:6]

    alt = (f"Pull requests as a git graph: {merged} merged, {open_} in review and {closed} closed, out of {total}. "
           f"{upstream} merged into {len(up)} projects I don't own, including " + ", ".join(f"{'/'.join(short(r)[::-1])} ({up[r]})" for r in branches[:4]) + ".")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">',
         "<title>Pull requests</title>",
         t.defs('<style>@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
                '.br{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1s cubic-bezier(.3,.6,.2,1) forwards}'
                '@keyframes pop{0%{opacity:0;transform:scale(0)}70%{opacity:1;transform:scale(1.7)}100%{opacity:1;transform:scale(1)}}'
                '.pop{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .35s ease-out forwards}'
                '@keyframes fade{from{opacity:0}to{opacity:1}}.fd{opacity:0;animation:fade .5s ease-out forwards}'
                '@media (prefers-reduced-motion: reduce){.br,.pop,.fd{animation:none;opacity:1;stroke-dashoffset:0}}</style>'
                f'<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
                f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t.CANVAS}"/><stop offset="1" stop-color="{t.SURFACE}"/></linearGradient>'
                f'<radialGradient id="mglow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{MERGED}" stop-opacity=".35"/><stop offset="1" stop-color="{MERGED}" stop-opacity="0"/></radialGradient>'
                '<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="#fff" opacity=".05"/></pattern>'),
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#dots)"/>']

    # ---------------------------------------------------------------- header: a terminal line types itself
    cmd = f"$ gh pr list --author @me --state merged | wc -l"
    o.append(f'<rect width="{W}" height="40" fill="{t.CANVAS}" fill-opacity=".7"/><line x1="0" y1="40" x2="{W}" y2="40" stroke="{t.HAIRLINE}"/>'
             f'<circle cx="22" cy="20" r="4" fill="{CLOSED}"/><circle cx="36" cy="20" r="4" fill="{t.AMBER}"/><circle cx="50" cy="20" r="4" fill="{OPEN}"/>')
    cw = 6.6
    o.append(f'<clipPath id="type"><rect x="70" y="8" width="0" height="24"><animate attributeName="width" values="0;{len(cmd) * cw + 4:.0f}" '
             f'dur="1.6s" begin=".2s" fill="freeze" calcMode="discrete" keyTimes="0;1"/></rect></clipPath>')
    # discrete typing: one char at a time
    steps = len(cmd)
    vals = ";".join(f"{k * cw:.1f}" for k in range(steps + 1))
    kts = ";".join(f"{k / steps:.4f}" for k in range(steps + 1))
    o[-1] = (f'<clipPath id="type"><rect x="70" y="8" width="0" height="24"><animate attributeName="width" values="{vals}" keyTimes="{kts}" '
             f'dur="1.8s" begin=".2s" fill="freeze" calcMode="discrete"/></rect></clipPath>')
    o.append(f'<text x="72" y="24.5" class="mono" font-size="11" fill="{t.TEXT2}" clip-path="url(#type)">{escape(cmd)}</text>'
             f'<rect x="72" y="14" width="7" height="13" fill="{t.A1}"><animate attributeName="x" values="{";".join(f"{72 + k * cw:.1f}" for k in range(steps + 1))}" '
             f'keyTimes="{kts}" dur="1.8s" begin=".2s" fill="freeze" calcMode="discrete"/>'
             '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" repeatCount="indefinite"/></rect>'
             f'<text x="{W - 22}" y="24.5" class="label" text-anchor="end" style="fill:{t.TEXT3}">PULL REQUESTS · MERGE LOG</text>')

    # ---------------------------------------------------------------- left: the big number
    o.append(f'<circle cx="120" cy="118" r="90" fill="url(#mglow)"><animate attributeName="r" values="80;96;80" dur="3s" repeatCount="indefinite"/></circle>')
    o.append(merge_icon(34, 74, 1.5, MERGED))
    o.append(f'<text x="72" y="86" class="label" style="fill:{MERGED}">MERGED</text>')
    digits = str(merged)
    o.append(odometer(digits, 34, 148, .5, t.TEXT))
    o.append(f'<text x="{34 + len(digits) * DW + 8}" y="148" font-size="13" fill="{t.TEXT3}">PRs</text>')
    o.append(f'<text x="34" y="172" font-size="11.5" fill="{t.TEXT2}"><tspan fill="{t.TEXT}" font-weight="700">{upstream}</tspan> into {len(up)} projects I don\'t own</text>')
    # state bar
    bx, bw = 34, 210
    seg = [(merged, MERGED, "merged"), (open_, OPEN, "in review"), (closed, CLOSED, "closed")]
    x = bx
    for k, (n, col, lab) in enumerate(seg):
        w = bw * n / max(1, total)
        o.append(f'<rect x="{x:.1f}" y="186" width="0" height="8" fill="{col}"><animate attributeName="width" values="0;{max(1, w - 2):.1f}" dur=".8s" begin="{1 + k * .3:.1f}s" fill="freeze"/></rect>')
        x += w
    lx = bx
    for n, col, lab in seg:
        txt = f"{n} {lab}"
        o.append(f'<circle cx="{lx + 4}" cy="209" r="3.5" fill="{col}"/><text x="{lx + 11}" y="213" class="mono" font-size="10" fill="{t.TEXT2}">'
                 f'<tspan fill="{col}" font-weight="700">{n}</tspan> {lab}</text>')
        lx += len(txt) * 6.2 + 22
    o.append(f'<line x1="268" y1="56" x2="268" y2="228" stroke="{t.HAIRLINE}" stroke-dasharray="2 4"/>')

    # ---------------------------------------------------------------- right: the git graph
    gx0, gx1, my = 288, 810, 142
    o.append(f'<text x="{gx0}" y="58" class="mono" font-size="9.5" letter-spacing="1.4" fill="{t.TEXT3}">UPSTREAM · MERGED INTO</text>')
    o.append(f'<line x1="{gx0}" y1="{my}" x2="{gx1}" y2="{my}" stroke="{t.TEXT3}" stroke-width="3" stroke-linecap="round"/>')
    o.append(f'<text x="{gx0}" y="{my + 4}" class="mono" font-size="9" fill="{t.TEXT3}" dx="-2" text-anchor="end"></text>')
    # a light running along main
    o.append(f'<rect x="{gx0}" y="{my - 1.5}" width="60" height="3" rx="1.5" fill="{MERGED}" opacity=".9">'
             f'<animate attributeName="x" values="{gx0 - 60};{gx1}" dur="3.2s" repeatCount="indefinite"/></rect>')
    n = len(branches)
    slot = (gx1 - gx0 - 20) / max(1, n)
    palette = [MERGED, t.A1, t.A2, t.A3, OPEN, t.AMBER]
    for i, repo in enumerate(branches):
        cnt = up[repo]
        up_side = i % 2 == 0
        dy = -44 if up_side else 50
        fx = gx0 + 10 + i * slot                   # fork
        mx = fx + slot - 14                        # merge back
        by = my + dy
        col = palette[i % len(palette)]
        d = f"M{fx:.1f},{my} C{fx + 14:.1f},{my} {fx + 4:.1f},{by} {fx + 22:.1f},{by} L{mx - 22:.1f},{by} C{mx - 4:.1f},{by} {mx - 14:.1f},{my} {mx:.1f},{my}"
        delay = .6 + i * .35
        o.append(f'<path class="br" pathLength="1" d="{d}" fill="none" stroke="{col}" stroke-width="2.2" style="animation-delay:{delay:.2f}s"/>')
        # commit dots: one per merged PR, up to 8, then "+N"
        shown = min(cnt, 8, max(1, int(((mx - 22) - (fx + 22)) / 9)))
        span = (mx - 22) - (fx + 22)
        for k in range(shown):
            cx = fx + 22 + span * (k + .5) / shown
            o.append(f'<circle class="pop" cx="{cx:.1f}" cy="{by}" r="3.2" fill="{t.CANVAS}" stroke="{col}" stroke-width="1.6" style="animation-delay:{delay + .3 + k * .06:.2f}s"/>')
        # fork and merge nodes
        o.append(f'<circle cx="{fx:.1f}" cy="{my}" r="4" fill="{t.SURFACE}" stroke="{t.TEXT2}" stroke-width="1.6"/>')
        o.append(f'<g class="pop" style="animation-delay:{delay + 1:.2f}s"><circle cx="{mx:.1f}" cy="{my}" r="6" fill="{col}"/>'
                 f'<circle cx="{mx:.1f}" cy="{my}" r="6" fill="none" stroke="{col}"><animate attributeName="r" values="6;14;6" dur="2.4s" begin="{i * .4:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".9;0;.9" dur="2.4s" begin="{i * .4:.1f}s" repeatCount="indefinite"/></circle></g>')
        name, owner = short(repo)
        ty = by - 23 if up_side else by + 20
        nm = name if len(name) <= 18 else name[:17] + "…"
        o.append(f'<a href="https://github.com/{escape(repo)}/pulls?q=is%3Apr+author%3A{USER}+is%3Amerged"><g class="fd" style="animation-delay:{delay + .5:.2f}s">'
                 f'<text x="{(fx + mx) / 2:.1f}" y="{ty}" font-size="11" font-weight="700" fill="{t.TEXT}" text-anchor="middle">{escape(nm)}</text>'
                 f'<text x="{(fx + mx) / 2:.1f}" y="{ty + (11 if up_side else 11)}" class="mono" font-size="9" fill="{col}" text-anchor="middle">{escape(owner)} · {cnt} merged</text></g></a>')
    o.append(f'<text x="{gx0}" y="{my + 16}" class="mono" font-size="9" font-weight="700" fill="{t.TEXT3}">main</text>')

    # ---------------------------------------------------------------- bottom: review queue
    qy = 252
    o.append(f'<rect x="0" y="232" width="{W}" height="{H - 232}" fill="{t.CANVAS}" fill-opacity=".55"/><line x1="0" y1="232" x2="{W}" y2="232" stroke="{t.HAIRLINE}"/>')
    o.append(f'<circle cx="26" cy="{qy + 14}" r="4" fill="{t.AMBER}"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
             f'<text x="36" y="{qy + 4}" class="mono" font-size="9.5" letter-spacing="1.4" fill="{t.TEXT3}">IN REVIEW NOW</text>'
             f'<text x="36" y="{qy + 20}" font-size="12" font-weight="700" fill="{t.TEXT}">{open_} open PRs</text>')
    qx = 170
    top = sorted(queue.items(), key=lambda p: (p[0].split("/")[0] in ("NationalSecurityAgency", "pytorch", "google-research", "mandiant"), p[1]), reverse=True)
    for k, (repo, c) in enumerate(top[:7]):
        name, owner = short(repo)
        label = f"{name} ×{c}"
        w = len(label) * 6.3 + 22
        if qx + w > W - 16:
            break
        o.append(f'<g class="fd" style="animation-delay:{2 + k * .15:.2f}s"><rect x="{qx}" y="{qy - 2}" width="{w:.0f}" height="24" rx="12" fill="{t.SURFACE}" stroke="{t.HAIRLINE}"/>'
                 f'<circle cx="{qx + 11}" cy="{qy + 10}" r="3" fill="{t.AMBER}"><animate attributeName="opacity" values="1;.3;1" dur="{1.2 + k * .17:.2f}s" repeatCount="indefinite"/></circle>'
                 f'<text x="{qx + 19}" y="{qy + 14}" class="mono" font-size="10" fill="{t.TEXT2}">{escape(name)} <tspan fill="{t.TEXT}" font-weight="700">×{c}</tspan></text></g>')
        qx += w + 8

    o += ["</g>", t.card_border(W, H), "</svg>"]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("".join(o))
    print(f"wrote {OUT}: {merged} merged, {open_} open, {closed} closed, {upstream} upstream into {len(up)} repos")


if __name__ == "__main__":
    main()
