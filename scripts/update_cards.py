#!/usr/bin/env python3
"""Generate light and dark GitHub-native SVG repository cards."""

import argparse
import html
import json
import os
from pathlib import Path
import textwrap
import urllib.request

LANGUAGE_COLORS = {
    "Mojo": "#ff4c1f",
    "Python": "#3572A5",
    "Rust": "#dea584",
    "C++": "#f34b7d",
    "C": "#555555",
    "Go": "#00ADD8",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
}

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "border": "#30363d",
        "title": "#58a6ff",
        "muted": "#8b949e",
    },
    "light": {
        "bg": "#ffffff",
        "border": "#d0d7de",
        "title": "#0969da",
        "muted": "#57606a",
    },
}

REPO_ICON = (
    "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5"
    "a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 "
    "2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 "
    "12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45"
    "-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"
)

STAR_ICON = (
    "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 "
    "2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088"
    "-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 "
    "8 .25Zm0 2.445L6.615 5.5a.75.75 0 0 1-.564.41l-3.097.45 2.24 2.184a.75.75 0 0 1 "
    ".216.664l-.528 3.084 2.769-1.456a.75.75 0 0 1 .698 0l2.77 1.456-.53-3.084a.75.75 "
    "0 0 1 .216-.664l2.24-2.183-3.096-.45a.75.75 0 0 1-.564-.41L8 2.694Z"
)

FORK_ICON = (
    "M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 "
    "1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5"
    "A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 "
    ".75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 "
    "0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"
)


def fetch_repo_metadata(repo_slug: str) -> dict:
    """Fetch repository metadata from the GitHub REST API."""
    url = f"https://api.github.com/repos/{repo_slug}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ethqnol-profile-card",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    return {
        "name": data["name"],
        "description": data.get("description") or "",
        "language": data.get("language") or "Code",
        "stars": int(data.get("stargazers_count", 0)),
        "forks": int(data.get("forks_count", 0)),
    }


def wrap_description(description: str, width: int = 62) -> list[str]:
    """Wrap repository description into at most two clean lines."""
    lines = textwrap.wrap(description.strip(), width=width)
    if len(lines) > 2:
        second = lines[1].rstrip(".,;: ")
        if len(second) > width - 3:
            second = second[: width - 3].rstrip()
        lines = [lines[0], f"{second}..."]
    return lines[:2]


def render_svg(meta: dict, theme_name: str) -> str:
    """Render a 440x126 GitHub-style repository card SVG."""
    palette = THEMES[theme_name]
    name = html.escape(meta["name"])
    language = meta["language"]
    lang_color = LANGUAGE_COLORS.get(language, "#8b949e")
    stars_str = str(meta["stars"])
    forks_str = str(meta["forks"])
    desc_lines = [html.escape(line) for line in wrap_description(meta["description"])]

    pill_x = round(40 + len(meta["name"]) * 8.2 + 10)
    pill_text_x = pill_x + 24

    star_x = round(31 + len(language) * 7.2 + 18)
    star_text_x = star_x + 19
    fork_x = round(star_text_x + len(stars_str) * 7.5 + 16)
    fork_text_x = fork_x + 18

    desc_svg = "\n".join(
        f'  <text x="16" y="{56 + i * 19}" class="desc">{line}</text>'
        for i, line in enumerate(desc_lines)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="126" viewBox="0 0 440 126" role="img" aria-label="{name}">
  <style>
    .title {{ font: 600 14px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {palette["title"]}; }}
    .badge {{ font: 500 11px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {palette["muted"]}; }}
    .desc {{ font: 400 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {palette["muted"]}; }}
    .meta {{ font: 400 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: {palette["muted"]}; }}
  </style>
  <rect x="0.5" y="0.5" width="439" height="125" rx="6" fill="{palette["bg"]}" stroke="{palette["border"]}" stroke-width="1"/>
  <g transform="translate(16, 17)" fill="{palette["muted"]}">
    <path fill-rule="evenodd" d="{REPO_ICON}"/>
  </g>
  <text x="40" y="30" class="title">{name}</text>
  <rect x="{pill_x}" y="16" width="48" height="20" rx="10" fill="none" stroke="{palette["border"]}" stroke-width="1"/>
  <text x="{pill_text_x}" y="30" text-anchor="middle" class="badge">Public</text>
{desc_svg}
  <circle cx="21" cy="102" r="5.5" fill="{lang_color}"/>
  <text x="31" y="106" class="meta">{html.escape(language)}</text>
  <g transform="translate({star_x}, 94)" fill="{palette["muted"]}">
    <path fill-rule="evenodd" d="{STAR_ICON}"/>
  </g>
  <text x="{star_text_x}" y="106" class="meta">{stars_str}</text>
  <g transform="translate({fork_x}, 94)" fill="{palette["muted"]}">
    <path fill-rule="evenodd" d="{FORK_ICON}"/>
  </g>
  <text x="{fork_text_x}" y="106" class="meta">{forks_str}</text>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Update GitHub repo SVG cards.")
    parser.add_argument("--repo", default="ethqnol/strata-mojo", help="owner/repo slug")
    parser.add_argument("--out-dir", default="assets", help="Output directory for SVGs")
    parser.add_argument("--name", help="Override repository name (offline mode)")
    parser.add_argument("--description", help="Override repository description")
    parser.add_argument("--language", help="Override primary language")
    parser.add_argument("--stars", type=int, help="Override star count")
    parser.add_argument("--forks", type=int, help="Override fork count")
    args = parser.parse_args()

    offline_fields = [args.name, args.description, args.language, args.stars, args.forks]
    if all(v is not None for v in offline_fields):
        meta = {
            "name": args.name,
            "description": args.description,
            "language": args.language,
            "stars": args.stars,
            "forks": args.forks,
        }
    else:
        meta = fetch_repo_metadata(args.repo)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = meta["name"]
    for theme in ("dark", "light"):
        (out_dir / f"{slug}-{theme}.svg").write_text(
            render_svg(meta, theme), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
