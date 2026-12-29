#!/usr/bin/env python3

import json
import os
import re
from urllib.request import Request, urlopen


REPOSITORY = "PixelOS-AOSP/official_devices"
TEMPLATE = 'build:\n  type: "user"\n'


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

    request = Request(
        f"https://api.github.com/repos/{REPOSITORY}/contents/API/devices",
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urlopen(request) as response:
        entries = json.load(response)

    wanted = set()
    for entry in entries:
        if not entry["name"].endswith(".json"):
            continue

        with urlopen(entry["download_url"]) as response:
            device = json.load(response)

        if device.get("active") is not True:
            continue

        codename = (device.get("codename") or "").strip()
        if codename:
            wanted.add(codename)

    current = {}
    for file_name in os.listdir(root):
        if not file_name.endswith(".yaml"):
            continue
        current[file_name.removesuffix(".yaml")] = file_name

    for name in sorted(wanted - set(current)):
        with open(f"{root}/{name}.yaml", "w") as f:
            f.write(TEMPLATE)
        print(f"created {name}.yaml")

    for name in sorted(set(current) - wanted):
        os.remove(f"{root}/{current[name]}")
        print(f"deleted {current[name]}")

    for file_name in sorted(os.listdir(root)):
        if not file_name.endswith(".yaml"):
            continue

        with open(f"{root}/{file_name}", "r") as f:
            contents = f.read()

        if re.search(r'^\s*type:\s*"?eng"?\s*$', contents, flags=re.MULTILINE):
            raise Exception(f"{file_name} has eng build type, not allowed in release_config")


if __name__ == "__main__":
    main()
