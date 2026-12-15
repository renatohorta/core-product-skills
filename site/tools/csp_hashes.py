#!/usr/bin/env python3
"""Print the CSP source expressions ('sha256-...') for every inline <script> of an HTML file."""
import base64
import hashlib
import re
import sys


def inline_script_hashes(html):
    hashes = []
    for attrs, body in re.findall(r"<script([^>]*)>(.*?)</script>", html, flags=re.S):
        if re.search(r"\bsrc=", attrs) or not body.strip():
            continue
        digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
        hashes.append(f"'sha256-{digest}'")
    return sorted(set(hashes))


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(" ".join(inline_script_hashes(f.read())))
