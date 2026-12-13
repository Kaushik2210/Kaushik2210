"""A manga skyline for the README, using the same weekly data as the original header."""
from random import Random


def skyline(weeks):
    rng = Random(2210)
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    peak = max(totals, default=0) or 1
    pitch = 1080 / max(1, len(weeks))
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 288" role="img">
<title>Bengaluru • {sum(totals):,} contributions over the past year</title>
<style>
.sky {{ fill:#fff }} .ink {{ fill:#080808 }}
@media (prefers-color-scheme:dark) {{ .sky {{ fill:#d8d8d8 }} }}
@media (prefers-reduced-motion:no-preference) {{
  .train {{ animation:arrive 4.4s cubic-bezier(.2,.5,.16,1) both }}
  @keyframes arrive {{ from {{transform:translateX(-800px)}} to {{transform:translateX(0)}} }}
}}
</style>
<defs>
  <pattern id="tone" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9"/></pattern>
  <pattern id="windows" width="6" height="8" patternUnits="userSpaceOnUse"><path stroke="#ccc" stroke-width="2" d="M1 2h3"/></pattern>
  <pattern id="glass" width="32" height="20" patternUnits="userSpaceOnUse"><path d="M2 9h19v11H2zM24 7h6v13h-6z"/></pattern>
  <g id="coach"><rect width="162" height="28" fill="white" stroke="black" stroke-width="3"/>
  <rect width="160" height="18" fill="url(#glass)"/><path stroke="#e60012" stroke-width="4" d="M0 21H161"/></g>
</defs>
<path class="sky" d="M0 0H1080V288H0z"/>
<circle cx="854" cy="115" r="100" fill="#eb0012"/>
<path fill="url(#tone)" d="M0 165L1080 90V225H0z"/>
<g font-family="Arial, Helvetica, sans-serif" font-weight="900" class="ink">
<text x="19" y="72" font-size="76" letter-spacing="-3">{sum(totals):,}</text>
<text x="22" y="105" font-size="24" letter-spacing="1">CONTRIBUTIONS / YEAR</text>
</g>"""]
    for i, week in enumerate(weeks):
        n = totals[i]
        height = 10 + int((n / peak) ** .5 * 100)
        x, y = round(i * pitch), 222 - height
        width = round((i + 1) * pitch) - x - 1
        out.append(f'<g transform="translate({x} {y})"><title>Week of {week["contributionDays"][0]["date"]}: {n}</title>')
        if n == peak:
            out.append('<path d="M5 0L9 -61L13 0M1 -17H17M4 -29H14" stroke="black" stroke-width="2"/><circle fill="#df0012" cx="9" cy="-63" r="4"/>')
        elif n and rng.random() < .6:
            out.append(f'<path d="M4 0v-6h9v6M10 0v-{rng.randint(9, 25)}" stroke="black" stroke-width="2"/>')
        out.append(f'<rect width="{width}" height="{height}" fill="{"#c30012" if n == peak else "#080808"}"/>')
        if n:
            out.append(f'<rect x="2" y="4" width="{width-5}" height="{height-5}" fill="url(#windows)" opacity="{rng.choice([.35,.6,.9])}"/>')
        out.append('</g>')
    out.append("""<path stroke="black" stroke-width="2" fill="none" d="M0 117Q300 197 576 100T1080 116M0 128Q300 197 576 108T1080 124"/>
<path d="M0 220H1080V288H0z"/>
<g transform="translate(0 193)"><g class="train">
<use href="#coach" x="-75"/><use href="#coach" x="90"/><use href="#coach" x="255"/><use href="#coach" x="420"/>
<path d="M585 0H717Q735 0 759 24L757 28H585Z" fill="white" stroke="black" stroke-width="3"/>
<path d="M589 6H731L744 17H589Z"/><path stroke="#ed0012" stroke-width="4" d="M585 21H750"/>
</g></g>
<path stroke="#ed0012" stroke-width="4" d="M0 226H1080"/>
<text x="23" y="267" font-family="monospace" fill="white" font-weight="bold" font-size="25" letter-spacing="3">BLR / 2210</text>
<text x="1056" y="267" text-anchor="end" font-family="monospace" fill="white" font-size="25">ONE TOWER PER WEEK</text>
</svg>""")
    return "\n".join(out)
