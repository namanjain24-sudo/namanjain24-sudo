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


def language_of(full_name: str) -> str | None:
    """A repository's primary language, or None if it cannot be read."""
    req = urllib.request.Request(
        f"https://api.github.com/repos/{full_name}",
        headers={"Accept": "application/vnd.github+json"},
    )
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r).get("language")
    except Exception:
        # One unreadable repository must not fail the whole refresh; the card
        # simply shows no language for that org.
        return None


def repo_of(item: dict) -> tuple[str, str]:
    """(owner, repo) from a search result's repository_url."""
    owner, repo = item["repository_url"].split("/repos/")[1].split("/")[:2]
    return owner.lower(), repo


def collect() -> dict:
    base = f"author:{USER} is:pr is:public -user:{USER}"
    merged = search(f"{base} is:merged")
    review = search(f"{base} is:open")

    by_owner = owners(merged["items"])

    # Which repositories sit under each named org, so the card can say
    # "Apache 15" and still show that it means datafusion and airflow.
    repos: dict[str, list[str]] = {}
    for it in merged["items"]:
        owner, repo = repo_of(it)
        if owner in ORGS:
            names = repos.setdefault(ORGS[owner], [])
            if repo not in names:
                names.append(repo)

    named = [
        (ORGS[o], n) for o, n in sorted(by_owner.items(), key=lambda kv: -kv[1]) if o in ORGS
    ]

    # The titles are the part a count cannot carry. "41 merged" says how
    # much; "require ownership to update a user document" says what kind.
    # Sorted by merge time so the card shows the most recent work.
    recent = sorted(
        (it for it in merged["items"] if repo_of(it)[0] in ORGS),
        key=lambda it: it.get("closed_at") or "",
        reverse=True,
    )
    # One per repository: three lines from the same repo says less about the
    # spread of the work than three lines from three.
    latest, seen = [], set()
    for it in recent:
        repo = repo_of(it)[1]
        if repo in seen:
            continue
        seen.add(repo)
        latest.append({"repo": repo, "title": it["title"], "url": it["html_url"]})
        if len(latest) == 3:
            break

    # What is still open, by org. Worth its own line: the in-review work is
    # at Kubernetes SIGs, Kubeflow and Flatcar, none of which appear in the
    # merged breakdown, so the card was showing none of it.
    pending: dict[str, int] = {}
    for it in review["items"]:
        owner = repo_of(it)[0]
        if owner in ORGS:
            pending[ORGS[owner]] = pending.get(ORGS[owner], 0) + 1
    pending = dict(sorted(pending.items(), key=lambda kv: -kv[1]))

    # The language each contribution was written in, from the repository's
    # own primary language. Five of them across these projects, which is the
    # part of the record a count of pull requests says nothing about.
    langs: dict[str, list[str]] = {}
    for org, names in repos.items():
        for repo in names:
            owner = next(o for o, d in ORGS.items() if d == org)
            lang = language_of(f"{owner}/{repo}")
            if lang and lang not in langs.setdefault(org, []):
                langs[org].append(lang)

    return {
        "merged": merged["total_count"],
        "in_review": review["total_count"],
        "projects": len(by_owner),
        "orgs": [name for name, _ in named],
        "breakdown": {name: n for name, n in named},
        "repos": repos,
        "languages": langs,
        "pending": pending,
        "latest": latest,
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
