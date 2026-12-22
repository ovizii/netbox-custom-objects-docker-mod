#!/usr/bin/env python3
"""Fail-closed validation of the pinned plugin against upstream's matrix."""

import json
import re
import sys
import urllib.request
from pathlib import Path

COMPATIBILITY_URL = (
    "https://raw.githubusercontent.com/netboxlabs/netbox-custom-objects/"
    "main/COMPATIBILITY.md"
)
RUN_FILE = Path("root/etc/s6-overlay/s6-rc.d/netbox-custom-objects/run")
TARGET_FILE = Path("compatibility-target.json")
PACKAGE = "netboxlabs-netbox-custom-objects"


def version(value: str) -> tuple[int, ...]:
    match = re.fullmatch(r"(\d+(?:\.\d+){1,2})", value)
    if not match:
        raise ValueError(f"unsupported numeric version: {value!r}")
    return tuple(int(part) for part in match.group(1).split("."))


def netbox_bound(value: str, *, upper: bool) -> tuple[int, ...]:
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+|x)", value)
    if not match:
        raise ValueError(f"unsupported NetBox matrix version: {value!r}")
    major, minor, patch = match.groups()
    if patch == "x":
        return (int(major), int(minor), 999999 if upper else 0)
    return (int(major), int(minor), int(patch))


def main() -> int:
    source = RUN_FILE.read_text(encoding="utf-8")
    pins = re.findall(
        rf'requirement="{re.escape(PACKAGE)}==([^"]+)"', source
    )
    if len(pins) != 1:
        raise ValueError(f"expected exactly one pinned {PACKAGE} requirement")
    plugin_version = pins[0]
    target = json.loads(TARGET_FILE.read_text(encoding="utf-8"))
    netbox_version = version(target["netbox"])
    python_version = version(target["python"])

    request = urllib.request.Request(
        COMPATIBILITY_URL, headers={"Accept": "text/plain"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise ValueError(f"upstream compatibility fetch returned {response.status}")
        markdown = response.read().decode("utf-8")

    rows = []
    for line in markdown.splitlines():
        if not line.startswith("|"):
            continue
        columns = [cell.strip() for cell in line.strip("|").split("|")]
        if len(columns) == 4 and columns[0] == plugin_version:
            rows.append(columns)
    if len(rows) != 1:
        raise ValueError(
            f"upstream compatibility matrix must contain exactly one row "
            f"for plugin {plugin_version}; found {len(rows)}"
        )

    _, minimum_netbox, maximum_netbox, minimum_python = rows[0]
    if not (
        netbox_bound(minimum_netbox, upper=False)
        <= netbox_version
        <= netbox_bound(maximum_netbox, upper=True)
    ):
        raise ValueError(
            f"plugin {plugin_version} does not support target NetBox "
            f"{target['netbox']} ({minimum_netbox} through {maximum_netbox})"
        )
    if python_version < version(minimum_python):
        raise ValueError(
            f"plugin {plugin_version} requires Python {minimum_python} or newer; "
            f"target is {target['python']}"
        )
    print(
        f"Plugin {plugin_version} is compatible with NetBox "
        f"{target['netbox']} and Python {target['python']} "
        f"(upstream matrix: {minimum_netbox}–{maximum_netbox}, "
        f"Python >= {minimum_python})."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Compatibility validation failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
