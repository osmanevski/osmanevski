#!/usr/bin/env python3
"""Render the profile README cards as static SVGs into assets/.

Replaces the public github-readme-stats / activity-graph deployments, which
went offline. Uses only public data. Token: $GITHUB_TOKEN or `gh auth token`.
"""
import json, os, subprocess, sys, urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

USER = "osmanevski"
PINS = ["Odaxium", "IndyMAT", "Charger-Simulator", "PhotoDesk"]
OUT = Path(__file__).resolve().parent.parent / "assets"

BG, BORDER, TITLE, TEXT, MUTED, LINE, POINT = "#0d1117", "#30363d", "#58a6ff", "#c9d1d9", "#8b949e", "#1f6feb", "#a5d6ff"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Sans-Serif"
LANG_COLORS = {"Rust": "#dea584", "Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
               "Swift": "#F05138", "HTML": "#e34c26", "CSS": "#663399", "Shell": "#89e051",
               "MATLAB": "#e16737", "C": "#555555", "C++": "#f34b7d", "Go": "#00ADD8", "Svelte": "#ff3e00",
               "Vue": "#41b883", "Objective-C": "#438eff", "Kotlin": "#A97BFF", "Dockerfile": "#384d54"}


def token():
    t = os.environ.get("GITHUB_TOKEN")
    return t or subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def api(path, query=None):
    url = "https://api.github.com/" + ("graphql" if query else path)
    data = json.dumps({"query": query}).encode() if query else None
    req = urllib.request.Request(url, data=data, headers={
        "Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json", "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def wrap(text, width, lines):
    words, out, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1].rstrip() + "…"
    return out


def pin(repo):
    r = api(f"repos/{USER}/{repo}")
    if r["private"]:
        raise SystemExit(f"{repo} is private; refusing to render")
    desc = wrap(r.get("description") or "", 58, 3)
    lang = r.get("language") or ""
    y = 65 + 18 * 3 + 12  # fixed 3-line description slot so side-by-side cards align
    h = y + 22
    desc_svg = "".join(f'<tspan x="25" dy="{0 if i == 0 else 18}">{escape(l)}</tspan>' for i, l in enumerate(desc))
    lang_svg = (f'<circle cx="31" cy="{y - 4}" r="6" fill="{LANG_COLORS.get(lang, MUTED)}"/>'
                f'<text x="43" y="{y}" class="m">{escape(lang)}</text>') if lang else ""
    sx = 43 + 8 * len(lang) + 25 if lang else 25
    star = (f'<g transform="translate({sx},{y - 13})" fill="{MUTED}"><path d="M8 .25a.75.75 0 01.673.418l1.882 3.815 4.21.612a.75.75 0 01.416 1.279l-3.046 2.97.719 4.192a.75.75 0 01-1.088.791L8 12.347l-3.766 1.98a.75.75 0 01-1.088-.79l.72-4.194L.818 6.374a.75.75 0 01.416-1.28l4.21-.611L7.327.668A.75.75 0 018 .25z"/></g>'
            f'<text x="{sx + 21}" y="{y}" class="m">{r["stargazers_count"]}</text>')
    fx = sx + 21 + 10 * len(str(r["stargazers_count"])) + 15
    fork = (f'<g transform="translate({fx},{y - 13})" fill="{MUTED}"><path d="M5 3.25a.75.75 0 11-1.5 0 .75.75 0 011.5 0zm0 2.122a2.25 2.25 0 10-1.5 0v.878A2.25 2.25 0 005.75 8.5h1.5v2.128a2.251 2.251 0 101.5 0V8.5h1.5a2.25 2.25 0 002.25-2.25v-.878a2.25 2.25 0 10-1.5 0v.878a.75.75 0 01-.75.75h-4.5A.75.75 0 015 6.25v-.878zm3.75 7.378a.75.75 0 11-1.5 0 .75.75 0 011.5 0zm3-8.75a.75.75 0 100-1.5.75.75 0 000 1.5z"/></g>'
            f'<text x="{fx + 21}" y="{y}" class="m">{r["forks_count"]}</text>')
    repo_icon = f'<g transform="translate(25,22)" fill="{TITLE}"><path d="M2 2.5A2.5 2.5 0 014.5 0h8.75a.75.75 0 01.75.75v12.5a.75.75 0 01-.75.75h-2.5a.75.75 0 110-1.5h1.75v-2h-8a1 1 0 00-.714 1.7.75.75 0 01-1.072 1.05A2.495 2.495 0 012 11.5v-9zm10.5-1V9h-8c-.356 0-.694.074-1 .208V2.5a1 1 0 011-1h8zM5 12.25v3.25a.25.25 0 00.4.2l1.45-1.087a.25.25 0 01.3 0L8.6 15.7a.25.25 0 00.4-.2v-3.25a.25.25 0 00-.25-.25h-3.5a.25.25 0 00-.25.25z"/></g>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="{h}" viewBox="0 0 400 {h}" role="img" aria-label="{escape(repo)}">
<style>.t{{font:600 18px {FONT};fill:{TITLE}}}.d{{font:400 13px {FONT};fill:{TEXT}}}.m{{font:400 13px {FONT};fill:{TEXT}}}</style>
<rect x="0.5" y="0.5" width="399" height="{h - 1}" rx="4.5" fill="{BG}" stroke="{BORDER}"/>
{repo_icon}<text x="50" y="38" class="t">{escape(r["name"])}</text>
<text x="25" y="65" class="d">{desc_svg}</text>
{lang_svg}{star}{fork}
</svg>
'''


def top_langs(n=6):
    q = '{user(login:"%s"){repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}' % USER
    totals, colors = {}, {}
    for node in api("", q)["data"]["user"]["repositories"]["nodes"]:
        for e in node["languages"]["edges"]:
            name = e["node"]["name"]
            totals[name] = totals.get(name, 0) + e["size"]
            colors[name] = e["node"]["color"] or MUTED
    top = sorted(totals.items(), key=lambda kv: -kv[1])[:n]
    s = sum(v for _, v in top) or 1
    bar, x = [], 25.0
    for name, v in top:
        w = 250 * v / s
        bar.append(f'<rect x="{x:.2f}" y="55" width="{w:.2f}" height="8" fill="{colors[name]}"/>')
        x += w
    legend = []
    for i, (name, v) in enumerate(top):
        lx, ly = 25 + (i % 2) * 140, 90 + (i // 2) * 25
        legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{colors[name]}"/>'
                      f'<text x="{lx + 16}" y="{ly}" class="l">{escape(name)} {100 * v / s:.1f}%</text>')
    h = 90 + 25 * ((len(top) + 1) // 2)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="{h}" viewBox="0 0 300 {h}" role="img" aria-label="Top languages">
<style>.t{{font:600 18px {FONT};fill:{TITLE}}}.l{{font:400 11px {FONT};fill:{TEXT}}}</style>
<rect x="0.5" y="0.5" width="299" height="{h - 1}" rx="4.5" fill="{BG}" stroke="{BORDER}"/>
<text x="25" y="35" class="t">Most Used Languages</text>
<clipPath id="c"><rect x="25" y="55" width="250" height="8" rx="4"/></clipPath><g clip-path="url(#c)">{"".join(bar)}</g>
{"".join(legend)}
</svg>
'''


def activity(days=31):
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}' % USER
    weeks = api("", q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    pts = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]][-days:]
    W, H, L, R, T, B = 1200, 360, 70, 30, 70, 50
    mx = max(1, max(c for _, c in pts))
    step = (W - L - R) / max(1, len(pts) - 1)
    xy = [(L + i * step, T + (H - T - B) * (1 - c / mx)) for i, (_, c) in enumerate(pts)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    area = f"{L},{H - B} {line} {xy[-1][0]:.1f},{H - B}"
    grid, labels = [], []
    for k in range(5):
        v = mx * k / 4
        y = T + (H - T - B) * (1 - k / 4)
        grid.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W - R}" y2="{y:.1f}" stroke="{BORDER}" stroke-dasharray="3 4"/>')
        labels.append(f'<text x="{L - 12}" y="{y + 4:.1f}" text-anchor="end" class="a">{round(v)}</text>')
    for i, (d, _) in enumerate(pts):
        if i % 3 == 0 or i == len(pts) - 1:
            labels.append(f'<text x="{xy[i][0]:.1f}" y="{H - B + 22}" text-anchor="middle" class="a">{int(d[8:])}</text>')
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{POINT}"/>' for x, y in xy)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution activity">
<style>.t{{font:600 22px {FONT};fill:{TITLE}}}.a{{font:400 13px {FONT};fill:{TEXT}}}</style>
<rect width="{W}" height="{H}" fill="{BG}"/>
<text x="{W / 2}" y="40" text-anchor="middle" class="t">Contribution activity</text>
{"".join(grid)}<polygon points="{area}" fill="{LINE}" fill-opacity="0.35"/>
<polyline points="{line}" fill="none" stroke="{LINE}" stroke-width="2.5"/>{dots}{"".join(labels)}
</svg>
'''


def main():
    OUT.mkdir(exist_ok=True)
    for repo in PINS:
        (OUT / f"pin-{repo}.svg").write_text(pin(repo))
    (OUT / "top-langs.svg").write_text(top_langs())
    (OUT / "activity.svg").write_text(activity())
    print("rendered", len(PINS) + 2, "cards into", OUT)


if __name__ == "__main__":
    sys.exit(main())
