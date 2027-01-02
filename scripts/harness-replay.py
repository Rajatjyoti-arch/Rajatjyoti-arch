"""Draw the Agentic Harness picture: a replay of its recorded Qwen3-4B repair.

Every line is taken from agentic-harness/docs/traces/live_qwen3_4b_run1.txt.
Usage: python3 scripts/harness-replay.py <departure-mono.woff2>
"""
import base64
import sys
from html import escape
from pathlib import Path

TESTS = ["exact_match", "large_scale", "over_disbursement", "under_disbursement"]
RED, GREEN, TEXT, SOFT = "#ff8a78", "#8fe3c0", "#d9ebe4", "#8fb0aa"

# (text, colour, gap above, seconds before it appears)
LINES = [(f"test test_variance_{t} ... FAILED", RED, 0, 0.2 + n * 0.12) for n, t in enumerate(TESTS)]
LINES += [("test result: FAILED. 0 passed; 4 failed", TEXT, 0, 0.9),
          ("Qwen3-4B edits src/lib.rs", SOFT, 16, 2.0),
          ("-    sanctioned + disbursed", RED, 0, 2.7),
          ("+    sanctioned - disbursed", GREEN, 0, 3.3)]
LINES += [(f"test test_variance_{t} ... ok", GREEN, 16 if n == 0 else 0, 4.5 + n * 0.25) for n, t in enumerate(TESTS)]
LINES += [("test result: ok. 4 passed; 0 failed", TEXT, 0, 5.7)]

font = base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
body, y = [], 37
for text, colour, gap, delay in LINES:
    y += gap
    if text[0] in "+-":
        body.append(f'<rect class="l" style="animation-delay:{delay}s" x="24" y="{y - 21}" width="702" height="29" fill="{colour}" opacity=".14"/>')
    body.append(f'<text class="l" style="animation-delay:{delay}s" x="32" y="{y}" fill="{colour}">{escape(text)}</text>')
    y += 29
Path("assets/projects/agentic-harness.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 448" width="1500" height="896" role="img" aria-labelledby="t">'
    '<title id="t">A recorded repair: four failing tests, a one-line fix by Qwen3-4B, then the same four tests passing.</title>'
    f'<style>@font-face{{font-family:D;src:url(data:font/woff2;base64,{font})}}'
    'text{font:22px D,monospace;white-space:pre}.l{animation:in .2s steps(2) backwards}@keyframes in{from{opacity:0}}'
    '@media (prefers-reduced-motion:reduce){.l{animation:none}}</style>'
    f'<rect width="750" height="448" fill="#0b181d"/>{"".join(body)}</svg>\n', encoding="utf-8")
