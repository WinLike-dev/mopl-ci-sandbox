#!/usr/bin/env python3
"""Generate a flat shields.io-style SVG and JSON badge for JaCoCo coverage."""

import json
import sys


def pick_color(pct: float) -> str:
    if pct >= 80.0:
        return "#4c1"      # brightgreen
    if pct >= 60.0:
        return "#dfb317"   # yellow
    return "#e05d44"       # red


def render_svg(label: str, message: str, color: str) -> str:
    label_w = max(62, len(label) * 7 + 14)
    msg_w = max(54, len(message) * 7 + 14)
    total_w = label_w + msg_w
    label_x = label_w / 2
    msg_x = label_w + msg_w / 2

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" role="img" aria-label="{label}: {message}">
  <title>{label}: {message}</title>
  <linearGradient id="s" x2="0" y2="100%">
    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>
    <stop offset="1" stop-opacity=".1"/>
  </linearGradient>
  <clipPath id="r">
    <rect width="{total_w}" height="20" rx="3" fill="#fff"/>
  </clipPath>
  <g clip-path="url(#r)">
    <rect width="{label_w}" height="20" fill="#555"/>
    <rect x="{label_w}" width="{msg_w}" height="20" fill="{color}"/>
    <rect width="{total_w}" height="20" fill="url(#s)"/>
  </g>
  <g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" text-rendering="geometricPrecision" font-size="11">
    <text x="{label_x:.1f}" y="15" fill="#010101" fill-opacity=".3">{label}</text>
    <text x="{label_x:.1f}" y="14" fill="#fff">{label}</text>
    <text x="{msg_x:.1f}" y="15" fill="#010101" fill-opacity=".3">{message}</text>
    <text x="{msg_x:.1f}" y="14" fill="#fff">{message}</text>
  </g>
</svg>
"""


def main():
    if len(sys.argv) != 4:
        sys.exit("Usage: generate_badge.py <coverage_pct> <out_svg> <out_json>")
    pct = float(sys.argv[1])
    out_svg = sys.argv[2]
    out_json = sys.argv[3]

    label = "coverage"
    message = f"{pct:.1f}%"
    color = pick_color(pct)

    with open(out_svg, "w", encoding="utf-8") as f:
        f.write(render_svg(label, message, color))

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "schemaVersion": 1,
                "label": label,
                "message": message,
                "color": color.lstrip("#"),
            },
            f,
            indent=2,
        )
        f.write("\n")


if __name__ == "__main__":
    main()
