#!/usr/bin/env python3
"""Validate a small design-token manifest, report contrast, and emit CSS."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

TOKEN = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def luminance(hex_color: str) -> float:
    rgb = [int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
    return .2126 * linear[0] + .7152 * linear[1] + .0722 * linear[2]


def contrast(a: str, b: str) -> float:
    l1, l2 = sorted((luminance(a), luminance(b)), reverse=True)
    return (l1 + .05) / (l2 + .05)


def validate(data: dict) -> list[dict]:
    if not isinstance(data, dict) or not TOKEN.fullmatch(str(data.get("name", ""))):
        raise ValueError("name must be a lowercase token identifier")
    if data.get("direction") not in {"ltr", "rtl"}:
        raise ValueError("direction must be ltr or rtl")
    colors = data.get("colors")
    if not isinstance(colors, dict) or not colors:
        raise ValueError("colors must be a non-empty object")
    for name, value in colors.items():
        if not TOKEN.fullmatch(name) or not isinstance(value, str) or not COLOR.fullmatch(value):
            raise ValueError(f"invalid color token: {name}")
    threshold = data.get("min_contrast", 4.5)
    if not isinstance(threshold, (int, float)) or isinstance(threshold, bool) or not 1 <= threshold <= 21:
        raise ValueError("min_contrast must be between 1 and 21")
    pairs = data.get("contrast_pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("contrast_pairs must be a non-empty array")
    report = []
    for index, pair in enumerate(pairs, start=1):
        if not isinstance(pair, dict):
            raise ValueError(f"contrast pair {index} must be an object")
        fg, bg = pair.get("foreground"), pair.get("background")
        if fg not in colors or bg not in colors:
            raise ValueError(f"unknown contrast token in {pair}")
        ratio = contrast(colors[fg], colors[bg])
        report.append({"foreground": fg, "background": bg, "ratio": round(ratio, 2), "threshold": threshold, "pass": ratio >= threshold})
    return report


def css(data: dict) -> str:
    report = validate(data)
    lines = [f"/* {data['name']} tokens; contrast checks: {sum(p['pass'] for p in report)}/{len(report)} passed */", f"[data-design-system=\"{data['name']}\"] {{", f"  direction: {data['direction']};"]
    css_prefix = {"colors": "color", "spacing": "space", "radius": "radius"}
    for group in ("colors", "spacing", "radius"):
        values = data.get(group, {})
        if not isinstance(values, dict):
            raise ValueError(f"{group} must be an object")
        for name, value in values.items():
            if not TOKEN.fullmatch(name):
                raise ValueError(f"invalid {group} token name: {name}")
            if group == "colors":
                if not isinstance(value, str) or not COLOR.fullmatch(value): raise ValueError(f"invalid color token: {name}")
                rendered = value
            else:
                if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 512: raise ValueError(f"{group} values must be numbers from 0 to 512")
                rendered = f"{value:g}px"
            lines.append(f"  --{css_prefix[group]}-{name}: {rendered};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--css", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    report = validate(data)
    args.css.parent.mkdir(parents=True, exist_ok=True)
    args.css.write_text(css(data), encoding="utf-8")
    payload = {"name": data["name"], "direction": data["direction"], "contrast_pairs": report, "all_pairs_pass": all(p["pass"] for p in report)}
    rendered = json.dumps(payload, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if payload["all_pairs_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
