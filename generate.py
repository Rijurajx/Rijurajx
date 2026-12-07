#!/usr/bin/env python3
"""Generate the GitHub profile SVGs (top, 6 clickable project rows, bottom). Standard library only."""
import argparse, datetime as dt, html, json, math, os, random, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
USER = 'Rijurajx'
PALETTES = {
    'dark': dict(bg='#101112', ink='#ecece8', soft='#a6a8a7', muted='#757a7c', line='#34383a', faint='#222628'),
    'light': dict(bg='#f9f8f5', ink='#202222', soft='#515657', muted='#686e6e', line='#c9ccca', faint='#e6e5e0'),
}
PROJECTS = [
    ('void', 'VOID', 'Context-aware research workspace', 'https://github.com/Rijurajx/void'),
    ('lanthorn', 'LANTHORN', 'Knowledge, explored by lamplight', 'https://github.com/Rijurajx/lanthorn'),
    ('prapti', 'PRAPTI', 'Entitlement discovery for citizens', 'https://github.com/Rijurajx/prapti'),
    ('sentinel', 'SENTINEL', 'Financial threat intelligence', 'https://github.com/Rijurajx/Sentinel'),
    ('safepay', 'SAFEPAY', 'Secure payment & fraud protection', 'https://github.com/Rijurajx/SafePay'),
    ('scenesetu', 'SCENESETU', 'AI content ops & campaign engine', 'https://github.com/Rijurajx/scenesetu'),
]

def fetch(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'observatory-profile', 'X-GitHub-Api-Version': '2022-11-28'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com' + path, headers=headers), timeout=25) as response:
        return json.load(response)

def get_stats():
    u = fetch('/users/' + USER)
    stars = 0
    for page in range(1, 101):
        repos = fetch(f'/users/{USER}/repos?type=owner&per_page=100&page={page}')
        stars += sum(r['stargazers_count'] for r in repos if not r['fork'] and not r['private'])
        if len(repos) < 100:
            break
    else:
        raise RuntimeError('Repository pagination exceeded limit')
    return {'repos': u['public_repos'], 'followers': u['followers'], 'stars': stars, 'as_of': dt.datetime.now(dt.timezone.utc).date().isoformat()}

def _text(c, x, y, s, size=15, fill='ink', weight=400, anchor='start', mono=True, extra=''):
    family = 'ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace' if mono else 'Arial, Helvetica, sans-serif'
    return f'<text x="{x}" y="{y}" fill="{c[fill]}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{html.escape(str(s))}</text>'

def _line(c, x1, y1, x2, y2, color='line', dash=''):
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{c[color]}" stroke-width="1" {dash}/>'

def _circle(c, x, y, r, color='ink', opacity=1):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c[color]}" opacity="{opacity}"/>'

def render_top(theme):
    c = PALETTES[theme]; a = []
    add = a.append
    text = lambda *args, **kw: add(_text(c, *args, **kw))
    line = lambda *args, **kw: add(_line(c, *args, **kw))
    circle = lambda *args, **kw: add(_circle(c, *args, **kw))

    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 428" width="960" height="428" role="img" aria-labelledby="title desc">')
    add('<title id="title">Riju Raj Datta — The Observatory</title><desc id="desc">Software engineer exploring intelligent systems, trustworthy infrastructure and human experiences.</desc>')
    add(f'<rect x="0.5" y="0.5" width="959" height="427" rx="12" fill="{c["bg"]}" stroke="{c["line"]}"/>')
    circle(28, 29, 4); text(43, 34, 'THE OBSERVATORY', 14, weight=700); text(932, 34, 'PERSONAL SYSTEM / @RIJURAJX', 12, 'soft', anchor='end'); line(24, 51, 936, 51)

    # Procedural ASCII Saturn with shaded planet bands and orbiting rings.
    cx, cy = 215, 228
    tilt = 0.23
    tilt_deg = math.degrees(tilt)
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)
    random.seed(71)
    glyphs = '.:·+*o#@'
    planet_r = 48.0

    for j in range(-9, 10):
        for i in range(-13, 14):
            px = i * 3.8; py = j * 5.2
            rr = math.hypot(px, py)
            if rr > planet_r - 1.5:
                continue
            pY = -px * sin_t + py * cos_t
            z = math.sqrt(max(0.0, planet_r * planet_r - rr * rr)) / planet_r
            light = max(0.15, 0.55 * z + 0.35 * (-px / planet_r) + 0.25 * (-py / planet_r))
            band = 0.72 + 0.28 * math.cos(pY * 0.28)
            val = min(0.98, light * band)
            idx = min(7, max(0, int(val * 7.5)))
            op = min(0.95, 0.28 + val * 0.70)
            text(round(cx + px, 2), round(cy + py, 2), glyphs[idx], 8.5, 'ink', weight=400, anchor='middle', extra=f'opacity="{op:.2f}"')

    for j in range(44):
        for i in range(68):
            x = (i - 33.5) * 5.35; y = (j - 21.5) * 7.1
            X = x * cos_t + y * sin_t; Y = -x * sin_t + y * cos_t
            disk = math.hypot(X, Y / 0.37)
            if disk < 64 or disk > 165 or (115 <= disk <= 123):
                continue
            inner_ring = math.exp(-((disk - 90) / 19) ** 2) * 0.95
            outer_ring = math.exp(-((disk - 140) / 16) ** 2) * 0.75
            theta = math.atan2(Y / 0.37, X)
            clump = 0.65 + 0.35 * math.sin(theta * 3.0 + disk * 0.14)
            v = max(inner_ring, outer_ring) * clump
            if v < 0.11 or random.random() > min(0.99, v * 2.1):
                continue
            idx = min(7, max(0, int(v * 8)))
            op = min(0.96, 0.32 + v * 0.68)
            rx = disk; ry = disk * 0.37
            dur = 7.5 + (disk - 64.0) * 0.11
            x0 = cx + rx * cos_t; y0 = cy + rx * sin_t
            x1 = cx - rx * cos_t; y1 = cy - rx * sin_t
            t_norm = theta if theta >= 0 else theta + 2 * math.pi
            begin = -(t_norm / (2 * math.pi)) * dur
            path = f'M {x0:.2f},{y0:.2f} A {rx:.2f},{ry:.2f} {tilt_deg:.2f} 0 1 {x1:.2f},{y1:.2f} A {rx:.2f},{ry:.2f} {tilt_deg:.2f} 0 1 {x0:.2f},{y0:.2f}'
            add(f'<text x="0" y="0" fill="{c["ink"]}" font-family="ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace" font-size="9.5" font-weight="400" text-anchor="middle" opacity="{op:.2f}">{html.escape(glyphs[idx])}<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/>')
            if ry < planet_r:
                add(f'<animate attributeName="opacity" values="{op:.2f};{op:.2f};0;0;{op:.2f};{op:.2f}" keyTimes="0;0.56;0.67;0.83;0.94;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>')
            add('</text>')

    add(f'<circle cx="{cx}" cy="{cy-3}" r="107" fill="none" stroke="{c["line"]}" stroke-dasharray="2 8"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy-3}" to="360 {cx} {cy-3}" dur="48s" repeatCount="indefinite"/></circle>')
    line(40, 92, 72, 92); line(40, 92, 40, 111); line(390, 92, 358, 92); line(390, 92, 390, 111)
    line(40, 355, 72, 355); line(40, 355, 40, 336); line(390, 355, 358, 355); line(390, 355, 390, 336)
    text(51, 112, 'FIG. 01', 11, 'muted'); text(379, 343, 'NOT TO SCALE', 10, 'muted', anchor='end')
    text(215, 378, 'SINGULARITY / STUDY IN CURIOSITY', 11, 'soft', anchor='middle')
    line(412, 78, 412, 385)
    text(438, 96, '01 / THE OBSERVER', 12, 'muted', weight=700)
    text(435, 143, 'Riju Raj Datta', 46, weight=700, mono=False)
    text(438, 174, 'Software engineer. Systems builder.', 18, 'soft', mono=False)
    text(438, 213, 'I build to understand.', 25, weight=700, mono=False)
    for y, s in [(242, 'From lunar terrain to financial fraud, from'), (264, 'public services to intelligent agents — I follow'), (286, 'questions across domains and turn them into systems.')]:
        text(438, y, s, 17, 'soft', mono=False)
    text(438, 320, 'INTERESTS', 11, 'muted', weight=700)
    text(438, 340, 'AI systems / computational problems / product design', 14, 'ink', mono=False)
    text(438, 366, 'India  ·  CSE  ·  Engineering beyond the prototype', 12, 'soft')
    line(24, 395, 936, 395)
    text(28, 416, '02 / FIELD EXPERIMENTS', 12, 'muted', weight=700)
    text(932, 416, 'SELECTED WORK', 11, 'muted', anchor='end')
    add('</svg>')
    return '\n'.join(a) + '\n'

def render_project(theme, idx, slug, name, desc, url):
    c = PALETTES[theme]
    a = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 36" width="960" height="36" role="img" aria-label="{html.escape(name)} — {html.escape(desc)}">',
        f'<rect x="0.5" y="0.5" width="959" height="35" rx="8" fill="{c["bg"]}" stroke="{c["line"]}"/>',
        _text(c, 28, 22, f'{idx+1:02}', 11, 'muted'),
        _text(c, 64, 22, name, 13, 'ink', weight=700),
        _text(c, 220, 22, desc, 14, 'soft', mono=False),
        _text(c, 932, 22, f'github.com/Rijurajx/{url.rsplit("/", 1)[-1]}  ↗', 11, 'muted', anchor='end'),
        '</svg>',
    ]
    return '\n'.join(a) + '\n'

def render_bottom(theme, stats):
    c = PALETTES[theme]; a = []
    add = a.append
    text = lambda *args, **kw: add(_text(c, *args, **kw))
    line = lambda *args, **kw: add(_line(c, *args, **kw))

    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 156" width="960" height="156" role="img" aria-label="Public GitHub Telemetry">')
    add(f'<rect x="0.5" y="0.5" width="959" height="155" rx="12" fill="{c["bg"]}" stroke="{c["line"]}"/>')
    text(28, 28, '03 / PUBLIC GITHUB TELEMETRY', 12, 'muted', weight=700)
    text(932, 28, 'SNAPSHOT / ' + stats['as_of'], 11, 'muted', anchor='end')
    for x, key, label in [(28, 'repos', 'PUBLIC REPOSITORIES'), (345, 'followers', 'FOLLOWERS'), (662, 'stars', 'STARS EARNED*')]:
        v = stats.get(key)
        text(x, 64, '—' if v is None else f'{v:,}', 31, weight=700)
        text(x, 85, label, 12, 'soft')
    line(324, 41, 324, 89); line(641, 41, 641, 89)
    text(28, 104, '* Owned, non-fork public repositories. Unavailable values shown as —.', 10, 'muted')
    line(24, 116, 936, 116)
    text(28, 137, 'THE WORK IS NEVER FINISHED.', 12, weight=700)
    text(932, 137, 'OBSERVE / MODEL / BUILD / REPEAT', 11, 'soft', anchor='end')
    add('</svg>')
    return '\n'.join(a) + '\n'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--offline', action='store_true', help='Use local snapshot; do not call GitHub')
    args = parser.parse_args()
    snapshot = ROOT / 'assets' / 'stats.json'
    stats = json.loads(snapshot.read_text()) if args.offline else get_stats()
    assets = ROOT / 'assets'
    for theme in PALETTES:
        (assets / f'observatory-top-{theme}.svg').write_text(render_top(theme), encoding='utf-8')
        for idx, (slug, name, desc, url) in enumerate(PROJECTS):
            (assets / f'observatory-{slug}-{theme}.svg').write_text(render_project(theme, idx, slug, name, desc, url), encoding='utf-8')
        (assets / f'observatory-bottom-{theme}.svg').write_text(render_bottom(theme, stats), encoding='utf-8')
    snapshot.write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()
