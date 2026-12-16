"""Generate the self-hosted SVG cards used by the profile README.

Writes into assets/:
  stats-{dark,light}.svg        at-a-glance numbers + languages
  activity-{dark,light}.svg     contribution heatmap + streaks
  stack-{dark,light}.svg        toolbox
  cards/<repo>-{dark,light}.svg one card per featured project

Run without arguments to collect live data from the GitHub API
(GITHUB_TOKEN enables the contribution calendar), or pass a JSON file
with previously collected data to render offline.
"""
import datetime as dt
import json
import re
import os
import pathlib
import sys
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "JImmyB0nes")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Inter',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',ui-monospace,SFMono-Regular,Consolas,monospace"

LANG_COLORS = {
    "Python": "#3572A5", "C#": "#178600", "TypeScript": "#3178c6", "JavaScript": "#f1e05a",
    "PHP": "#4F5D95", "Shell": "#89e051", "HTML": "#e34c26", "CSS": "#663399", "Kotlin": "#A97BFF",
    "Java": "#b07219", "Go": "#00ADD8", "Rust": "#dea584", "C++": "#f34b7d", "C": "#555555",
    "Dockerfile": "#384d54", "PowerShell": "#5391FE", "Vue": "#41b883", "Swift": "#F05138",
}
SKIP_LANGS = {"HTML", "CSS", "Dockerfile", "Makefile", "Batchfile", "Inno Setup", "NSIS"}

THEMES = {
    "dark": dict(
        bg="#0d1117", bg2="#111827", line="#262c36", title="#e6edf3", text="#8b949e", muted="#6e7681",
        label="#58a6ff", track="#1b222c", chip="#161b22",
        heat=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"], glow=0.22,
    ),
    "light": dict(
        bg="#ffffff", bg2="#f6f8fa", line="#d8dee4", title="#1f2328", text="#59636e", muted="#818b98",
        label="#0969da", track="#eef1f4", chip="#f6f8fa",
        heat=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"], glow=0.14,
    ),
}

# Featured projects, rendered as cards. Text is curated; numbers come from the API.
PROJECTS = [
    dict(repo="Envertech_local", title="Envertech_local", kind="SOLAR · HOME ASSISTANT", accent="#f5c518", icon="sun",
         desc="Local integration for Envertech microinverters: real-time power, yield and grid data over LAN. No cloud, no account.",
         tags=["Python", "HACS", "Reverse-engineered TCP"]),
    dict(repo="TILageMonitor", title="TI-Lage Monitor", kind="HEALTHCARE IT · WINDOWS", accent="#3fb950", icon="pulse",
         desc="Tray app for gematik TI: live connector status (RISE, secunet, KoCoBox), card, PIN and VPN indicators with 14-day history.",
         tags=["C#", "Windows tray", "In production"]),
    dict(repo="SecureChat-App", title="SecureChat · Enigma 3", kind="PRIVACY · E2EE", accent="#a371f7", icon="shield",
         desc="Desktop and Android client for self-hosted SecureChat: end-to-end encrypted messages, calls and rooms you fully own.",
         tags=["Electron", "Capacitor", "Self-hosted"]),
    dict(repo="OpenGym-HomeAssistant", title="OpenGym for HA", kind="FITNESS · HOME ASSISTANT", accent="#58a6ff", icon="bolt",
         desc="Webhooks, sensors and services that turn workouts into smart-home triggers. Training data belongs in your dashboards.",
         tags=["Python", "HACS", "Webhooks"]),
]

# Further projects, rendered as compact cards. Any other public repo found by the API
# is added automatically with its GitHub description.
EXTRAS = [
    dict(repo="envertech_solar", title="envertech_solar", kind="SOLAR · CLOUD COMPANION", accent="#f5c518", icon="cloud",
         desc="Production, income and CO₂ savings from the Envertech Solar Portal, wired into your energy dashboard."),
    dict(repo="opnsense-theme-jimmybones", title="OPNsense Theme JimmyBones", kind="FIREWALL · OPNSENSE PLUGIN", accent="#ff6a33", icon="palette",
         desc="Modern dark and light theme for the OPNsense web GUI: live stats, colour-coded firewall rules and a phone layout."),
    dict(repo="OVH-DynHost-Updater", title="OVH-DynHost-Updater", kind="WINDOWS SERVER · DNS", accent="#3fb950", icon="globe",
         desc="Keeps an OVH DynHost record in sync with your public IPv4 every 10 minutes. Credentials stored AES-256 encrypted."),
    dict(repo="KeePass-DarkMode", title="KeePass-DarkMode", kind="WINDOWS · C# PLUGIN", accent="#58a6ff", icon="key",
         desc="Dark theme and full colour customisation for KeePass 2. Password managers shouldn't burn retinas at 2 AM."),
    dict(repo="TI-Monitor-Card", title="TI-Monitor-Card", kind="HOME ASSISTANT · DASHBOARD", accent="#3fb950", icon="pulse",
         desc="Lovelace dashboard cards that bring TI-Monitor and TI-Monitor Praxen status into Home Assistant."),
    dict(repo="TI-Monitor", title="TI-Monitor", kind="LEGACY · HEALTHCARE IT", accent="#8b949e", icon="pulse",
         desc="Predecessor of TI-Lage Monitor with the same connector monitoring core, kept for reference and old installs."),
]
SKIP_REPOS = {USER.lower()}

STACK = [
    ("LANGUAGES", [("Python", "#3572A5"), ("C#", "#178600"), ("TypeScript", "#3178c6"), ("PHP", "#4F5D95")]),
    ("HOME & ENERGY", [("Home Assistant", "#41BDF5"), ("MQTT", "#a371f7"), ("Node-RED", "#e5484d"), ("Grafana", "#F46800")]),
    ("INFRASTRUCTURE", [("Linux", "#f5c518"), ("Docker", "#2496ED"), ("Proxmox", "#E57000"), ("OPNsense", "#d9480f"), ("Cloudflare", "#F38020")]),
]


# ---------------------------------------------------------------- data

def api(path, method="GET", body=None):
    request = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats",
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def paged(path):
    page = 1
    while True:
        batch = api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        if not batch:
            return
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def collect():
    user = api(f"/users/{USER}")
    owned = [r for r in paged(f"/users/{USER}/repos?type=owner") if not r["fork"] and not r.get("private")]
    repos = [r for r in owned if not r["archived"]]
    languages, downloads, projects = {}, 0, {}
    for repo in owned:
        if not repo["archived"]:
            for name, size in api(f"/repos/{repo['full_name']}/languages").items():
                if name not in SKIP_LANGS:
                    languages[name] = languages.get(name, 0) + size
        releases = list(paged(f"/repos/{repo['full_name']}/releases"))
        repo_downloads = sum(a.get("download_count", 0) for r in releases for a in r.get("assets", []))
        if not repo["archived"]:
            downloads += repo_downloads
        published = [r for r in releases if not r.get("draft") and not r.get("prerelease")]
        projects[repo["name"].lower()] = {
            "stars": repo["stargazers_count"],
            "downloads": repo_downloads,
            "version": published[0]["tag_name"] if published else None,
            "pushed": repo.get("pushed_at"),
            "name": repo["name"],
            "description": repo.get("description") or "",
            "language": repo.get("language"),
            "archived": repo["archived"],
        }

    calendar = None
    if TOKEN:
        try:
            query = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{"
                     "totalContributions weeks{contributionDays{date contributionCount}}}}}}")
            data = api("/graphql", "POST", {"query": query, "variables": {"login": USER}})
            cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            calendar = {
                "total": cal["totalContributions"],
                "weeks": [[[d["date"], d["contributionCount"]] for d in w["contributionDays"]] for w in cal["weeks"]],
            }
        except (urllib.error.URLError, KeyError, TypeError):
            calendar = None

    return {
        "stars": sum(r["stargazers_count"] for r in repos),
        "repos": len(repos),
        "followers": user.get("followers", 0),
        "downloads": downloads,
        "contributions": calendar["total"] if calendar else None,
        "languages": languages,
        "projects": projects,
        "calendar": calendar,
        "generated": dt.date.today().isoformat(),
        "achievements": fetch_achievements(),
    }


ACHIEVEMENT_INFO = {
    "pull-shark": "merged pull requests",
    "starstruck": "repository stars",
    "quickdraw": "closed an issue or PR within 5 minutes",
    "yolo": "merged a PR without review",
    "pair-extraordinaire": "co-authored merged PRs",
    "galaxy-brain": "accepted discussion answers",
    "public-sponsor": "sponsors open source",
    "arctic-code-vault-contributor": "code in the 2020 Arctic Code Vault",
    "heart-on-your-sleeve": "reacted with ❤️",
    "open-sourcerer": "PRs merged in many repositories",
}
ACHIEVEMENTS_CACHE = OUT / "achievements.json"


def fetch_achievements():
    """GitHub has no achievements API, so read them from the public profile page.

    Falls back to the last known list when the page cannot be read or parsed.
    """
    cached = json.loads(ACHIEVEMENTS_CACHE.read_text()) if ACHIEVEMENTS_CACHE.exists() else []
    try:
        req = urllib.request.Request(f"https://github.com/{USER}?tab=achievements",
                                     headers={"User-Agent": "Mozilla/5.0 profile-stats"})
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode("utf-8", "replace")
    except urllib.error.URLError:
        return cached
    found = {}
    for block in re.findall(r'<a[^>]+href="[^"]*achievement=([a-z0-9-]+)[^"]*"[^>]*>(.*?)</a>', html, re.S):
        slug, inner = block
        name = re.search(r'alt="Achievement: ([^"]+)"', inner)
        tier = re.search(r'achievement-tier-label[^>]*>\s*x(\d+)\s*<', inner)
        if not name:
            continue
        level = int(tier.group(1)) if tier else 1
        if slug not in found or level > found[slug]["tier"]:
            found[slug] = {"slug": slug, "name": name.group(1).strip(), "tier": level}
    if not found:  # markup changed: fall back to any "Achievement: …" image plus a nearby tier label
        for m in re.finditer(r'alt="Achievement: ([^"]+)"', html):
            name = m.group(1).strip()
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            tier = re.search(r'x(\d)\s*</span>', html[m.end():m.end() + 400])
            level = int(tier.group(1)) if tier else 1
            if slug not in found or level > found[slug]["tier"]:
                found[slug] = {"slug": slug, "name": name, "tier": level}
    if not found:
        return cached
    result = sorted(found.values(), key=lambda a: (-a["tier"], a["name"]))
    ACHIEVEMENTS_CACHE.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


# ---------------------------------------------------------------- helpers

def number(value):
    if value is None:
        return "–"
    if value >= 10000:
        return f"{value / 1000:.1f}k".replace(".0k", "k")
    return f"{value:,}"


def month_year(iso):
    if not iso:
        return "–"
    d = dt.date.fromisoformat(iso[:10])
    return d.strftime("%b %Y")


def wrap(text, width):
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return lines


def text_width(s, size):
    # rough average glyph width for the sans stack, good enough for chip sizing
    return len(s) * size * 0.56


def frame(w, h, c, body, label, accent=None, glow_at=None):
    glow = ""
    if accent:
        gx, gy = glow_at or (w, 0)
        glow = (f'<radialGradient id="g" cx="{gx}" cy="{gy}" r="{max(w, h) * 0.55}" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{accent}" stop-opacity="{c["glow"]}"/>'
                f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["bg2"]}"/><stop offset="1" stop-color="{c["bg"]}"/></linearGradient>
{glow}
</defs>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="url(#bg)" stroke="{c["line"]}"/>
{f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="url(#g)"/>' if accent else ''}
<g font-family="{FONT}">
{body}
</g>
</svg>
"""


def section_label(x, y, text, c, color=None):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="11.5" font-weight="600" '
            f'letter-spacing="1.6" fill="{color or c["label"]}">{escape(text)}</text>')


ICONS = {
    "sun": '<circle cx="0" cy="0" r="5.5" fill="none" stroke="{a}" stroke-width="2"/>'
           '<g stroke="{a}" stroke-width="2" stroke-linecap="round">'
           '<line x1="0" y1="-11" x2="0" y2="-9"/><line x1="0" y1="9" x2="0" y2="11"/>'
           '<line x1="-11" y1="0" x2="-9" y2="0"/><line x1="9" y1="0" x2="11" y2="0"/>'
           '<line x1="-7.8" y1="-7.8" x2="-6.4" y2="-6.4"/><line x1="6.4" y1="6.4" x2="7.8" y2="7.8"/>'
           '<line x1="-7.8" y1="7.8" x2="-6.4" y2="6.4"/><line x1="6.4" y1="-6.4" x2="7.8" y2="-7.8"/></g>',
    "pulse": '<polyline points="-11,1 -5,1 -2,-7 2,8 5,-2 7,1 11,1" fill="none" stroke="{a}" stroke-width="2" '
             'stroke-linecap="round" stroke-linejoin="round"/>',
    "shield": '<path d="M0 -10 L8 -6.5 V0 C8 5.5 4.5 8.5 0 10.5 C-4.5 8.5 -8 5.5 -8 0 V-6.5 Z" fill="none" '
              'stroke="{a}" stroke-width="2" stroke-linejoin="round"/>'
              '<polyline points="-3.5,0.5 -0.8,3.2 4,-2.5" fill="none" stroke="{a}" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round"/>',
    "cloud": '<path d="M-6 6 H6 C9.5 6 11 3.5 11 1 C11 -2 8.5 -4 6 -3.6 C5 -7 2 -9 -1.5 -8.5 C-5 -8 -7 -5 -7 -2 '
             'C-9.5 -1.5 -11 0.5 -11 2.5 C-11 4.8 -9 6 -6 6 Z" fill="none" stroke="{a}" stroke-width="2" stroke-linejoin="round"/>',
    "key": '<circle cx="-4.5" cy="0" r="5" fill="none" stroke="{a}" stroke-width="2"/>'
           '<path d="M0.5 0 H11 M7 0 V4 M10 0 V3" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round"/>',
    "code": '<polyline points="-4,-6 -10,0 -4,6" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            '<polyline points="4,-6 10,0 4,6" fill="none" stroke="{a}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "globe": '<circle cx="0" cy="0" r="10" fill="none" stroke="{a}" stroke-width="2"/>'
             '<ellipse cx="0" cy="0" rx="4.5" ry="10" fill="none" stroke="{a}" stroke-width="2"/>'
             '<line x1="-10" y1="0" x2="10" y2="0" stroke="{a}" stroke-width="2"/>',
    "palette": '<path d="M0 -10 C-6 -10 -10 -5.5 -10 0 C-10 5.5 -5.5 10 0 10 C2 10 3 8.8 3 7.3 C3 5.4 1.6 4.6 3.2 3.4 '
               'C4.2 2.6 6 3 7.5 3 C9 3 10 1.8 10 0 C10 -5.5 5.5 -10 0 -10 Z" fill="none" stroke="{a}" stroke-width="2" '
               'stroke-linejoin="round"/><circle cx="-4.5" cy="-2" r="1.6" fill="{a}"/><circle cx="-1" cy="-6" r="1.6" fill="{a}"/>'
               '<circle cx="4" cy="-4.5" r="1.6" fill="{a}"/>',
    "bolt": '<path d="M2 -10 L-6 2 H0 L-2 10 L6 -2 H0 Z" fill="none" stroke="{a}" stroke-width="2" '
            'stroke-linejoin="round"/>',
}


# ---------------------------------------------------------------- renderers

def render_stats(stats, c):
    metrics = [
        ("Release downloads", stats["downloads"]),
        ("Stars", stats["stars"]),
        ("Public projects", stats["repos"]),
        ("Contributions, last year", stats["contributions"]),
    ]
    cells = []
    for i, (label, value) in enumerate(metrics):
        x = 32 + (i % 2) * 190
        y = 82 + (i // 2) * 74
        cells.append(
            f'<text x="{x}" y="{y}" font-size="30" font-weight="700" letter-spacing="-0.5" fill="{c["title"]}">{escape(number(value))}</text>'
            f'<text x="{x}" y="{y + 22}" font-size="13" fill="{c["text"]}">{escape(label)}</text>'
        )

    total = sum(stats["languages"].values()) or 1
    top = sorted(stats["languages"].items(), key=lambda item: item[1], reverse=True)[:6]
    shown = sum(size for _, size in top) or 1
    bar, legend, offset = [], [], 0.0
    width = 380
    for i, (name, size) in enumerate(top):
        part = size / shown * width
        color = LANG_COLORS.get(name, c["text"])
        bar.append(f'<rect x="{448 + offset:.2f}" y="66" width="{max(part - 2, 1):.2f}" height="10" fill="{color}"/>')
        offset += part
        lx = 448 + (i % 2) * 190
        ly = 112 + (i // 2) * 30
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" font-size="13" fill="{c["title"]}">{escape(name)}'
            f'<tspan fill="{c["text"]}"> {size / total * 100:.1f} %</tspan></text>'
        )
    if not top:
        legend.append(f'<text x="448" y="112" font-size="13" fill="{c["text"]}">No language data yet</text>')

    body = (
        section_label(32, 38, "AT A GLANCE", c) + section_label(448, 38, "LANGUAGES", c)
        + f'<line x1="416" y1="28" x2="416" y2="196" stroke="{c["line"]}"/>'
        + "".join(cells)
        + f'<clipPath id="bar"><rect x="448" y="66" width="{width}" height="10" rx="5"/></clipPath>'
        + f'<rect x="448" y="66" width="{width}" height="10" rx="5" fill="{c["track"]}"/>'
        + f'<g clip-path="url(#bar)">{"".join(bar)}</g>'
        + "".join(legend)
    )
    return frame(860, 220, c, body, f"GitHub statistics for {USER}")


def streaks(days):
    today = dt.date.today().isoformat()
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    rev = list(reversed(days))
    if rev and rev[0][0] >= today and rev[0][1] == 0:
        rev = rev[1:]  # today without contributions yet does not break the streak
    for _, n in rev:
        if not n:
            break
        current += 1
    return current, longest


def render_activity(stats, c):
    cal = stats.get("calendar")
    w, h = 860, 250
    if not cal:
        body = (section_label(32, 38, "ACTIVITY", c)
                + f'<text x="32" y="80" font-size="14" fill="{c["text"]}">Contribution data appears after the next workflow run.</text>')
        return frame(w, 120, c, body, "Contribution activity")

    weeks = cal["weeks"][-53:]
    days = [d for week in weeks for d in week]
    counts = sorted(n for _, n in days if n)
    def level(n):
        if not n:
            return 0
        if not counts:
            return 1
        q = [counts[int(len(counts) * p)] for p in (0.25, 0.5, 0.75)]
        return 1 + sum(n > t for t in q)

    cell, gap = 11, 3
    gy = 118
    gx = round((w - (len(weeks) * (cell + gap) - gap)) / 2)
    rects, months, last_month = [], [], None
    for wi, week in enumerate(weeks):
        for date, n in week:
            wd = (dt.date.fromisoformat(date).weekday() + 1) % 7  # Sunday = 0, like GitHub
            rects.append(f'<rect x="{gx + wi * (cell + gap)}" y="{gy + wd * (cell + gap)}" width="{cell}" height="{cell}" '
                         f'rx="2.5" fill="{c["heat"][level(n)]}"/>')
        m = dt.date.fromisoformat(week[0][0]).strftime("%b")
        if m != last_month and wi < len(weeks) - 2:
            months.append(f'<text x="{gx + wi * (cell + gap)}" y="{gy - 10}" font-size="11" fill="{c["muted"]}">{m}</text>')
            last_month = m
    if months and len(months) > 1:
        months = months[1:] if weeks[0][0][0][8:10] > "07" else months  # drop a clipped first label

    current, longest = streaks(days)
    best = max(days, key=lambda d: d[1])
    headline = [
        (number(cal["total"]), "contributions in the last year"),
        (f"{current} d", "current streak"),
        (f"{longest} d", "longest streak"),
    ]
    head = []
    x = 32
    for value, label in headline:
        head.append(f'<text x="{x}" y="70" font-size="13" fill="{c["text"]}">'
                    f'<tspan font-size="18" font-weight="700" fill="{c["title"]}">{escape(value)}</tspan>  {escape(label)}</text>')
        x += 40 + text_width(value, 18) + text_width(label, 13)

    legend_x = w - 32 - 5 * (cell + gap) - 60
    legend = [f'<text x="{legend_x}" y="{gy + 7 * (cell + gap) + 16}" font-size="11" fill="{c["muted"]}">Less</text>']
    for i, col in enumerate(c["heat"]):
        legend.append(f'<rect x="{legend_x + 30 + i * (cell + gap)}" y="{gy + 7 * (cell + gap) + 6}" width="{cell}" height="{cell}" rx="2.5" fill="{col}"/>')
    legend.append(f'<text x="{legend_x + 34 + 5 * (cell + gap)}" y="{gy + 7 * (cell + gap) + 16}" font-size="11" fill="{c["muted"]}">More</text>')
    note = (f'<text x="32" y="{gy + 7 * (cell + gap) + 16}" font-size="11" fill="{c["muted"]}">'
            f'Busiest day: {dt.date.fromisoformat(best[0]).strftime("%d %b %Y")} · {best[1]} contributions</text>') if best[1] else ""

    body = (section_label(32, 38, "ACTIVITY", c) + "".join(head) + "".join(months) + "".join(rects)
            + "".join(legend) + note)
    return frame(w, h, c, body, "Contribution activity over the last year")


def chip(x, y, label, c, dot=None, size=12.5):
    tw = text_width(label, size)
    pad = 12
    wdot = 14 if dot else 0
    width = tw + pad * 2 + wdot
    out = f'<rect x="{x}" y="{y}" width="{width:.0f}" height="26" rx="13" fill="{c["chip"]}" stroke="{c["line"]}"/>'
    if dot:
        out += f'<circle cx="{x + pad + 3}" cy="{y + 13}" r="4" fill="{dot}"/>'
    out += f'<text x="{x + pad + wdot}" y="{y + 17.5}" font-size="{size}" fill="{c["title"]}">{escape(label)}</text>'
    return out, width


def render_stack(c):
    w = 860
    col_w = (w - 64) / 3
    parts = []
    max_y = 0
    for i, (title, items) in enumerate(STACK):
        x0 = 32 + i * col_w
        parts.append(section_label(x0, 38, title, c))
        x, y = x0, 56
        for name, color in items:
            svg, width = chip(x, y, name, c, dot=color)
            if x + width > x0 + col_w - 12 and x != x0:
                x, y = x0, y + 36
                svg, width = chip(x, y, name, c, dot=color)
            parts.append(svg)
            x += width + 8
            max_y = max(max_y, y)
    h = max_y + 26 + 26
    return frame(w, int(h), c, "".join(parts), "Toolbox")


LIGHT_ACCENTS = {"#f5c518": "#9a6700", "#3fb950": "#1a7f37", "#a371f7": "#8250df", "#58a6ff": "#0969da",
                 "#8b949e": "#59636e", "#ff6a33": "#c2410c"}


def accent_for(color, c):
    return color if c["bg"] != "#ffffff" else LIGHT_ACCENTS.get(color, color)


def facts_line(d):
    facts = []
    if d.get("version"):
        facts.append(d["version"])
    if d.get("downloads"):
        facts.append(f"{number(d['downloads'])} downloads")
    if d.get("stars"):
        facts.append(f"★ {d['stars']}")
    facts.append(f"updated {month_year(d.get('pushed'))}")
    return "  ·  ".join(facts)


TIER_COLORS = {1: "#8b949e", 2: "#d08b4a", 3: "#b8c4d0", 4: "#f5c518"}
TIER_NAMES = {1: "", 2: "Bronze", 3: "Silver", 4: "Gold"}


def render_achievements(items, c):
    w = 860
    if not items:
        body = (section_label(32, 38, "ACHIEVEMENTS", c)
                + f'<text x="32" y="76" font-size="14" fill="{c["text"]}">Achievements are listed on the GitHub profile and show up here after the next workflow run.</text>')
        return frame(w, 106, c, body, "GitHub achievements")
    col_w = (w - 64 - 16) / 2
    rows = []
    for i, a in enumerate(items):
        x = 32 + (i % 2) * (col_w + 16)
        y = 58 + (i // 2) * 58
        tier = min(max(a.get("tier", 1), 1), 4)
        ring = TIER_COLORS[tier]
        initials = "".join(part[0] for part in a["name"].split()[:2]).upper()
        info = ACHIEVEMENT_INFO.get(a["slug"], "")
        tag = f"x{tier}" if tier > 1 else ""
        rows.append(
            f'<rect x="{x}" y="{y}" width="{col_w:.0f}" height="46" rx="12" fill="{c["chip"]}" stroke="{c["line"]}"/>'
            f'<circle cx="{x + 25}" cy="{y + 23}" r="14" fill="{ring}" fill-opacity="0.16" stroke="{ring}" stroke-width="2"/>'
            f'<text x="{x + 25}" y="{y + 27.5}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{ring}">{escape(initials)}</text>'
            f'<text x="{x + 50}" y="{y + 20}" font-size="14" font-weight="600" fill="{c["title"]}">{escape(a["name"])}'
            + (f'<tspan font-family="{MONO}" font-size="11.5" fill="{ring}">  {tag} {TIER_NAMES[tier]}</tspan>' if tag else "")
            + f'</text>'
            f'<text x="{x + 50}" y="{y + 36}" font-size="11.5" fill="{c["muted"]}">{escape(info)}</text>'
        )
    h = 58 + ((len(items) + 1) // 2) * 58 + 16
    body = section_label(32, 38, "ACHIEVEMENTS", c) + "".join(rows)
    return frame(w, h, c, body, "GitHub achievements: " + ", ".join(a["name"] for a in items))


def render_card(p, data, c):
    w, h = 420, 236
    a = accent_for(p["accent"], c)
    d = data.get(p["repo"].lower(), {})
    icon = ICONS[p["icon"]].replace("{a}", a)
    desc = wrap(p["desc"], 52)[:3]
    lines = "".join(f'<text x="28" y="{98 + i * 20}" font-size="13.5" fill="{c["text"]}">{escape(t)}</text>'
                    for i, t in enumerate(desc))

    tags, x = [], 28
    for t in p["tags"]:
        svg, width = chip(x, 168 - 13, t, c, size=11.5)
        if x + width > w - 28:
            break
        tags.append(svg)
        x += width + 6

    facts = []
    if d.get("version"):
        facts.append(d["version"])
    if d.get("downloads"):
        facts.append(f"{number(d['downloads'])} downloads")
    if d.get("stars"):
        facts.append(f"★ {d['stars']}")
    facts.append(f"updated {month_year(d.get('pushed'))}")
    footer = f'<text x="28" y="{h - 20}" font-family="{MONO}" font-size="11.5" fill="{c["muted"]}">{escape("  ·  ".join(facts))}</text>'

    body = (
        f'<rect x="28" y="24" width="36" height="36" rx="10" fill="{a}" fill-opacity="0.14" stroke="{a}" stroke-opacity="0.35"/>'
        f'<g transform="translate(46,42)">{icon}</g>'
        + section_label(78, 38, p["kind"], c, color=a)
        + f'<text x="78" y="60" font-size="21" font-weight="700" letter-spacing="-0.3" fill="{c["title"]}">{escape(p["title"])}</text>'
        + f'<text x="{w - 28}" y="60" text-anchor="end" font-size="18" fill="{c["muted"]}">↗</text>'
        + lines + "".join(tags)
        + f'<line x1="28" y1="{h - 44}" x2="{w - 28}" y2="{h - 44}" stroke="{c["line"]}"/>'
        + footer
    )
    return frame(w, h, c, body, f"{p['title']} – {p['desc']}", accent=a, glow_at=(w, 0))


def render_mini(p, d, c):
    w, h = 420, 188
    a = accent_for(p["accent"], c)
    icon = ICONS[p["icon"]].replace("{a}", a)
    desc = wrap(p["desc"], 54)
    if len(desc) > 3:
        desc = desc[:3]
        desc[2] = desc[2].rstrip(" .,;:-") + "…"
    lines = "".join(f'<text x="24" y="{88 + i * 19}" font-size="13" fill="{c["text"]}">{escape(t)}</text>'
                    for i, t in enumerate(desc))
    body = (
        f'<rect x="24" y="22" width="32" height="32" rx="9" fill="{a}" fill-opacity="0.14" stroke="{a}" stroke-opacity="0.35"/>'
        f'<g transform="translate(40,38) scale(0.85)">{icon}</g>'
        + section_label(68, 33, p["kind"], c, color=a)
        + f'<text x="68" y="53" font-size="17" font-weight="700" letter-spacing="-0.2" fill="{c["title"]}">{escape(p["title"])}</text>'
        + f'<text x="{w - 24}" y="53" text-anchor="end" font-size="16" fill="{c["muted"]}">↗</text>'
        + lines
        + f'<line x1="24" y1="{h - 38}" x2="{w - 24}" y2="{h - 38}" stroke="{c["line"]}"/>'
        + f'<text x="24" y="{h - 16}" font-family="{MONO}" font-size="11" fill="{c["muted"]}">{escape(facts_line(d))}</text>'
    )
    return frame(w, h, c, body, f"{p['title']} – {p['desc']}", accent=a, glow_at=(w, 0))


def extra_projects(stats):
    """Curated extras first, then every other public repo the API returned."""
    data = stats.get("projects", {})
    known = {p["repo"].lower() for p in PROJECTS} | SKIP_REPOS
    out = []
    for p in EXTRAS:
        known.add(p["repo"].lower())
        if data and p["repo"].lower() not in data:
            continue  # repo was renamed, deleted or made private
        out.append(p)
    auto = [d for key, d in data.items() if key not in known and d.get("name")]
    auto.sort(key=lambda d: d.get("pushed") or "", reverse=True)
    auto.sort(key=lambda d: (d.get("archived", False), -(d.get("stars") or 0)))
    for d in auto:
        lang = d.get("language")
        out.append(dict(
            repo=d["name"], title=d["name"],
            kind=("ARCHIVED · " if d.get("archived") else "") + (lang.upper() if lang else "PROJECT"),
            accent=LANG_COLORS.get(lang, "#58a6ff") if not d.get("archived") else "#8b949e",
            icon="code", desc=d.get("description") or "No description yet."))
    return out


START, END = "<!-- projects:start -->", "<!-- projects:end -->"


def readme_section(extras):
    cells = []
    for p in extras:
        cells.append(
            f'<td width="50%">\n<a href="https://github.com/{USER}/{p["repo"]}">\n  <picture>\n'
            f'    <source media="(prefers-color-scheme: dark)" srcset="assets/cards/{p["repo"]}-dark.svg">\n'
            f'    <img alt="{escape(p["title"])} — {escape(p["desc"])}" src="assets/cards/{p["repo"]}-light.svg" width="100%">\n'
            f'  </picture>\n</a>\n</td>')
    rows = []
    for i in range(0, len(cells), 2):
        pair = cells[i:i + 2]
        if len(pair) == 1:
            pair.append('<td width="50%"></td>')
        rows.append("<tr>\n" + "\n".join(pair) + "\n</tr>")
    return f"{START}\n<table>\n" + "\n".join(rows) + f"\n</table>\n{END}"


def update_readme(extras):
    path = OUT.parent / "README.md"
    text = path.read_text(encoding="utf-8")
    if START not in text or END not in text:
        return
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    path.write_text(head + readme_section(extras) + tail, encoding="utf-8")


# ---------------------------------------------------------------- main

def main():
    if len(sys.argv) > 1:
        stats = json.loads(pathlib.Path(sys.argv[1]).read_text())
    else:
        stats = collect()
    (OUT / "cards").mkdir(parents=True, exist_ok=True)
    extras = extra_projects(stats)
    for name, colors in THEMES.items():
        (OUT / f"stats-{name}.svg").write_text(render_stats(stats, colors), encoding="utf-8")
        (OUT / f"activity-{name}.svg").write_text(render_activity(stats, colors), encoding="utf-8")
        (OUT / f"achievements-{name}.svg").write_text(
            render_achievements(stats.get("achievements") or [], colors), encoding="utf-8")
        (OUT / f"stack-{name}.svg").write_text(render_stack(colors), encoding="utf-8")
        for p in PROJECTS:
            (OUT / "cards" / f"{p['repo']}-{name}.svg").write_text(
                render_card(p, stats.get("projects", {}), colors), encoding="utf-8")
        for p in extras:
            (OUT / "cards" / f"{p['repo']}-{name}.svg").write_text(
                render_mini(p, stats.get("projects", {}).get(p["repo"].lower(), {}), colors), encoding="utf-8")
    keep = {f"{p['repo']}-{t}.svg" for p in PROJECTS + extras for t in THEMES}
    for old in (OUT / "cards").glob("*.svg"):
        if old.name not in keep:
            old.unlink()
    update_readme(extras)


if __name__ == "__main__":
    main()
