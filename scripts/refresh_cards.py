"""Fetch the GitSkins cards and restyle them: transparent, one frame, banner colours.

Usage: python3 scripts/refresh_cards.py <github-user> <output-dir>
"""
import re
import sys
import urllib.request
from pathlib import Path

# GitSkins accent -> colour taken from the README banner
ACCENTS = {
    "dark": {"#58a6ff": "#6ea8ff", "#2ad5ef": "#8fe3c0", "#a371f7": "#f58a78", "#43d55c": "#e8b45e"},
    "light": {
        "#0069e0": "#1d5fd6", "#1a85ff": "#1d5fd6", "#2ad5ef": "#0f7a5c",
        "#7326f3": "#c2402b", "#43d55c": "#8a5a00",
    },
}
FRAME = {"dark": "#2c4546", "light": "#b9d0c8"}


def strip_background(svg: str, mode: str) -> str:
    svg = re.sub(r'\s*<linearGradient id="[^"]*-bg"[\s\S]*?</linearGradient>', "", svg)
    svg = re.sub(r'\s*<radialGradient id="[^"]*-orb-\d+"[\s\S]*?</radialGradient>', "", svg)
    svg = re.sub(r'\s*<rect[^>]*fill="url\(#[^)]*-bg\)"[^>]*/>', "", svg)
    svg = re.sub(r'\s*<ellipse class="aura-orb-[^"]*"[^>]*/>', "", svg)
    svg = svg.replace('fill="rgba(8,8,12,0.5)"', 'fill="none"')
    if mode == "light":
        svg = svg.replace('fill="#ffffff"', 'fill="none"')
        svg = svg.replace('fill="rgba(255,255,255,0.12)"', 'fill="rgba(15,23,42,0.12)"')
        svg = svg.replace('fill="rgba(255,255,255,0.1)"', 'fill="rgba(15,23,42,0.1)"')
    return svg


def restyle(svg: str, mode: str) -> str:
    # Drop the second frame and the orbit decoration; they crowd the numbers.
    svg = re.sub(r'\s*<rect x="28" y="26"[^>]*/>', "", svg)
    svg = re.sub(r'\s*<circle class="aura-ring[^"]*"[^>]*/>', "", svg)
    svg = re.sub(r'\s*<g transform="rotate\(-32[^"]*">[\s\S]*?</g>', "", svg)
    # Frames become quiet and even, so colour is left for the data.
    svg = re.sub(
        r'(<rect[^>]*?)stroke="#[0-9a-fA-F]{6}" stroke-opacity="[\d.]+"',
        rf'\1stroke="{FRAME[mode]}"', svg)
    for old, new in ACCENTS[mode].items():
        svg = svg.replace(f'fill="{old}"', f'fill="{new}"')
    if mode == "light":
        # JavaScript yellow is unreadable as text on white; its bar stays yellow.
        svg = re.sub(r'(<text[^>]*?)fill="#f1e05a"', r'\1fill="#8a7400"', svg)
    # Lift the title and subtitle clear of the content below them.
    svg = svg.replace('<text x="46" y="61"', '<text x="46" y="52"')
    svg = svg.replace('<text x="48" y="84"', '<text x="48" y="74"')
    return svg


def main(user: str, out: Path) -> None:
    for section in ("stats", "stack"):
        for mode in ("dark", "light"):
            url = (f"https://www.gitskins.com/api/section/{section}"
                   f"?username={user.lower()}&theme=github-dark&mode={mode}")
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(request, timeout=20).read().decode("utf-8")
            if "<svg" not in raw:
                raise SystemExit(f"GitSkins did not return an SVG for {section}/{mode}")
            card = restyle(strip_background(raw, mode), mode)
            (out / f"gitskins-{section}-{mode}.svg").write_text(card, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
