#!/usr/bin/env python
"""Bundles the lucide icons we actually use into src/scripts/icons.js.

Icons get inlined into the JS bundle rather than fetched at runtime, so they are available
offline (the service worker only ever caches what has already been requested over the network).
Run `npm run icons` after adding an icon to a template.
"""

import glob
import json
import os
import re
import sys

# the lucide repo lives next to our code checkout: git clone git@github.com:lucide-icons/lucide.git
LUCIDE_PATH = os.environ.get("LUCIDE_PATH", os.path.join(os.path.dirname(__file__), "..", "..", "lucide", "icons"))

# icons referenced dynamically, which we can't pick up with the regexes below
DYNAMIC_ICONS = {
    "chevron-down",
    "chevron-up",
    "eye",
    "eye-off",
}


def extract_icon_names():
    """greps icon names out of our source: <Icon name="..."/> widgets, plus any static
    icon="..." or icon: "..." reference (e.g. the propIcons map), skipping bound :name/:icon props"""
    icon_re = re.compile(r"<Icon(?:[^\>]|\n)+(?<!\:)name=\"([^\"]*)\"")
    # lucide names are kebab-case, so this won't pick up stray non-icon attributes
    icon_attr_re = re.compile(r"(?<![\w:])icon\s*[=:]\s*\"([a-z0-9-]+)\"")

    icons = set(DYNAMIC_ICONS)
    for file in glob.glob("src/**/*.vue", recursive=True) + glob.glob("src/**/*.js", recursive=True):
        contents = open(file, "r").read()
        icons = icons | set(icon_re.findall(contents))
        icons = icons | set(icon_attr_re.findall(contents))
    return icons


if __name__ == "__main__":
    icon_names = extract_icon_names()
    svg_re = re.compile("<svg[^>]*>(?P<contents>(\n|.)*)</svg>")

    icons_data = {}
    missing = []

    for icon_name in sorted(icon_names):
        if not icon_name:
            continue

        src = os.path.join(LUCIDE_PATH, f"{icon_name}.svg")
        if not os.path.exists(src):
            missing.append(icon_name)
            print(f"Warning: Missing {src}")
            continue

        source = open(src, "r").read()
        svg_contents = svg_re.search(source).group("contents").strip()
        icons_data[icon_name] = {"svg": svg_contents}

    # Local dev discovers icons on the fly, so only write the bundle when asked (--write).
    # A bare run still surfaces the missing-icon warnings above without leaving git noise.
    if "--write" not in sys.argv:
        print(f"Icons from {os.path.normpath(LUCIDE_PATH)}:")
        for icon_name in sorted(icons_data):
            print(f"  {icon_name}")
        print(f"Found {len(icons_data)} icons. Pass --write to update src/scripts/icons.js.")
        sys.exit(0)

    with open(os.path.join("src", "scripts", "icons.js"), "w") as f:
        f.write(f"export default {json.dumps(icons_data)};\n")

    print(f"Wrote {len(icons_data)} icons to src/scripts/icons.js")
    sys.exit(1 if missing else 0)
