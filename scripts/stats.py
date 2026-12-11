import json
import os
import pathlib
import sys
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "JImmyB0nes")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"

LANG_COLORS = {
    "Python": "#3572A5", "C#": "#178600", "TypeScript": "#3178c6", "JavaScript": "#f1e05a",
    "PHP": "#4F5D95", "Shell": "#89e051", "HTML": "#e34c26", "CSS": "#663399", "Kotlin": "#A97BFF",
    "Java": "#b07219", "Go": "#00ADD8", "Rust": "#dea584", "C++": "#f34b7d", "C": "#555555",
    "Dockerfile": "#384d54", "PowerShell": "#012456", "Vue": "#41b883", "Swift": "#F05138",
}
SKIP_LANGS = {"HTML", "CSS", "Dockerfile", "Makefile", "Batchfile", "Inno Setup", "NSIS"}

THEMES = {
    "dark": dict(bg="#0d1117", line="#30363d", title="#e6edf3", text="#8b949e", accent="#f97316", track="#21262d"),
    "light": dict(bg="#ffffff", line="#d0d7de", title="#1f2328", text="#57606a", accent="#ea580c", track="#eaeef2"),
}


def api(path, method="GET", body=None):
    request = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats", **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})},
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
    repos = [r for r in paged(f"/users/{USER}/repos?type=owner") if not r["fork"] and not r["archived"]]
    languages, downloads = {}, 0
    for repo in repos:
        for name, size in api(f"/repos/{repo['full_name']}/languages").items():
            if name not in SKIP_LANGS:
                languages[name] = languages.get(name, 0) + size
        for release in paged(f"/repos/{repo['full_name']}/releases"):
            downloads += sum(asset.get("download_count", 0) for asset in release.get("assets", []))
    contributions = None
    if TOKEN:
        try:
            query = "query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions}}}}"
            data = api("/graphql", "POST", {"query": query, "variables": {"login": USER}})
            contributions = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        except (urllib.error.URLError, KeyError, TypeError):
            contributions = None
    return {
        "stars": sum(r["stargazers_count"] for r in repos),
        "repos": len(repos),
        "followers": user.get("followers", 0),
        "downloads": downloads,
        "contributions": contributions,
        "languages": languages,
    }


def number(value):
    if value is None:
        return "–"
    if value >= 10000:
        return f"{value / 1000:.1f}k".replace(".0k", "k")
    return f"{value:,}"


def render(stats, c):
    metrics = [
        ("Release downloads", stats["downloads"]),
        ("Stars", stats["stars"]),
        ("Public projects", stats["repos"]),
        ("Contributions, last year", stats["contributions"]),
    ]
    cells = []
    for i, (label, value) in enumerate(metrics):
        x = 32 + (i % 2) * 190
        y = 74 + (i // 2) * 78
        cells.append(
            f'<text x="{x}" y="{y}" font-size="30" font-weight="700" fill="{c["title"]}">{escape(number(value))}</text>'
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
        bar.append(f'<rect x="{440 + offset:.2f}" y="70" width="{max(part - 2, 1):.2f}" height="10" fill="{color}"/>')
        offset += part
        lx = 440 + (i % 2) * 190
        ly = 114 + (i // 2) * 30
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" font-size="13" fill="{c["title"]}">{escape(name)}'
            f'<tspan fill="{c["text"]}"> {size / total * 100:.1f} %</tspan></text>'
        )
    if not top:
        legend.append(f'<text x="440" y="114" font-size="13" fill="{c["text"]}">No language data yet</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 220" width="860" height="220" role="img" aria-label="GitHub statistics for {escape(USER)}">
<defs><clipPath id="bar"><rect x="440" y="70" width="{width}" height="10" rx="5"/></clipPath></defs>
<rect x=".5" y=".5" width="859" height="219" rx="14" fill="{c["bg"]}" stroke="{c["line"]}"/>
<g font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif">
<text x="32" y="36" font-size="12" font-weight="600" letter-spacing="1.5" fill="{c["accent"]}">AT A GLANCE</text>
<text x="440" y="36" font-size="12" font-weight="600" letter-spacing="1.5" fill="{c["accent"]}">LANGUAGES</text>
<line x1="408" y1="28" x2="408" y2="192" stroke="{c["line"]}"/>
{"".join(cells)}
<rect x="440" y="70" width="{width}" height="10" rx="5" fill="{c["track"]}"/>
<g clip-path="url(#bar)">{"".join(bar)}</g>
{"".join(legend)}
</g>
</svg>
"""


def main():
    if len(sys.argv) > 1:
        stats = json.loads(pathlib.Path(sys.argv[1]).read_text())
    else:
        stats = collect()
    for name, colors in THEMES.items():
        (OUT / f"stats-{name}.svg").write_text(render(stats, colors), encoding="utf-8")


if __name__ == "__main__":
    main()
