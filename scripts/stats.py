"""Writes assets/stats.svg (an arcade high-score card) from the GitHub GraphQL API.

Runs daily in .github/workflows/stats.yml. Needs GH_USER and a token in
STATS_TOKEN or GITHUB_TOKEN. GITHUB_TOKEN is enough; a personal STATS_TOKEN
secret is optional.
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from art import BG0, BG1, CREAM, MONO, MUTED, PINK, BLINK_CSS, donut, star  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
USER = os.environ.get("GH_USER", "notsodonut")
YEAR = dt.date.today().year
TOKEN = os.environ.get("STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")

QUERY = """
query($login: String!, $from: DateTime!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER) { totalCount }
    pullRequests { totalCount }
    mergedPullRequests: pullRequests(states: MERGED) { totalCount }
    issues { totalCount }
    year: contributionsCollection(from: $from) {
      totalCommitContributions
      restrictedContributionsCount
    }
    lastYear: contributionsCollection {
      contributionCalendar { totalContributions }
    }
  }
}
"""


def fetch():
    if not TOKEN:
        raise SystemExit("set GITHUB_TOKEN or STATS_TOKEN")
    body = json.dumps({"query": QUERY, "variables": {
        "login": USER, "from": f"{YEAR}-01-01T00:00:00Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"bearer {TOKEN}", "User-Agent": "profile-stats"})
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def count_up(x, y, value, attrs, begin, dur=1.6, frames=30):
    """Zero-padded arcade counter that rolls up from 0 on load. The final value is
    the resting state, so it still shows if animations don't run."""
    step = dur / frames
    out, shown = [], None
    for k in range(frames):
        p = k / frames
        v = round(value * (1 - (1 - p) ** 3))
        if v == shown:
            continue
        shown = v
        out.append(f'<text x="{x}" y="{y}" {attrs} opacity="0">{v:06d}'
                   f'<set attributeName="opacity" to="1" begin="{begin + k * step:.3f}s" dur="{step * 1.02:.3f}s"/></text>')
    out.append(f'<text x="{x}" y="{y}" {attrs}>{value:06d}'
               f'<set attributeName="opacity" to="0" begin="0.05s" dur="{begin + dur - 0.05:.3f}s"/></text>')
    return "".join(out)


def render(u):
    rows = [
        ("contributions", u["lastYear"]["contributionCalendar"]["totalContributions"]),
        (f"commits {YEAR}", u["year"]["totalCommitContributions"] + u["year"]["restrictedContributionsCount"]),
        ("pull requests", u["pullRequests"]["totalCount"]),
        ("prs merged", u["mergedPullRequests"]["totalCount"]),
        ("issues", u["issues"]["totalCount"]),
        ("repos baked", u["repositories"]["totalCount"]),
    ]
    ranks = [("1ST", "#ffd166"), ("2ND", "#7ee0ff"), ("3RD", "#ff8fc7"), ("4TH", "#b9a2ff"), ("5TH", "#8ee88a"), ("6TH", "#ffb86b")]
    W, H = 600, 320
    css = ("@keyframes flick{0%,100%{opacity:1}92%{opacity:1}94%{opacity:.35}96%{opacity:1}}.flick{animation:flick 4s infinite}"
           "@keyframes blinkc{0%,49%{opacity:1}50%,100%{opacity:0}}.coin{animation:blinkc 1.1s steps(1) infinite}"
           "@keyframes hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}.hop{animation:hop 1.2s ease-in-out infinite}"
           "@keyframes in{from{opacity:0;transform:translateX(-14px)}}.row{animation:in .5s ease-out both}"
           "@keyframes tw{0%,100%{transform:scale(.2)}50%{transform:scale(1)}}.tw{animation:tw 1.8s ease-in-out infinite}"
           + BLINK_CSS)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="GitHub stats for {USER}: ' + ", ".join(f"{label} {v}" for label, v in rows) + '">',
         f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/>'
         f'<stop offset="1" stop-color="{BG1}"/></linearGradient>'
         '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.5" fill="#000" fill-opacity=".18"/></pattern>'
         f'</defs><style>{css}</style>',
         f'<rect width="{W}" height="{H}" rx="22" fill="url(#bg)"/>',
         f'<text class="flick" x="{W / 2}" y="50" text-anchor="middle" font-family="{MONO}" font-size="24" font-weight="800" '
         f'fill="{PINK}" letter-spacing="4">HIGH SCORES</text>',
         f'<g transform="translate(160 42)"><g class="tw">' + star(8, "#ffd166") + "</g></g>"
         f'<g transform="translate(440 42)"><g class="tw" style="animation-delay:.9s">' + star(8, "#ffd166") + "</g></g>",
         f'<text x="{W / 2}" y="74" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}" '
         f'letter-spacing="2">PLAYER: {USER.upper()}</text>']
    for i, ((label, value), (rank, col)) in enumerate(zip(rows, ranks)):
        y = 112 + i * 30
        begin = .3 + i * .15
        o.append(f'<g class="row" style="animation-delay:{begin:.2f}s">'
                 f'<text x="44" y="{y}" font-family="{MONO}" font-size="16" font-weight="800" fill="{col}">{rank}</text>'
                 f'<text x="100" y="{y}" font-family="{MONO}" font-size="16" fill="{CREAM}">{label.upper()}</text>'
                 f'<line x1="{100 + len(label) * 10 + 12}" y1="{y - 5}" x2="352" y2="{y - 5}" stroke="{col}" '
                 f'stroke-opacity=".45" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>'
                 + count_up(440, y, value, f'font-family="{MONO}" font-size="17" font-weight="800" fill="{col}" text-anchor="end"', begin)
                 + "</g>")
    o.append(f'<g transform="translate(518 160)"><g class="hop">' + donut(34, "pink", seed=3, face=True) + "</g></g>"
             f'<ellipse cx="518" cy="210" rx="28" ry="5" fill="#000" fill-opacity=".35"/>'
             f'<text x="518" y="236" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">YOU</text>')
    o.append(f'<text class="coin" x="{W / 2}" y="{H - 24}" text-anchor="middle" font-family="{MONO}" font-size="13" '
             f'font-weight="700" fill="#ffd166" letter-spacing="2">INSERT DONUT TO CONTINUE</text>')
    o.append(f'<rect width="{W}" height="{H}" rx="22" fill="url(#scan)"/>'
             f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="{PINK}" stroke-opacity=".35" stroke-width="2"/>')
    o.append("</svg>")
    return "".join(o)


def bust_cache(svg: str) -> None:
    """Point the README at assets/stats.svg?v=<hash> so browsers and GitHub's
    image cache fetch the new card instead of a stale one."""
    readme = ROOT / "README.md"
    v = hashlib.sha1(svg.encode()).hexdigest()[:8]
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r'src="[^"]*assets/stats\.svg[^"]*"', f'src="assets/stats.svg?v={v}"', text)
    readme.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    out = ROOT / "assets" / "stats.svg"
    svg = render(fetch())
    out.write_text(svg, encoding="utf-8", newline="\n")
    bust_cache(svg)
    print(f"wrote {out}")
