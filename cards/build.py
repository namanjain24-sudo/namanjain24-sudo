#!/usr/bin/env python3
"""
Builds the SVG cards the profile README is made of.

The README used to carry a paragraph per project. Paragraphs are what every
generated profile has, and they are the first thing nobody reads. These cards
hold the same claims as data — one line, one number that can be checked, and
the stack — in the visual language of cards/hero.svg.

The project numbers live in PROJECTS below; the open-source counts come from
cards/oss.json, which cards/oss.py refreshes from GitHub. Either way a claim is
changed in one place, never hunted through markup:

    python3 cards/build.py

Palette and type are GitHub's own dark tokens, so the cards sit on the page
rather than on top of it.
"""

import json
from pathlib import Path

OUT = Path(__file__).parent

BG_0, BG_1, BG_2 = "#0d1117", "#12181f", "#161b22"
BORDER = "#30363d"
TEXT, MUTED, FAINT = "#e6edf3", "#8b949e", "#6e7681"
BLUE, PURPLE, GREEN, AMBER = "#58a6ff", "#a371f7", "#3fb950", "#d29922"

FONTS = (
    ".s{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Ubuntu,sans-serif}"
    ".m{font-family:ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,monospace}"
)

# name, one line, the number that can be checked, stack, accent, live?
PROJECTS = [
    ("Boxoffice", "Ticketing where two taps on one seat cannot both win.",
     "5,000 users · 300 of 300 seats · 0 oversells",
     "React Native · Node · Postgres · Redis", BLUE, True),
    ("verbatim", "Meeting notes that cite their source or get dropped.",
     "precision 100% · grounding 100%",
     "Python · FastAPI · Qdrant · Whisper", PURPLE, False),
    ("ArchForge", "Plain English in, a verified architecture out.",
     "98% recall vs. real published systems",
     "React · React Flow · Node · Express", GREEN, True),
    ("Gauntlet", "Injection defenses, scored on attacks never seen.",
     "real-data AUC 0.56 → 0.81",
     "Python · scikit-learn · PyTorch", AMBER, True),
    ("Hindsight", "Market calls sealed before the outcome exists.",
     "14 live sources · 287 tests",
     "Python · FastAPI · Next.js", BLUE, True),
    ("Nova", "A visual builder that exports real code, not a demo.",
     "46 blocks · 24 templates · MIT",
     "React · TypeScript · Vite", PURPLE, False),
]

STACK = [
    ("Languages", "TypeScript · JavaScript · Python · Rust"),
    ("AI / ML", "LLMs · RAG · evals · grounding · PyTorch"),
    ("Frontend", "React · Next.js · Vite · Tailwind"),
    ("Backend", "Node · Express · FastAPI · REST · queues"),
    ("Data", "PostgreSQL · MongoDB · Qdrant · Pandas"),
    ("Infra", "Docker · GitHub Actions · Vercel · Playwright"),
]


# label, accent, output filename. These replace the shields.io badge row.
# Those badges were the one element on the page not in this palette — square
# corners, vendor logos, saturated colour — sitting directly between the hero
# and the open-source card, which are both in this one. A reader does not
# articulate "those are from a different design system", they just register
# that the page is slightly less considered than it looked.
LINKS = [
    ("Portfolio", BLUE, "link-portfolio"),
    ("Résumé", AMBER, "link-resume"),
    ("LinkedIn", PURPLE, "link-linkedin"),
    ("Email", GREEN, "link-email"),
    ("easycron-cli · npm", BLUE, "link-npm"),
]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def link_pill(label: str, accent: str) -> str:
    """One pill in the links row, sized to its text."""
    # 7px per character is close enough for this type at this size, and the
    # label is centred, so a pixel either way never shows.
    w = max(78, len(label) * 7 + 34)
    h = 34
    body = (
        f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{(h - 1) / 2}" '
        f'fill="{accent}" fill-opacity="0.10" stroke="{accent}" stroke-opacity="0.32"/>\n'
        f'  <text class="s" x="{w / 2}" y="{h / 2 + 4.5}" font-size="12.5" font-weight="600" '
        f'fill="{accent}" text-anchor="middle">{esc(label)}</text>'
    )
    # No card shell here: a pill is the shape, not a panel on a panel.
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(label)}">\n'
        f'  <defs><style>{FONTS}</style></defs>\n{body}\n</svg>\n'
    )


def shell(w: int, h: int, label: str, body: str) -> str:
    """A card: the gradient panel, the hairline border, the contents."""
    return f"""<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(label)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{BG_0}"/><stop offset="55%" stop-color="{BG_1}"/><stop offset="100%" stop-color="{BG_2}"/>
    </linearGradient>
    <style>{FONTS}</style>
  </defs>
  <rect width="{w}" height="{h}" rx="12" fill="url(#bg)" stroke="{BORDER}"/>
{body}
</svg>
"""


def project_card(name, line, proof, stack, accent, live) -> str:
    w, h = 430, 158
    # The accent rule under the title is the one piece of colour per card, so
    # six cards read as one set rather than six unrelated boxes.
    body = f"""  <text class="s" x="26" y="42" font-size="19" font-weight="700" fill="{TEXT}" letter-spacing="-0.2">{esc(name)}</text>
  <rect x="27" y="54" width="34" height="3" rx="1.5" fill="{accent}"/>
  <text class="s" x="26" y="82" font-size="12.5" fill="{MUTED}">{esc(line)}</text>
  <rect x="26" y="96" width="378" height="28" rx="7" fill="{accent}" fill-opacity="0.08" stroke="{accent}" stroke-opacity="0.22"/>
  <text class="m" x="40" y="114" font-size="11.5" font-weight="600" fill="{accent}">{esc(proof)}</text>
  <text class="m" x="26" y="142" font-size="10.5" fill="{FAINT}">{esc(stack)}</text>"""
    if live:
        body += f"""
  <circle cx="396" cy="37" r="3.5" fill="{GREEN}"/>
  <text class="m" x="388" y="41" font-size="10" fill="{GREEN}" text-anchor="end">live</text>"""
    return shell(w, h, f"{name} — {line} {proof}", body)


def oss_card() -> str:
    """
    Read from cards/oss.json, never typed here.

    cards/oss.py queries GitHub for the counts and a workflow re-runs it, so
    this card states what is true today rather than what was true the last
    time somebody remembered to edit it. The hand-typed version had drifted to
    27 merged across 6 when the real figure was 41 across seven.
    """
    data = json.loads((OUT / "oss.json").read_text())
    merged, review = data["merged"], data["in_review"]
    projects = data["projects"]
    pairs = " · ".join(f"{name} {n}" for name, n in data["breakdown"].items())

    w, h = 880, 424
    rows = list(data["breakdown"].items())
    top = max(n for _, n in rows) if rows else 1
    accents = [BLUE, PURPLE, GREEN, AMBER, BLUE, PURPLE]
    langs = data.get("languages", {})

    # A count says how much. A bar says how much relative to the rest, which
    # is what a reader actually wants and cannot get from six numbers in a row.
    # The language column is the part no count carries at all: these are five
    # different languages in other people's production code.
    bars = []
    for i, (name, n) in enumerate(rows):
        y = 104 + i * 27
        accent = accents[i % len(accents)]
        width = max(6, round(240 * n / top))
        names = data.get("repos", {}).get(name, [])
        # Only worth printing when it adds something: "Kolibri → kolibri" is
        # noise, "Apache → datafusion · airflow" is the repositories a reader
        # would otherwise have to go and look up.
        informative = len(names) > 1 or (
            names and names[0].lower() != name.lower().replace(" ", "")
        )
        repos = " · ".join(names) if informative else ""
        bars.append(
            f'  <text class="s" x="30" y="{y + 11}" font-size="12.5" font-weight="600" fill="{TEXT}">{esc(name)}</text>\n'
            f'  <rect x="150" y="{y + 1}" width="{width}" height="13" rx="3" fill="{accent}" fill-opacity="0.55"/>\n'
            f'  <text class="m" x="{150 + width + 10}" y="{y + 12}" font-size="11.5" font-weight="700" fill="{accent}">{n}</text>\n'
            f'  <text class="m" x="450" y="{y + 11}" font-size="10.5" fill="{MUTED}">{esc(" · ".join(langs.get(name, [])))}</text>\n'
            f'  <text class="m" x="600" y="{y + 11}" font-size="10.5" fill="{FAINT}">{esc(repos)}</text>'
        )

    # What is still open, and where. Without this the card showed none of the
    # in-review work, which is at Kubernetes SIGs, Kubeflow and Flatcar -
    # three projects that appear nowhere in the merged breakdown.
    pending = data.get("pending", {})
    pending_line = " · ".join(f"{name} {n}" for name, n in pending.items())

    # The titles are the part the numbers cannot carry: they show the kind of
    # work, which in other people's repositories is mostly correctness and
    # security rather than features.
    latest = []
    for i, pr in enumerate(data.get("latest", [])):
        y = 364 + i * 18
        title = pr["title"]
        if len(title) > 66:
            title = title[:65].rstrip() + "\u2026"
        latest.append(
            f'  <text class="m" x="30" y="{y}" font-size="10.5" fill="{MUTED}">{esc(pr["repo"])}</text>\n'
            f'  <text class="m" x="150" y="{y}" font-size="10.5" fill="{FAINT}">{esc(title)}</text>'
        )

    body = f"""  <text class="s" x="30" y="40" font-size="17" font-weight="700" fill="{TEXT}">Open source</text>
  <text class="s" x="30" y="62" font-size="12" fill="{MUTED}">Merged into other people's repositories — {projects} public projects.</text>
  <rect x="648" y="26" width="104" height="46" rx="10" fill="{GREEN}" fill-opacity="0.10" stroke="{GREEN}" stroke-opacity="0.30"/>
  <text class="m" x="700" y="52" font-size="21" font-weight="700" fill="{GREEN}" text-anchor="middle">{merged}</text>
  <text class="s" x="700" y="66" font-size="9.5" fill="{FAINT}" text-anchor="middle">merged</text>
  <rect x="766" y="26" width="84" height="46" rx="10" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-opacity="0.30"/>
  <text class="m" x="808" y="52" font-size="21" font-weight="700" fill="{BLUE}" text-anchor="middle">{review}</text>
  <text class="s" x="808" y="66" font-size="9.5" fill="{FAINT}" text-anchor="middle">in review</text>
{chr(10).join(bars)}
  <line x1="30" y1="276" x2="850" y2="276" stroke="{BORDER}"/>
  <text class="s" x="30" y="300" font-size="10" font-weight="700" fill="{FAINT}" letter-spacing="0.7">IN REVIEW</text>
  <text class="m" x="150" y="300" font-size="11" fill="{BLUE}">{esc(pending_line)}</text>
  <line x1="30" y1="318" x2="850" y2="318" stroke="{BORDER}"/>
  <text class="s" x="30" y="340" font-size="10" font-weight="700" fill="{FAINT}" letter-spacing="0.7">RECENTLY MERGED</text>
{chr(10).join(latest)}"""
    label = (
        f"Open source: {merged} merged pull requests across {projects} public projects, "
        f"{review} in review — {pairs}"
    )
    return shell(w, h, label, body)


def stack_card() -> str:
    w, h = 880, 150
    rows = []
    for i, (label, items) in enumerate(STACK):
        col, row = i % 2, i // 2
        x = 30 + col * 430
        y = 48 + row * 38
        rows.append(
            f'  <text class="s" x="{x}" y="{y}" font-size="11" font-weight="700" fill="{FAINT}" letter-spacing="0.6">{esc(label.upper())}</text>\n'
            f'  <text class="m" x="{x}" y="{y + 17}" font-size="11.5" fill="{MUTED}">{esc(items)}</text>'
        )
    body = f'  <text class="s" x="30" y="30" font-size="15" font-weight="700" fill="{TEXT}">Stack</text>\n' + "\n".join(rows)
    return shell(w, h, "Stack", body)


def main() -> None:
    written = []
    for name, line, proof, stack, accent, live in PROJECTS:
        path = OUT / f"{name.lower()}.svg"
        path.write_text(project_card(name, line, proof, stack, accent, live))
        written.append(path.name)
    (OUT / "oss.svg").write_text(oss_card())
    (OUT / "stack.svg").write_text(stack_card())
    written += ["oss.svg", "stack.svg"]
    for label, accent, name in LINKS:
        (OUT / f"{name}.svg").write_text(link_pill(label, accent))
        written.append(f"{name}.svg")
    print(f"wrote {len(written)} cards: {', '.join(written)}")


if __name__ == "__main__":
    main()
