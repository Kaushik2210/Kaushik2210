#!/usr/bin/env python3
"""assets/header.svg: the Night Shift. Your contribution year as a city skyline under Bangalore's real sky.

  one building per week     height = that week's commits
  lit windows               = days you were active that week
  cars on the street        = your recent pushes
  neon sign                 = the name, flickering
  wet-street reflection     = the whole city mirrored and faded
  on-air sign               = am I coding right now? (last push < 90 min, < 12 h, or offline)
  the sky                   = Bangalore right now: real time of day and live weather (sky.py)
  Namma Metro               = a purple-line train whose carriages carry my featured projects
  fireworks                 = over the tallest tower: my busiest week of the year
  satellite                 = a slow pass overhead (a nod to ORBITAL-SENTINEL)
  drone show                = 40 drones over the city draw </>, a shield, a git merge and a heart
  the name                  = decrypts itself from noise every few seconds

The skyline grows toward "now": quiet early weeks are low, recent weeks are towers.
Everything is built from the GitHub API on each run. Pure SMIL, no JavaScript.
"""
import math
import random
import sys
from datetime import datetime, timezone
from xml.sax.saxutils import escape

import json
import os
from pathlib import Path

import common
import sky
import theme as t

USER = sys.argv[1] if len(sys.argv) > 1 else "Kaushik2210"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/header.svg"
W, H = 830, 392
STREET = 322            # top of the street == baseline of the buildings
NAME = "Kaushik"
ROLES = ["Full-stack developer.", "Security tinkerer.", "I build things, then I break them."]


def chronotype(hist):
    tot = sum(hist) or 1
    night = sum(hist[h] for h in list(range(18, 24)) + list(range(0, 5)))
    morn = sum(hist[h] for h in range(5, 12))
    label = "night owl" if night / tot > 0.45 else "early bird" if morn / tot > 0.45 else "all-day builder"
    return label, max(range(24), key=lambda h: hist[h])


def ago(td):
    h = td.total_seconds() / 3600
    return "just now" if h < 1 else f"{int(h)}h ago" if h < 24 else f"{int(h // 24)}d ago"


def _sample(polys, n):
    """n points spread evenly along a set of polylines."""
    segs = [(a, b) for pl in polys for a, b in zip(pl, pl[1:])]
    lens = [math.dist(a, b) for a, b in segs]
    tot = sum(lens)
    pts = []
    for k in range(n):
        d = tot * (k + .5) / n
        for (a, b), l in zip(segs, lens):
            if d <= l:
                f = d / l
                pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                break
            d -= l
    return pts


def _circle(cx, cy, r, m=14):
    return [(cx + r * math.cos(2 * math.pi * k / m), cy + r * math.sin(2 * math.pi * k / m)) for k in range(m + 1)]


def drone_show(cx, cy, rnd, n=40):
    code = [[(-28, -24), (-52, 0), (-28, 24)], [(10, -30), (-10, 30)], [(28, -24), (52, 0), (28, 24)]]
    bottom = [(34 * math.cos(a), 2 + 36 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]]
    shield = [[(0, -38), (34, -27), (34, 2)] + bottom + [(-34, -27), (0, -38)]]
    curve = [(-25 + 41 * f, -16 + 26 * f * f) for f in [k / 8 for k in range(9)]]
    merge = [_circle(-25, -27, 9), _circle(-25, 27, 9), _circle(25, 10, 9), [(-25, -18), (-25, 18)], curve]
    heart = [[(2.5 * 16 * math.sin(a) ** 3, -2.5 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 4)
              for a in [2 * math.pi * k / 40 for k in range(41)]]]
    scatter = [(rnd.uniform(-80, 80), rnd.uniform(-46, 46)) for _ in range(n)]
    forms = [scatter, _sample(code, n), _sample(shield, n), _sample(merge, n), _sample(heart, n)]
    cols = ["#dfe6ff", t.A1, t.GREEN, "#a371f7", t.BEACON[0]]
    labels = [None, "&lt;/&gt; ship code", "shield · security", "git merge · open source", "made in Bengaluru"]
    move, hold = 1.4, 2.4
    cyc = len(forms) * (move + hold)
    kt, spl = [], []
    for f in range(len(forms)):
        a = f * (move + hold)
        kt += [a / cyc, (a + move) / cyc]
    kt.append(1.0)
    kts = ";".join(f"{x:.4f}" for x in kt)
    splines = ";".join([".45 0 .25 1", "0 0 1 1"] * len(forms))
    o = [f'<g opacity=".95">']
    for i in range(n):
        seq = []
        for f in range(len(forms)):
            prev = forms[f - 1][i] if f else forms[-1][i]
            seq += [prev, forms[f][i]]
        seq.append(forms[-1][i])
        vals = ";".join(f"{cx + x * 1.2:.1f} {cy + y * 1.2:.1f}" for x, y in seq)
        cv = []
        for f in range(len(forms)):
            cv += [cols[f - 1] if f else cols[-1], cols[f]]
        cv.append(cols[-1])
        o.append(f'<g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kts}" calcMode="spline" keySplines="{splines}" dur="{cyc}s" repeatCount="indefinite"/>'
                 f'<circle r="5" fill="#fff" opacity=".14"/><circle r="2.1" fill="#fff"><animate attributeName="fill" values="{";".join(cv)}" keyTimes="{kts}" dur="{cyc}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="1;.55;1" dur="{rnd.uniform(1.2, 2.4):.1f}s" begin="-{rnd.uniform(0, 2):.1f}s" repeatCount="indefinite"/></circle></g>')
    for f, lab in enumerate(labels):
        if not lab:
            continue
        a, b = (f * (move + hold) + move) / cyc, ((f + 1) * (move + hold)) / cyc
        o.append(f'<text x="{cx}" y="{cy + 68}" class="mono" font-size="9.5" letter-spacing="1.2" text-anchor="middle" fill="{cols[f]}" opacity="0">{lab}'
                 f'<animate attributeName="opacity" values="0;0;.9;.9;0;0" keyTimes="0;{a:.4f};{a + .02:.4f};{b - .03:.4f};{b:.4f};1" dur="{cyc}s" repeatCount="indefinite"/></text>')
    o.append("</g>")
    return "".join(o)


def main():
    u = common.user_graph(USER)
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    nw = len(weeks)
    tot = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    act = [sum(1 for d in w["contributionDays"] if d["contributionCount"]) for w in weeks]
    mx = max(tot) or 1
    cur, longest = common.streaks(common.days(u))
    streak_txt = f"{cur}-day streak" if cur >= 5 else f"best streak {longest} days"
    # the profile repo is excluded: the rebuild itself pushes there every few hours, so it would always read "just now"
    rp = sorted((r for r in common.repos(USER) if r["name"].lower() != USER.lower()), key=lambda r: r["pushed_at"], reverse=True)
    now = datetime.now(timezone.utc)
    last = rp[0]
    last_age = now - datetime.fromisoformat(last["pushed_at"].replace("Z", "+00:00"))
    last_ago = ago(last_age)
    mins = last_age.total_seconds() / 60
    if os.environ.get("ONAIR_TEST"):  # minutes since last push, for local previews
        mins = float(os.environ["ONAIR_TEST"])
    repo_short = last["name"] if len(last["name"]) <= 22 else last["name"][:21] + "…"
    if mins < 90:
        onair = ("live", f"● CODING NOW · {repo_short}")
    elif mins < 12 * 60:
        onair = ("warm", f"◐ LAST COMMIT {int(mins // 60)}h AGO · {repo_short}")
    else:
        asleep = (now.hour * 60 + now.minute + 330) % 1440 < 7 * 60  # midnight to 7 am in Bangalore
        onair = ("off", "○ OFFLINE · ASLEEP IN BANGALORE" if asleep else "○ OFFLINE")
    hist, npush = common.push_hours(USER)
    chrono, peak = chronotype(hist)

    s = sky.state()
    if os.environ.get("SKY_TEST"):  # e.g. SKY_TEST=day:63:90 -> phase, weather code, cloud cover (local previews)
        ph, code, cc = os.environ["SKY_TEST"].split(":")
        s.update(phase=ph, code=int(code), cloud=int(cc), desc=sky.WMO.get(int(code), "clear"))
        s.update(rain=51 <= s["code"] <= 67 or 80 <= s["code"] <= 82 or s["code"] >= 95, storm=s["code"] >= 95,
                 fog=s["code"] in (45, 48), clouds=s["cloud"] >= 35 or s["code"] in (2, 3))
    ph = s["phase"]
    sg = sky.gradient(s, t.SKY_GRAD)
    ink = t.TEXT
    rnd = random.Random(2210)
    pitch = (W - 20) / nw
    bw = pitch - 2.4
    heights = [14 + 168 * (v / mx) ** 0.55 if v else 11 for v in tot]
    tallest = sorted(range(nw), key=lambda i: heights[i], reverse=True)[:3]

    alt = (f"A night-time city skyline built from my last {nw} weeks of GitHub activity: one building per week, "
           f"taller means more commits, lit windows are active days. {"Coding right now on " + last["name"] + ". " if onair[0] == "live" else ""}The sky is Bangalore right now ({s['time']} IST, {s['desc']}). {streak_txt}, {chrono}, last push {last['name']} {last_ago}.")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">',
         f"<title>{escape(USER)}: the night shift</title>",
         t.defs(f"""
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sg[0]}"/><stop offset=".6" stop-color="{sg[1]}"/><stop offset="1" stop-color="{sg[2]}"/></linearGradient>
<radialGradient id="hz"><stop offset="0" stop-color="{t.GLOW[2]}" stop-opacity=".5"/><stop offset="1" stop-color="{t.GLOW[2]}" stop-opacity="0"/></radialGradient>
<radialGradient id="hb"><stop offset="0" stop-color="{t.GLOW[0]}" stop-opacity=".45"/><stop offset="1" stop-color="{t.GLOW[0]}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{t.BEAM}" stop-opacity=".30"/><stop offset="1" stop-color="{t.BEAM}" stop-opacity="0"/></linearGradient>
<linearGradient id="rf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="rm"><rect x="0" y="{STREET + 28}" width="{W}" height="{H - STREET - 28}" fill="url(#rf)"/></mask>
<mask id="moonm"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="742" cy="62" r="18" fill="#000"/></mask>
<radialGradient id="sunglow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".75"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<linearGradient id="sunfill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2b8"/><stop offset="1" stop-color="#ff9a4a"/></linearGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>"""),
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
         f'<ellipse cx="{W * .62:.0f}" cy="{STREET}" rx="380" ry="150" fill="url(#hz)"/>',
         f'<ellipse cx="170" cy="120" rx="300" ry="170" fill="url(#hb)"><animateTransform attributeName="transform" type="translate" values="0 0;40 14;0 0" dur="22s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/></ellipse>']

    # sky: stars + moon at night, sun by day / low sun at dawn and dusk, clouds from real cloud cover
    nstars = {"night": 95, "dawn": 25, "dusk": 30}.get(ph, 0)
    nstars = int(nstars * (1 - min(s["cloud"], 95) / 120))
    for _ in range(nstars):
        o.append(f'<circle cx="{rnd.randint(0, W)}" cy="{rnd.randint(0, 210)}" r="{rnd.choice([.5, .8, 1.1])}" fill="{t.STAR_BG}" opacity="{rnd.uniform(.25, .85):.2f}">'
                 f'<animate attributeName="opacity" values=".2;.95;.2" dur="{rnd.uniform(2.5, 7):.1f}s" begin="-{rnd.uniform(0, 6):.1f}s" repeatCount="indefinite"/></circle>')
    if ph == "night":
        o.append(f'<circle cx="730" cy="68" r="22" fill="#f4f8ff" mask="url(#moonm)" opacity=".95"/>')
        for sx, sy, dly in ((140, 54, 4), (520, 36, 12.5)):
            a = dly / 18
            o.append(f'<line x1="0" y1="0" x2="-34" y2="-12" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity="0">'
                     f'<animateTransform attributeName="transform" type="translate" values="{sx} {sy};{sx} {sy};{sx + 160} {sy + 56};{sx + 160} {sy + 56}" keyTimes="0;{a:.4f};{a + .04:.4f};1" dur="18s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{a:.4f};{a + .012:.4f};{a + .04:.4f};1" dur="18s" repeatCount="indefinite"/></line>')
    elif ph == "day":
        o.append('<circle cx="712" cy="78" r="70" fill="url(#sunglow)" opacity=".55"/><circle cx="712" cy="78" r="22" fill="#ffe9a8" opacity=".9">'
                 '<animate attributeName="r" values="24;25.5;24" dur="5s" repeatCount="indefinite"/></circle>')
    else:  # dawn / dusk: a big low sun sitting behind the city
        sx_ = 300 if ph == "dawn" else 600
        o.append(f'<circle cx="{sx_}" cy="{STREET - 20}" r="150" fill="url(#sunglow)"/>'
                 f'<circle cx="{sx_}" cy="{STREET - 20}" r="46" fill="url(#sunfill)" opacity=".7"/>')
    o.append(sky.clouds(s, W))
    # a satellite passing overhead, blinking
    o.append(f'<g><animateTransform attributeName="transform" type="translate" values="-20 120;{W + 20} 18;{W + 20} 18" keyTimes="0;.75;1" dur="40s" begin="-6s" repeatCount="indefinite"/>'
             f'<rect x="-2" y="-1.5" width="4" height="3" fill="#dfe6ff"/><rect x="-8" y="-.8" width="5" height="1.6" fill="{t.A1}"/><rect x="3" y="-.8" width="5" height="1.6" fill="{t.A1}"/>'
             f'<circle r="1.2" cx="0" cy="-3" fill="{t.BEACON[0]}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></circle></g>')

    # a drone light show over the city
    o.append(drone_show(605, 100, random.Random(42)))

    # ---------------- the city (one group, reused for the reflection) ----------------
    c = [f'<g id="city">']
    for i in range(nw):  # far layer: pale silhouettes between the near buildings
        x = 10 + i * pitch + pitch / 2
        fh = heights[i] * rnd.uniform(.55, .85) + 8
        c.append(f'<rect x="{x:.1f}" y="{STREET - fh:.1f}" width="{bw:.1f}" height="{fh:.1f}" fill="{t.RAISED}" opacity=".85"/>')
    for i in range(nw):
        x = 10 + i * pitch
        h = heights[i]
        top = STREET - h
        c.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{t.SURFACE}"/>')
        c.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="1.6" fill="{t.A1}" opacity=".55"/>')
        if i in tallest:  # antenna + aircraft light
            c.append(f'<line x1="{x + bw / 2:.1f}" y1="{top:.1f}" x2="{x + bw / 2:.1f}" y2="{top - 15:.1f}" stroke="{t.HAIRLINE}" stroke-width="1.2"/>')
            c.append(f'<circle cx="{x + bw / 2:.1f}" cy="{top - 16:.1f}" r="1.8" fill="{t.BEACON[0]}"><animate attributeName="opacity" values="1;.1;1" dur="{1.4 + .3 * tallest.index(i):.1f}s" repeatCount="indefinite"/></circle>')
        rows = min(4, int((h - 10) // 8.5))
        slots = [(cx, r) for r in range(rows) for cx in (2.2, 7.0)]
        rnd.shuffle(slots)
        lit = min(act[i], len(slots))
        for k, (cx, r) in enumerate(slots):
            wx, wy = x + cx, STREET - 9 - r * 8.5 - 4.2
            if k < lit:
                tw = ""
                if rnd.random() < .2:
                    tw = (f'<animate attributeName="opacity" values="1;.25;1" dur="{rnd.uniform(2, 6):.1f}s" begin="-{rnd.uniform(0, 5):.1f}s" repeatCount="indefinite"/>')
                c.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="3.2" height="4.2" fill="{t.A3}">{tw}</rect>')
            else:
                c.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="3.2" height="4.2" fill="{t.HAIRLINE}" opacity=".55"/>')
    c.append("</g>")
    o.append("\n".join(c))

    # searchlight
    bx = 10 + tallest[0] * pitch
    o.append(f'<g transform="translate({bx - 90:.0f},{STREET - 60})"><g><animateTransform attributeName="transform" type="rotate" values="-24;24;-24" dur="9s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
             f'<polygon points="0,0 -24,-300 24,-300" fill="url(#beam)"/></g></g>')

    # fireworks over the busiest week of the year
    pk = tallest[0]
    fx, fy = 10 + pk * pitch + bw / 2, max(96, STREET - heights[pk] - 70)  # keep the caption clear of the weather chip
    fcyc = 11.0
    for burst, (dx, dy, col, b0) in enumerate(((0, 0, t.A3, .1), (-34, 22, t.A1, .17), (30, 16, t.BEACON[2], .24))):
        bx_, by_ = fx + dx, fy + dy
        o.append(f'<line x1="{bx_:.1f}" y1="{STREET - heights[pk]:.1f}" x2="{bx_:.1f}" y2="{STREET - heights[pk] - 6:.1f}" stroke="{col}" stroke-width="1.6" stroke-linecap="round" opacity="0">'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 {by_ - STREET + heights[pk] + 6:.1f};0 {by_ - STREET + heights[pk] + 6:.1f}" keyTimes="0;{b0 - .06:.3f};{b0:.3f};1" dur="{fcyc}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{b0 - .06:.3f};{b0 - .01:.3f};{b0:.3f};1" dur="{fcyc}s" repeatCount="indefinite"/></line>')
        for k in range(14):
            a = 2 * math.pi * k / 14
            ex, ey = 26 * math.cos(a), 26 * math.sin(a) + 6
            o.append(f'<circle cx="{bx_:.1f}" cy="{by_:.1f}" r="1.6" fill="{col}" opacity="0">'
                     f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{ex:.1f} {ey:.1f};{ex:.1f} {ey + 8:.1f};{ex:.1f} {ey + 8:.1f}" keyTimes="0;{b0:.3f};{b0 + .05:.3f};{b0 + .14:.3f};1" dur="{fcyc}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{b0:.3f};{b0 + .01:.3f};{b0 + .14:.3f};1" dur="{fcyc}s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="{fx:.1f}" y="{fy - 34:.1f}" class="mono" font-size="9.5" text-anchor="middle" fill="{t.A3}" opacity="0">peak week · {max(tot)} contributions'
             f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.12;.15;.42;.46;1" dur="{fcyc}s" repeatCount="indefinite"/></text>')

    # Namma Metro: an elevated purple-line track, and a train carrying my featured projects
    ty = STREET - 34
    o.append(f'<rect x="0" y="{ty + 9}" width="{W}" height="4" fill="{t.CANVAS}"/><rect x="0" y="{ty + 9}" width="{W}" height="1" fill="{t.HAIRLINE}"/>')
    for px in range(30, W, 92):
        o.append(f'<rect x="{px}" y="{ty + 13}" width="5" height="{STREET - ty - 13}" fill="{t.CANVAS}" opacity=".95"/>')
    try:
        feat = [f["repo"] for f in json.load(open(Path(__file__).resolve().parent.parent / "data" / "projects.json", encoding="utf-8"))["featured"]][:5]
    except Exception:
        feat = []
    cars = feat or ["metro"] * 4
    cw_, gap = 84, 3
    tl = len(cars) * (cw_ + gap)
    mc = "#8a5cf6"
    train = []
    for k, name in enumerate(cars):
        x = k * (cw_ + gap)
        nose = k == len(cars) - 1
        shape = (f'<path d="M{x} {ty - 8} H{x + cw_ - 10} Q{x + cw_} {ty - 8} {x + cw_} {ty + 2} V{ty + 8} H{x} Z" fill="{mc}"/>' if nose
                 else f'<rect x="{x}" y="{ty - 8}" width="{cw_}" height="16" rx="2" fill="{mc}"/>')
        train.append(shape + f'<rect x="{x + 4}" y="{ty - 5}" width="{cw_ - (16 if nose else 8)}" height="6" rx="1.5" fill="#fff3c4" opacity=".85"/>'
                     f'<text x="{x + 6}" y="{ty + 0.2}" class="mono" font-size="5.6" font-weight="700" fill="#3b1d7a">{escape(name[:17])}</text>'
                     f'<rect x="{x}" y="{ty + 5}" width="{cw_}" height="1.4" fill="#fff" opacity=".35"/>')
    train.append(f'<circle cx="{tl - gap - 2}" cy="{ty + 3}" r="1.6" fill="#fff6d8"/>')
    o.append(f'<g><animateTransform attributeName="transform" type="translate" values="{-tl - 20} 0;{W + 20} 0;{W + 20} 0" keyTimes="0;.62;1" dur="16s" begin="1.5s" repeatCount="indefinite" calcMode="spline" keySplines=".35 0 .65 1;0 0 1 1"/>'
             f'<g transform="translate({-tl - 20} 0)">' + "".join(train) + "</g></g>")

    # street, lane marks, cars
    o.append(f'<rect x="0" y="{STREET}" width="{W}" height="28" fill="{t.GROUND[0]}"/>')
    o.append(f'<line x1="0" y1="{STREET}" x2="{W}" y2="{STREET}" stroke="{t.A1}" stroke-opacity=".45"/>')
    o.append(f'<line x1="0" y1="{STREET + 14}" x2="{W}" y2="{STREET + 14}" stroke="{t.GROUND[1]}" stroke-dasharray="10 12"/>')
    ncars = max(6, min(26, npush // 7))
    for k in range(ncars):
        right = k % 2 == 0
        y = STREET + (7 if right else 21)
        dur = rnd.uniform(8, 20)
        f, b = (4, -4) if right else (-4, 4)
        o.append(f'<g><animateTransform attributeName="transform" type="translate" '
                 f'from="{-30 if right else 860} {y}" to="{860 if right else -30} {y}" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/>'
                 f'<ellipse cx="{f + (3 if right else -3)}" cy="0" rx="6" ry="1.8" fill="{t.A3}" opacity=".32"/>'
                 f'<circle cx="{f}" cy="0" r="1.7" fill="#fff6d8"/><circle cx="{b}" cy="0" r="1.3" fill="{t.BEACON[0]}"/></g>')

    # reflection (wet street)
    o.append(f'<g mask="url(#rm)"><use href="#city" xlink:href="#city" transform="translate(0,{2 * STREET + 28}) scale(1,-1)" opacity=".34"/></g>')
    o.append(f'<rect x="0" y="{STREET + 28}" width="{W}" height="1" fill="{t.A1}" opacity=".25"/>')

    # live weather over the city
    o.append(sky.fog(s, W, STREET))
    o.append(sky.rain(s, W, H))

    # neon name + copy
    o.append(f'<text x="50" y="82" class="mono" font-size="12" letter-spacing="3" fill="{t.A3}">FULL-STACK  &#183;  SECURITY  &#183;  BANGALORE</text>')
    dcyc, frames = 12.0, 5
    glyphs = "#%&@$*?/<>{}01"
    for k in range(frames):  # the name decrypts: noise frames resolve letter by letter into the real thing
        txt = "".join(ch if j < k * len(NAME) // frames else rnd.choice(glyphs) for j, ch in enumerate(NAME))
        a, b = .012 * k, .012 * (k + 1)
        o.append(f'<text x="44" y="178" font-size="104" font-weight="800" letter-spacing="-4" fill="{t.A2}" opacity="0" class="mono">{escape(txt)}'
                 f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{a + .0001:.4f};{b:.4f};{b + .0001:.4f};1" dur="{dcyc}s" repeatCount="indefinite"/></text>')
    o.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{.012 * frames:.4f};{.012 * frames + .001:.4f};1" dur="{dcyc}s" repeatCount="indefinite"/>'
             f'<g><text x="44" y="178" font-size="104" font-weight="800" letter-spacing="-4" fill="url(#aurora)" filter="url(#glow)" opacity=".75">{NAME}</text>'
             f'<text x="44" y="178" font-size="104" font-weight="800" letter-spacing="-4" fill="url(#aurora)">{NAME}</text>'
             f'<animate attributeName="opacity" values="1;1;.55;1;.72;1;.9;1" keyTimes="0;.5;.52;.54;.56;.58;.6;1" dur="9s" repeatCount="indefinite"/></g></g>')
    cyc = 4.2 * len(ROLES)
    for i, r in enumerate(ROLES):
        a, b = i / len(ROLES), (i + 1) / len(ROLES)
        kt = f"0;{a:.3f};{a + .03:.3f};{b - .04:.3f};{b - .01:.3f};1" if i else f"0;0;.03;{b - .04:.3f};{b - .01:.3f};1"
        o.append(f'<text x="50" y="216" font-size="{t.T_TITLE + 2}" fill="{ink}" opacity="0">{escape(r)}'
                 f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{cyc}s" repeatCount="indefinite"/></text>')

    # on-air sign: am I coding right now?
    kind, txt = onair
    sw = len(txt) * 7.4 + 26
    col = {"live": t.BEACON[0], "warm": t.A3, "off": t.TEXT3}[kind]
    o.append(f'<g transform="translate(50,234)">'
             f'<rect width="{sw:.0f}" height="24" rx="12" fill="{t.CANVAS}" fill-opacity=".72" stroke="{col}" stroke-width="1.4"'
             + (' filter="url(#glow)"' if kind == "live" else "") + '/>'
             f'<text x="13" y="16.5" class="mono" font-size="11.5" font-weight="700" letter-spacing="1" fill="{col}">{escape(txt)}</text>'
             + ('<animate attributeName="opacity" values="1;.55;1" dur="1.6s" repeatCount="indefinite"/>' if kind == "live" else "")
             + '</g>')

    # live sky chip
    o.append(f'<text x="{W - 26}" y="34" class="mono" font-size="10.5" letter-spacing="1.5" text-anchor="end" fill="{ink}" opacity=".85">'
             f'<tspan fill="{t.GREEN}">●</tspan> {escape(sky.label(s))}</text>')

    # status line
    o.append(f'<circle cx="30" cy="{H - 17}" r="3.5" fill="{t.GREEN}"><animate attributeName="opacity" values="1;.25;1" dur="2.4s" repeatCount="indefinite"/></circle>')
    o.append(f'<text x="42" y="{H - 13}" class="mono" font-size="11" fill="{t.TEXT2}">last push {escape(last["name"] if len(last["name"]) <= 30 else last["name"][:29] + "…")} ({last_ago}) &#183; {streak_txt} &#183; {chrono}, peak {peak:02d}:00</text>')
    o.append("</g>")
    o.append(t.card_border(W, H, 18))
    o.append("</svg>")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print(f"wrote {OUT}: sky {ph}/{s['desc']}, on-air {onair[0]}, {nw} buildings, tallest {max(tot)} commits/wk, {ncars} cars, {chrono} peak {peak}h, streak {cur}, {sum(len(x) for x in o) // 1024} KB")


if __name__ == "__main__":
    main()
