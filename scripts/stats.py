"""Generate every graphic on the profile README, plus its project sections.

Writes into assets/ (each file in a dark and a light version):
  banner, flow, stack                       full width, plus a -narrow one for phones
  releases, activity, stats, achievements   half width
  cards/<repo>   one card per project

Run without arguments to collect live data from the GitHub API (GITHUB_TOKEN
enables the contribution calendar), or pass a JSON file with collected data.

Text is drawn as outlines from glyphs.json (Space Grotesk and JetBrains Mono,
both SIL OFL 1.1), because SVGs in a README cannot load web fonts.
"""
import datetime as dt
import json
import math
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "JImmyB0nes")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
GLYPHS = json.loads((ROOT / "scripts" / "glyphs.json").read_text(encoding="utf-8"))

LANG_COLORS = {
    "Python": "#4b8bbe", "C#": "#3f9142", "TypeScript": "#3178c6", "JavaScript": "#e3c84b",
    "PHP": "#7a86b8", "Shell": "#89c051", "PowerShell": "#5391fe", "SCSS": "#c6538c", "Kotlin": "#a97bff",
    "Java": "#b07219", "Go": "#00add8", "Rust": "#dea584", "C++": "#f34b7d", "C": "#7d7d7d",
    "Vue": "#41b883", "Swift": "#f05138", "Jinja": "#a52a22",
}
SKIP_LANGS = {"HTML", "CSS", "Dockerfile", "Makefile", "Batchfile", "Inno Setup", "NSIS"}

# Palette of jimmybones.de and the OPNsense theme: anthracite with an ember accent.
THEMES = {
    "dark": dict(card="#16181d", raise_="#1f2228", line="#2b2e36", title="#f4f1ee", text="#abadb4", muted="#878a92",
                 ember="#ff6a33", amber="#ffb066", soft=0.13, ink="#16181d"),
    "light": dict(card="#fdfcfb", raise_="#f4f0ed", line="#e2dcd7", title="#1d1b1a", text="#56524f", muted="#76716d",
                  ember="#b83300", amber="#e07b2e", soft=0.10, ink="#ffffff"),
}

# Large cards. Text is curated, numbers come from the API.
PROJECTS = [
    dict(repo="Envertech_local", title="Envertech Local", sub="Home Assistant integration", art="solar",
         desc="Power, yield and earnings from Envertech microinverters, read over local TCP. Nothing leaves the LAN."),
    dict(repo="opnsense-theme-jimmybones", title="JimmyBones for OPNsense", sub="Firewall GUI theme and plugin", art="dash",
         desc="Three dark palettes, a light mode, 18 dashboard widgets and a phone layout for the OPNsense web GUI."),
    dict(repo="SecureChat-App", title="Enigma 3", sub="Windows, Linux and Android client", art="chat",
         desc="End-to-end encrypted messages, calls and shared rooms on a SecureChat server you run yourself."),
    dict(repo="TILageMonitor", title="TI-Lage Monitor", sub="Windows tray app for medical practices", art="pulse",
         desc="Shows the gematik TI status and your local connector, with 14 days of history. No login needed."),
    dict(repo="OpenGym-HomeAssistant", title="openGym for Home Assistant", sub="Integration in the HACS store", art="gym",
         desc="Workouts, personal records and muscle balance from a self-hosted openGym, ready for automations."),
    dict(repo="KeePass-DarkMode", title="KeePass DarkMode", sub="Plugin for KeePass 2", art="keys",
         desc="A dark theme with custom colours and live preview. Everything else in KeePass stays as it is."),
]

# Compact cards. Any other public repo is added automatically with its GitHub description.
EXTRAS = [
    dict(repo="envertech_solar", title="Envertech Solar", icon="cloud",
         desc="Yield, income and CO₂ savings from the Envertech portal in Home Assistant."),
    dict(repo="TI-Monitor", title="TI-Monitor", icon="pulse",
         desc="Connector, VPN, cards and certificates in the Windows tray, with MQTT."),
    dict(repo="TI-Monitor-Card", title="TI-Monitor Card", icon="tiles",
         desc="Two Home Assistant dashboard cards for one practice or many."),
    dict(repo="DynDNS-Updater", title="DynDNS Updater", icon="globe",
         desc="Checks the public IPv4 of a Windows server every 10 minutes and updates DynDNS."),
    dict(repo="OVH-DynHost-Updater", title="OVH DynHost Updater", icon="globe",
         desc="The same for OVH DynHost records, with AES-256 encrypted credentials."),
]
SKIP_REPOS = {USER.lower()}

STACK = [
    ("Code", ["Python", "C#", "JavaScript", "TypeScript", "PHP", "PowerShell"]),
    ("Home", ["Home Assistant", "MQTT", "Node-RED", "Grafana"]),
    ("Infrastructure", ["Linux", "Docker", "Proxmox", "OPNsense", "Cloudflare"]),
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
    languages, downloads, projects, latest = {}, 0, {}, []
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
        latest += [{"repo": repo["name"], "tag": r["tag_name"], "date": r["published_at"][:10]}
                   for r in published[:1] if r.get("published_at")]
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
        "releases": sorted(latest, key=lambda r: r["date"], reverse=True),
        "calendar": calendar,
        "generated": dt.date.today().isoformat(),
        "achievements": fetch_achievements(),
    }


ACHIEVEMENT_INFO = {
    "pull-shark": "merged pull requests",
    "starstruck": "repository stars",
    "quickdraw": "closed an issue or PR in 5 minutes",
    "yolo": "merged a PR without review",
    "pair-extraordinaire": "co-authored merged PRs",
    "galaxy-brain": "accepted discussion answers",
    "public-sponsor": "sponsors open source",
    "arctic-code-vault-contributor": "code in the Arctic Code Vault",
    "heart-on-your-sleeve": "reacted with a heart",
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


# ---------------------------------------------------------------- drawing

def number(value):
    if value is None:
        return "–"
    return f"{value / 1000:.1f}k".replace(".0k", "k") if value >= 10000 else f"{value:,}"


def day(iso):
    d = dt.date.fromisoformat(iso[:10])
    return f"{d.day} {d.strftime('%b')}"


def width(s, size, font="m", track=0):
    g = GLYPHS[font]
    return sum(g[ch][0] for ch in s if ch in g) * size / 1000 + track * len(s)


def wrap(s, size, limit, lines):
    out, line = [], ""
    for word in s.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, size) > limit:
            out.append(line)
            line = word
        else:
            line = trial
    out.append(line)
    if len(out) > lines:
        out = out[:lines]
        while width(out[-1] + "…", size) > limit:
            out[-1] = out[-1][:-1]
        out[-1] = out[-1].rstrip(" .,;:-") + "…"
    return out


class Svg:
    """Tiny SVG builder that draws text as glyph outlines, defining each glyph once."""

    def __init__(self, w, h, c, label):
        self.w, self.h, self.c, self.label = w, h, c, label
        self.body, self.used, self.defs, self.css = [], {}, [], []

    def add(self, *parts):
        self.body += parts

    def text(self, x, y, s, size, fill=None, font="m", anchor="start", track=0):
        total = width(s, size, font, track)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        pos, uses = 0, []
        for ch in s:
            if ch not in GLYPHS[font]:
                continue
            adv, path = GLYPHS[font][ch]
            if path:
                gid = f"{font}{ord(ch):x}"
                self.used[gid] = path
                uses.append(f'<use href="#{gid}" x="{round(pos)}"/>')
            pos += adv + track * 1000 / size
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 1000:g})" fill="{fill or self.c["title"]}">{"".join(uses)}</g>')
        return x + total

    def card(self):
        self.add(f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" rx="18" fill="{self.c["card"]}" stroke="{self.c["line"]}"/>')

    def rect(self, x, y, w, h, r, fill, extra=""):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>')

    def path(self, d, stroke, sw=2, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def icon(self, name, x, y, color, scale=1.0, stroke=2):
        self.add(f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="{stroke / scale:.2f}" '
                 f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')

    def render(self):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        css = "".join(self.css)
        style = f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
        h = self.h + (8 if self.w == 420 else 0)  # gap between stacked cards
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {h}" width="{self.w}" height="{h}" '
                f'role="img" aria-label="{escape(self.label, {chr(34): "&quot;"})}">{style}<defs>{glyphs}{"".join(self.defs)}</defs>\n'
                + "\n".join(self.body) + "\n</svg>\n")


FLOW_CSS = ".f{stroke-dasharray:3 9;animation:f 1.4s linear infinite}@keyframes f{to{stroke-dashoffset:-24}}"

ICONS = {
    "sun": '<circle r="5"/><path d="M0-11v2M0 9v2M-11 0h2M9 0h2M-7.8-7.8l1.4 1.4M6.4 6.4l1.4 1.4M-7.8 7.8l1.4-1.4M6.4-6.4l1.4-1.4"/>',
    "pulse": '<path d="M-11 1h6l3-8 4 15 3-10 2 3h4"/>',
    "shield": '<path d="M0-10l8 3.5V0c0 5.5-3.5 8.5-8 10.5C-4.5 8.5-8 5.5-8 0v-6.5z"/>',
    "chat": '<path d="M-10-8h20V5H-2l-5 5V5h-3z"/>',
    "cloud": '<path d="M-6 7H6c6.500 0 7-9 0-10C4-11-7-10-7-2c-6 1-5 9 1 9z"/>',
    "key": '<circle cx="-5" r="5"/><path d="M0 0h11M7 0v4"/>',
    "globe": '<circle r="10"/><ellipse rx="4.5" ry="10"/><path d="M-10 0h20"/>',
    "code": '<path d="M-4-6l-6 6 6 6M4-6l6 6-6 6"/>',
    "tiles": '<rect x="-10" y="-10" width="8" height="12" rx="2"/><rect x="2" y="-10" width="8" height="7" rx="2"/><rect x="-10" y="6" width="8" height="4" rx="1.5"/><rect x="2" y="1" width="8" height="9" rx="2"/>',
    "bolt": '<path d="M2-10L-6 2h6l-2 8 8-12H0z"/>',
    "home": '<path d="M-10 0L0-9 10 0M-7-2.500V9H7v-11.500"/>',
    "gym": '<path d="M-5 0H5M-8-6v12M8-6v12M-11-3v6M11-3v6"/>',
    "chart": '<path d="M-10-9V9h20M-5 4v-5M0 4v-10M5 4v-7"/>',
    "server": '<rect x="-10" y="-9" width="20" height="8" rx="2"/><rect x="-10" y="2" width="20" height="8" rx="2"/><path d="M-6-5h.1M-6 6h.1"/>',
    "merge": '<circle cx="-6" cy="-7" r="3"/><circle cx="-6" cy="7" r="3"/><circle cx="7" cy="2" r="3"/><path d="M-6-4v8M-6-4c0 5 5 6 10 6"/>',
    "pair": '<circle cx="-4" cy="-4" r="4"/><path d="M-11 9c0-8 14-8 14 0M4-8c5 0 5 8 1 8M7 3c3 1 4 3 4 6"/>',
    "star": '<path d="M0-10l3 6.500 7 .8-5.200 4.800 1.400 7L0 5.600-6.200 9.100l1.400-7L-10-2.700l7-.8z"/>',
    "rocket": '<path d="M0-11c5 4 6 10 4 16h-8c-2-6-1-12 4-16zM-5 1l-4 4v4l5-3M5 1l4 4v4l-5-3"/><circle cy="-2" r="1.500"/>',
}
ACHIEVEMENT_ICONS = {"pull-shark": "merge", "pair-extraordinaire": "pair", "quickdraw": "bolt", "yolo": "rocket", "starstruck": "star"}


# ---------------------------------------------------------------- project art (420 x 112)

def art(s, name):
    c, e, m = s.c, s.c["ember"], s.c["line"]
    if name == "solar":
        s.path("M28 92H392", m, 1.5)
        curve = "M44 92C110 92 130 30 210 30S310 92 376 92"
        s.defs.append(f'<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{e}" stop-opacity=".32"/><stop offset="1" stop-color="{e}" stop-opacity="0"/></linearGradient>')
        s.add(f'<path d="{curve}z" fill="url(#ar)"/>')
        s.path(curve, e, 2.5)
        s.add(f'<g><circle r="13" fill="{e}" fill-opacity=".2"/><circle r="6" fill="{c["amber"]}"/>'
              f'<animateMotion dur="14s" repeatCount="indefinite" path="{curve}" calcMode="linear"/></g>')
    elif name == "dash":
        for x, y, w, h in [(28, 24, 84, 72), (124, 24, 128, 32), (124, 64, 128, 32), (264, 24, 128, 72)]:
            s.rect(x, y, w, h, 9, c["raise_"], f'stroke="{m}"')
        s.path("M48 74a22 22 0 1 1 44 0", m, 6)
        s.path("M48 74a22 22 0 0 1 33-19", e, 6)
        for i, w in enumerate((70, 44)):
            s.rect(138, 37 + i * 40, 100, 6, 3, m)
            s.rect(138, 37 + i * 40, w, 6, 3, e if i == 0 else c["amber"])
        for i, h in enumerate((16, 26, 20, 38, 30, 44, 34)):
            s.rect(279 + i * 14.500, 84 - h, 9, h, 2.500, e, f'fill-opacity="{0.35 + i * 0.1:.2f}"')
    elif name == "chat":
        s.rect(28, 26, 128, 30, 15, c["raise_"], f'stroke="{m}"')
        s.rect(44, 38, 84, 6, 3, c["muted"], 'fill-opacity=".6"')
        s.rect(264, 58, 128, 30, 15, e)
        s.rect(282, 70, 76, 6, 3, c["ink"], 'fill-opacity=".75"')
        s.css.append(FLOW_CSS)
        s.path("M164 41C200 41 190 57 196 57", e, 2, 'class="f"')
        s.path("M224 57C240 57 226 73 256 73", e, 2, 'class="f"')
        s.add(f'<circle cx="210" cy="57" r="19" fill="{e}" fill-opacity=".16"/>')
        s.rect(202, 55, 16, 12, 3, e)
        s.path("M205 55v-4a5 5 0 0 1 10 0v4", e, 2.200)
    elif name == "pulse":
        s.path("M28 62H392", m, 1.500)
        line = "M28 62h92l10-14 10 14h20l12-38 16 66 12-28h24l10-12 10 12h148"
        s.path(line, e, 2.500)
        s.add(f'<g><circle r="11" fill="{e}" fill-opacity=".22"/><circle r="5" fill="{c["amber"]}"/>'
              f'<animateMotion dur="6s" repeatCount="indefinite" path="{line}"/></g>')
        for i in range(14):
            s.rect(262 + i * 9.400, 92, 6, 6, 2, e, f'fill-opacity="{1 if i not in (4, 9) else .3}"')
    elif name == "gym":
        for i, h in enumerate((18, 26, 22, 34, 30, 42, 38, 50, 44, 58, 54, 68)):
            s.rect(148 + i * 20.600, 96 - h, 13, h, 3.500, e, f'fill-opacity="{0.25 + i * 0.065:.2f}"')
        s.icon("gym", 84, 62, c["title"], 3, 6)
    elif name == "keys":
        s.defs.append('<clipPath id="kl"><rect x="28" y="36" width="182" height="44"/></clipPath><clipPath id="kr"><rect x="210" y="36" width="182" height="44"/></clipPath>')
        for clip, bg, dot in (("kl", "#efeae6", "#8a8480"), ("kr", "#0f1013", "#ff6a33")):
            s.add(f'<g clip-path="url(#{clip})"><rect x="28.500" y="36.500" width="363" height="43" rx="12" fill="{bg}" stroke="{m}"/>'
                  + "".join(f'<circle cx="{56 + i * 23.700:.1f}" cy="58" r="5" fill="{dot}"/>' for i in range(14)) + "</g>")
        s.path("M210 24V92", e, 2)
        s.add(f'<circle cx="210" cy="58" r="13" fill="{e}"/>')
        s.path("M206 54l-4 4 4 4M214 54l4 4-4 4", c["ink"], 2)


def facts(d):
    out = [d["version"].removeprefix("card-")] if d.get("version") else []
    if d.get("downloads"):
        out.append(f"{number(d['downloads'])} download{'s' if d['downloads'] != 1 else ''}")
    if d.get("stars"):
        out.append(f"{d['stars']} star{'s' if d['stars'] != 1 else ''}")
    return out


def render_card(p, d, c):
    s = Svg(420, 288, c, f"{p['title']}: {p['desc']}")
    s.card()
    art(s, p["art"])
    s.text(28, 146, p["title"], 22, font="b")
    s.text(28, 168, p["sub"], 13.500, c["ember"])
    for i, line in enumerate(wrap(p["desc"], 14.500, 364, 3)):
        s.text(28, 194 + i * 20, line, 14.500, c["text"])
    s.text(28, 266, "  ".join(facts(d)), 12, c["muted"], "c")
    return s.render()


def render_mini(p, d, c):
    s = Svg(420, 132, c, f"{p['title']}: {p['desc']}")
    s.card()
    s.rect(24, 24, 40, 40, 12, c["ember"], f'fill-opacity="{c["soft"]}"')
    s.icon(p["icon"], 44, 44, c["ember"], .95)
    s.text(80, 40, p["title"], 17, font="b")
    for i, line in enumerate(wrap(p["desc"], 13.500, 312, 2)):
        s.text(80, 62 + i * 18, line, 13.500, c["text"])
    s.text(80, 110, "  ".join(facts(d)), 11.500, c["muted"], "c")
    return s.render()


# ---------------------------------------------------------------- panels

def panel(title, h, c, label=None):
    s = Svg(420, h, c, label or title)
    s.card()
    s.text(28, 44, title, 19, font="b")
    return s


PANEL_H = 316


def render_releases(stats, c):
    s = panel("Latest releases", PANEL_H, c)
    names = {p["repo"]: p["title"] for p in PROJECTS + EXTRAS}
    rows = stats.get("releases", [])[:5]
    if not rows:
        s.text(28, 80, "Filled in by the next workflow run.", 14, c["text"])
    if len(rows) > 1:
        s.path(f"M34 80V{80 + (len(rows) - 1) * 48}", c["line"], 2)
    for i, r in enumerate(rows):
        y = 80 + i * 48
        s.add(f'<circle cx="34" cy="{y}" r="5" fill="{c["ember"] if i == 0 else c["card"]}" stroke="{c["ember"] if i == 0 else c["muted"]}" stroke-width="2"/>')
        s.text(54, y + 5, wrap(names.get(r["repo"], r["repo"]), 15, 240, 1)[0], 15)
        s.text(54, y + 23, day(r["date"]), 12.500, c["muted"])
        s.text(392, y + 5, r["tag"].removeprefix("card-"), 12.500, c["text"], "c", "end")
    return s.render()


def streaks(days):
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    rev = days[::-1]
    if rev and not rev[0][1]:
        rev = rev[1:]  # a day that has only just begun does not break the streak
    current = 0
    for _, n in rev:
        if not n:
            break
        current += 1
    return current, longest


def render_activity(stats, c):
    s = panel("Last eight weeks", PANEL_H, c, "Contributions per day over the last eight weeks")
    cal = stats.get("calendar")
    if not cal:
        s.text(28, 80, "Filled in by the next workflow run.", 14, c["text"])
        return s.render()
    everything = [d for w in cal["weeks"] for d in w]
    days = everything[-56:]
    current, longest = streaks(everything)
    for x, value, label in ((28, number(sum(n for _, n in days)), "contributions"), (168, str(current), "day streak"), (290, str(longest), "longest streak")):
        s.text(x, 88, value, 28, font="b")
        s.text(x, 108, label, 13, c["text"])
    base, top, step = 268, 100, 364 / 56
    peak = max(max(n for _, n in days), 1)
    best = max(range(len(days)), key=lambda i: days[i][1])
    for i, (_, n) in enumerate(days):
        h = max(3, math.sqrt(n / peak) * top) if n else 3
        fill = c["ember"] if i == best else c["amber"] if n else c["line"]
        s.rect(28 + i * step, base - h, step - 2, h, 2, fill, "" if i == best or not n else 'fill-opacity=".72"')
    if days[best][1]:
        cx = min(max(28 + (best + .5) * step, 92), 328)
        s.text(cx, base - top - 10, f"{days[best][1]} on {day(days[best][0])}", 12.500, c["ember"], anchor="middle")
    s.text(28, 292, day(days[0][0]), 12.500, c["muted"])
    s.text(392, 292, "today", 12.500, c["muted"], anchor="end")
    return s.render()


def render_stats(stats, c):
    s = panel("In numbers", PANEL_H, c, f"GitHub numbers and languages of {USER}")
    metrics = [("release downloads", stats["downloads"]), ("contributions in a year", stats["contributions"]),
               ("public projects", stats["repos"]), ("stars", stats["stars"])]
    for i, (label, value) in enumerate(metrics):
        x, y = 28 + i % 2 * 186, 90 + i // 2 * 62
        s.text(x, y, number(value), 30, font="b")
        s.text(x, y + 20, label, 13, c["text"])
    total = sum(stats["languages"].values()) or 1
    top = sorted(stats["languages"].items(), key=lambda kv: -kv[1])[:6]
    shown, x = sum(v for _, v in top) or 1, 28
    s.defs.append('<clipPath id="lb"><rect x="28" y="202" width="364" height="12" rx="6"/></clipPath>')
    bars = []
    for name, size in top:
        w = size / shown * 364
        bars.append(f'<rect x="{x:.1f}" y="202" width="{max(w - 2, 1):.1f}" height="12" fill="{LANG_COLORS.get(name, c["muted"])}"/>')
        x += w
    s.add(f'<g clip-path="url(#lb)">{"".join(bars)}</g>')
    for i, (name, size) in enumerate(top):
        x, y = 28 + i % 2 * 186, 242 + i // 2 * 24
        s.add(f'<circle cx="{x + 5}" cy="{y - 5}" r="5" fill="{LANG_COLORS.get(name, c["muted"])}"/>')
        end = s.text(x + 18, y, name, 14)
        s.text(end + 8, y, f"{size / total * 100:.0f}%" if size / total >= .01 else "<1%", 13, c["muted"])
    return s.render()


def render_achievements(items, c):
    s = panel("Achievements", PANEL_H, c, "GitHub achievements: " + ", ".join(a["name"] for a in items))
    if not items:
        s.text(28, 80, "Filled in by the next workflow run.", 14, c["text"])
    for i, a in enumerate(items[:4]):
        y = 90 + i * 57
        s.add(f'<circle cx="50" cy="{y}" r="21" fill="{c["ember"]}" fill-opacity="{c["soft"]}"/>')
        s.icon(ACHIEVEMENT_ICONS.get(a["slug"], "star"), 50, y, c["ember"], .95)
        s.text(86, y - 2, a["name"], 15.500)
        s.text(86, y + 17, ACHIEVEMENT_INFO.get(a["slug"], ""), 13, c["text"])
        if a.get("tier", 1) > 1:
            label = f"x{a['tier']}"
            w = width(label, 12.500, "c") + 18
            s.rect(392 - w, y - 13, w, 24, 12, c["ember"])
            s.text(392 - w / 2, y + 3.500, label, 12.500, c["ink"], "c", "middle")
    return s.render()


def render_stack(c, narrow=False):
    s = Svg(*((420, 344) if narrow else (860, 176)), c, "Tools: " + ", ".join(t for _, items in STACK for t in items))
    s.card()
    y = 50
    for title, items in STACK:
        left = 32 if narrow else 200
        s.text(32, y, title, 17, font="b")
        y += 28 if narrow else 0
        x = left
        for t in items:
            if x + 11 + width(t, 16) > s.w - 24:
                x, y = left, y + 26
            s.add(f'<circle cx="{x + 3}" cy="{y - 5}" r="3" fill="{c["ember"]}"/>')
            x = s.text(x + 14, y, t, 16, c["text"]) + 24
        y += 44
    if narrow:
        s.h = y - 12
        s.body[0] = s.body[0].replace('height="343"', f'height="{s.h - 1}"')
    return s.render()


def render_flow(c, narrow=False):
    label = ("Microinverters reach Home Assistant through Envertech Local, the Envertech portal through Envertech Solar, "
             "openGym through its integration and the TI connector through TI-Lage Monitor over MQTT. Home Assistant feeds the "
             "dashboards. Enigma 3 talks to a self-hosted SecureChat server with end-to-end encryption.")
    s = Svg(*((420, 640) if narrow else (860, 372)), c, label)
    s.card()
    s.css.append(FLOW_CSS)
    e = c["ember"]

    def node(x, y, w, icon, title, hot=False, h=46):
        s.rect(x, y, w, h, 13, e if hot else c["raise_"], "" if hot else f'stroke="{c["line"]}"')
        s.icon(icon, x + 24, y + h / 2, c["ink"] if hot else e, .8)
        s.text(x + 44, y + h / 2 + 5, title, 14.500, c["ink"] if hot else None, "b" if hot else "m")

    def link(d):
        s.path(d, c["line"], 2)
        s.path(d, e, 2.500, 'class="f"')

    rows = [("sun", "Microinverters", "Envertech Local", "code"), ("cloud", "Envertech portal", "Envertech Solar", "code"),
            ("gym", "openGym", "openGym for HA", "code"), ("pulse", "TI connector", "TI-Lage Monitor", "code")]
    if narrow:
        for i, (icon, a, b, icon2) in enumerate(rows):
            y = 28 + i * 66
            link(f"M196 {y + 23}H222")
            link(f"M390 {y + 23}h8q6 0 6 6V{330 - 6}q0 6-6 6" if i == 0 else f"M390 {y + 23}h14")
            node(24, y, 172, icon, a)
            node(222, y, 168, icon2, b)
        link("M404 300V322q0 8-8 8H210V346")
        node(120, 346, 180, "home", "Home Assistant", True, 54)
        link("M210 400V430")
        node(120, 430, 180, "chart", "Dashboards")
        s.path("M24 508H396", c["line"], 1.500)
        link("M196 555H222")
        node(24, 532, 172, "chat", "Enigma 3")
        node(222, 532, 168, "server", "Your server")
        s.text(210, 608, "end-to-end encrypted", 13.500, c["muted"], anchor="middle")
        return s.render()
    for i, (icon, a, b, icon2) in enumerate(rows):
        y = 28 + i * 60
        link(f"M206 {y + 23}H246")
        link(f"M432 {y + 23}C464 {y + 23} 452 141 488 141")
        node(28, y, 178, icon, a)
        node(246, y, 186, icon2, b)
    link("M664 141H694")
    node(488, 111, 176, "home", "Home Assistant", True, 60)
    node(694, 118, 138, "chart", "Dashboards")
    s.path("M28 278H832", c["line"], 1.500)
    link("M206 325H246")
    node(28, 302, 178, "chat", "Enigma 3")
    node(246, 302, 186, "server", "Your server")
    s.text(456, 330, "End-to-end encrypted, hosted by you", 14.500, c["muted"])
    return s.render()


def render_banner(c, narrow=False):
    w, h, cx, cy = (420, 420, 210, 278) if narrow else (860, 300, 664, 150)
    s = Svg(w, h, c, f"{USER}. Solar, smart home, firewall and practice IT, running locally.")
    e = c["ember"]
    s.defs.append(f'<radialGradient id="bg" cx="{cx}" cy="{cy}" r="{230 if narrow else 330}" gradientUnits="userSpaceOnUse">'
                  f'<stop stop-color="{e}" stop-opacity="{c["soft"] * 1.700:.2f}"/><stop offset="1" stop-color="{e}" stop-opacity="0"/></radialGradient>')
    s.card()
    s.add(f'<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>')
    s.css.append(FLOW_CSS)
    spread = [("sun", -108, -88), ("shield", 26, -110), ("chat", 138, -52), ("server", 132, 64), ("pulse", 0, 110), ("bolt", -124, 72)]
    k = .92 if narrow else 1
    nodes = [(icon, round(cx + dx * k), round(cy + dy * k)) for icon, dx, dy in spread]
    for i, (_, x, y) in enumerate(nodes):
        nx, ny = nodes[(i + 1) % 6][1:]
        s.path(f"M{x} {y}L{nx} {ny}", c["line"], 1.500)
    for _, x, y in nodes:
        s.path(f"M{x} {y}L{cx} {cy}", c["line"], 2)
        s.path(f"M{x} {y}L{cx} {cy}", e, 2.500, 'class="f"')
    for icon, x, y in nodes:
        s.add(f'<circle cx="{x}" cy="{y}" r="25" fill="{c["raise_"]}" stroke="{c["line"]}" stroke-width="1.500"/>')
        s.icon(icon, x, y, c["title"], .95)
    s.rect(cx - 37, cy - 37, 74, 74, 22, e)
    s.icon("home", cx, cy, c["ink"], 1.900, 3)
    left, base, size = (26, 72, 60) if narrow else (38, 138, 72)
    x = left
    for part, fill in (("JImmyB", None), ("0", e), ("nes", None)):
        x = s.text(x, base, part, size, fill, "b", track=-1.500)
    for i, line in enumerate(("Solar, smart home, firewall and practice IT.", "Local first, with no cloud in between.")):
        s.text(left + 4, base + (32 if narrow else 44) + i * (23 if narrow else 28), line, 16.500 if narrow else 20, c["text"])
    return s.render()


# ---------------------------------------------------------------- README

def extra_projects(stats):
    """Curated extras first, then every other public repo the API returned."""
    data = stats.get("projects", {})
    known = {p["repo"].lower() for p in PROJECTS + EXTRAS} | SKIP_REPOS
    out = [p for p in EXTRAS if not data or p["repo"].lower() in data]
    auto = sorted((d for k, d in data.items() if k not in known), key=lambda d: d.get("pushed") or "", reverse=True)
    auto.sort(key=lambda d: d.get("archived", False))
    return out + [dict(repo=d["name"], title=d["name"], icon="code",
                       desc=d.get("description") or f"{d.get('language') or 'New'} project") for d in auto]


def picture(src, alt, attrs):
    alt = escape(alt, {'"': "&quot;"})
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{src}-dark.svg">'
            f'<img alt="{alt}" src="assets/{src}-light.svg" {attrs}></picture>')


def update_readme(sections):
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    for name, projects in sections.items():
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        if start not in text or end not in text:
            continue
        # Images instead of a table, so the cards stack into one column on phones.
        cards = "\n".join(f'<a href="https://github.com/{USER}/{p["repo"]}">'
                          + picture(f"cards/{p['repo']}", f"{p['title']}: {p['desc']}", 'width="412"') + "</a>" for p in projects)
        text = text.split(start)[0] + f'{start}\n<p align="center">\n{cards}\n</p>\n{end}' + text.split(end, 1)[1]
    path.write_text(text, encoding="utf-8")


def main():
    stats = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else collect()
    (OUT / "cards").mkdir(parents=True, exist_ok=True)
    extras, data = extra_projects(stats), stats.get("projects", {})
    for theme, c in THEMES.items():
        files = {
            "banner": render_banner(c), "banner-narrow": render_banner(c, True), "flow": render_flow(c), "flow-narrow": render_flow(c, True),
            "releases": render_releases(stats, c), "activity": render_activity(stats, c), "stats": render_stats(stats, c),
            "achievements": render_achievements(stats.get("achievements") or [], c), "stack": render_stack(c), "stack-narrow": render_stack(c, True),
        }
        files |= {f"cards/{p['repo']}": render_card(p, data.get(p["repo"].lower(), {}), c) for p in PROJECTS}
        files |= {f"cards/{p['repo']}": render_mini(p, data.get(p["repo"].lower(), {}), c) for p in extras}
        for name, svg in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")
    keep = {f"{p['repo']}-{t}.svg" for p in PROJECTS + extras for t in THEMES}
    for old in (OUT / "cards").glob("*.svg"):
        if old.name not in keep:
            old.unlink()
    update_readme({"featured": PROJECTS, "projects": extras})


if __name__ == "__main__":
    main()
