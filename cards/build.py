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



def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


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

    w, h = 880, 96
    body = f"""  <text class="s" x="30" y="38" font-size="15" font-weight="700" fill="{TEXT}">Open source</text>
  <text class="s" x="134" y="38" font-size="11.5" fill="{FAINT}">across {projects} public projects</text>
  <text class="m" x="30" y="68" font-size="12" fill="{MUTED}">{esc(pairs)}</text>
  <rect x="690" y="24" width="76" height="30" rx="8" fill="{GREEN}" fill-opacity="0.10" stroke="{GREEN}" stroke-opacity="0.28"/>
  <text class="m" x="728" y="43" font-size="13" font-weight="700" fill="{GREEN}" text-anchor="middle">{merged}</text>
  <text class="s" x="728" y="70" font-size="10.5" fill="{FAINT}" text-anchor="middle">merged</text>
  <rect x="778" y="24" width="76" height="30" rx="8" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-opacity="0.28"/>
  <text class="m" x="816" y="43" font-size="13" font-weight="700" fill="{BLUE}" text-anchor="middle">{review}</text>
  <text class="s" x="816" y="70" font-size="10.5" fill="{FAINT}" text-anchor="middle">in review</text>"""
    label = f"Open source: {merged} merged pull requests across {projects} public projects, {review} in review — {pairs}"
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
    print(f"wrote {len(written)} cards: {', '.join(written)}")


if __name__ == "__main__":
    main()
