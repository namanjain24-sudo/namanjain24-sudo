#!/usr/bin/env python3
"""
Counts the open-source record, from GitHub, so the card cannot drift.

The number on the card used to be typed by hand. It said 27 merged across 6
organizations. The real figure on the day this was written was 41 across ten
public projects: Kolibri had gone 3 → 9 and RUXAILAB 6 → 9 since the README
was last touched, and Jaeger, Flatcar, Headlamp and Kubeflow had never been
mentioned at all. A hand-typed number does not go wrong loudly; it just
quietly understates the thing it exists to advertise.

So it is queried instead, and `.github/workflows/cards.yml` re-runs this on a
schedule and commits only when a count actually changes.

Two filters carry the whole correctness burden:

  -user:namanjain24-sudo   contributions to other people's repositories, not
                           to his own, which is what "open source contributor"
                           is understood to mean.

  is:public                a token that can see private repositories will
                           happily count pull requests in them. One of them is
                           a client's, with 26 merged pull requests in it. That
                           work is real and it is not for a public card, and
                           naming the repository would leak it.

Run `python3 cards/oss.py` to refresh cards/oss.json; build.py reads the JSON,
so the cards still build with no network and no token.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER = "namanjain24-sudo"
OUT = Path(__file__).parent / "oss.json"

# Owners worth naming on the card. Anything merged outside this map still
# counts towards the total — it is simply not named, which keeps a peer's
# personal repository from sitting on the profile next to Apache.
ORGS = {
    "apache": "Apache",
    "ruxailab": "RUXAILAB",
    "learningequality": "Kolibri",
    "jaegertracing": "Jaeger",
    "asyncapi": "AsyncAPI",
    "kubernetes-sigs": "Kubernetes SIGs",
    "kubeflow": "Kubeflow",
    "flatcar": "Flatcar",
    "tin-computer": "Tin",
    "electron": "Electron",
    "json-schema-org": "JSON Schema",
}


def search(query: str) -> dict:
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "per_page": 100}
    )
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def owners(items: list) -> dict[str, int]:
    counts: dict[str, int] = {}
    for it in items:
        owner = it["repository_url"].split("/repos/")[1].split("/")[0].lower()
        counts[owner] = counts.get(owner, 0) + 1
    return counts


def collect() -> dict:
    base = f"author:{USER} is:pr is:public -user:{USER}"
    merged = search(f"{base} is:merged")
    review = search(f"{base} is:open")

    by_owner = owners(merged["items"])
    named = [
        (ORGS[o], n) for o, n in sorted(by_owner.items(), key=lambda kv: -kv[1]) if o in ORGS
    ]

    return {
        "merged": merged["total_count"],
        "in_review": review["total_count"],
        "projects": len(by_owner),
        "orgs": [name for name, _ in named],
        "breakdown": {name: n for name, n in named},
    }


def main() -> None:
    try:
        data = collect()
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, TimeoutError) as e:
        # A failed refresh must never blank the card. Keep what is on disk and
        # say why, so a red workflow run is about the query, not the profile.
        print(f"refresh failed ({e}); leaving {OUT.name} as it is")
        raise SystemExit(1)

    before = json.loads(OUT.read_text()) if OUT.exists() else None
    OUT.write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data, indent=2))
    if before != data:
        print("\nchanged — rebuild the cards")


if __name__ == "__main__":
    main()
