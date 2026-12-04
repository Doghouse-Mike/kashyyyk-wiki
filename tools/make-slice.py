#!/usr/bin/env python3
"""Build content/ for the Quartz site from a slice of the Kashyyyk vault.

    make-slice.py VAULT CONTENT

The whole vault (262k notes) is far too big for Quartz and GitHub Pages, so the
site carries only the GM-facing part: planet cheatsheets, Canon planets and
species, and the Bases that work on them. Every link to a note outside that
slice is pointed at the same article on Wookieepedia (from the note's `source`
property), so nothing on the site is a dead link.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

FOLDERS = ["Cheatsheets/Canon", "Cheatsheets/Legends", "Canon/Planets", "Canon/Species"]
BASES = ["Planets.base", "Species.base"]  # Planet lookup needs Obsidian's sidebar

# Lookup copies used only by Obsidian's sidebar Base; on the site they just repeat other fields
DROP = ("native_species_names", "species_names", "place_names", "route_names", "ruler_names",
        "generated_by")
DROP_RE = re.compile(r"^(?:%s):.*\n(?:  - .*\n)*" % "|".join(DROP), re.M)
LINK = re.compile(r"(!?)\[\[([^\[\]]+?)\]\]")
SOURCE = re.compile(r'^source: "?([^"\n]+)"?$', re.M)
ARCHIVED = re.compile(r"^archived: (\S+)$", re.M)


def split_front(text: str) -> tuple[str, str]:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[: end + 5], text[end + 5 :]
    return "", text


def main():
    vault, content = Path(sys.argv[1]), Path(sys.argv[2])
    if content.exists():
        shutil.rmtree(content)
    content.mkdir(parents=True)

    # Where every note in the vault lives on Wookieepedia
    sources: dict[str, str] = {}
    for note in vault.rglob("*.md"):
        if note.is_relative_to(vault / ".git"):
            continue
        with note.open(encoding="utf-8") as fh:
            head = fh.read(1500)
        m = SOURCE.search(head)
        if m:
            sources[note.stem] = m.group(1)

    notes = [n for f in FOLDERS for n in sorted((vault / f).rglob("*.md"))]
    inside = {n.stem for n in notes}
    out_links = 0

    def fix(m: re.Match, in_front: bool) -> str:
        nonlocal out_links
        embed, inner = m.groups()
        target, sep, text = re.split(r"(\\?\|)", inner, maxsplit=1) if "|" in inner else (inner, "", "")
        name = target.split("#", 1)[0].strip()
        if not name or name in inside:
            return m.group(0)
        out_links += 1
        if embed:
            return ""
        label = text or target.replace("#", " > ")
        if in_front:
            return label
        url = sources.get(name)
        if not url:
            return label
        label = label.replace("[", "(").replace("]", ")")
        return f"[{label}](<{url}>)"

    for note in notes:
        text = note.read_text(encoding="utf-8")
        front, body = split_front(text)
        front = DROP_RE.sub("", LINK.sub(lambda m: fix(m, True), front))
        body = LINK.sub(lambda m: fix(m, False), body)
        # Page dates: the article's archive date (the site has no git history)
        a = ARCHIVED.search(front)
        if a and not re.search(r"^modified:", front, re.M):
            front = front[:-4] + f"modified: {a.group(1)}\n---\n"
        dest = content / note.relative_to(vault)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(front + body, encoding="utf-8")

    (content / "Bases").mkdir()
    for b in BASES:
        shutil.copy2(vault / "Bases" / b, content / "Bases" / b)

    (content / "index.md").write_text(HOME.format(planets=len(list((vault / "Canon/Planets").glob("*.md"))),
                                                  sheets=sum(1 for n in notes if "Cheatsheets" in n.parts)),
                                      encoding="utf-8")
    print(f"{len(notes)} notes in {content}; {out_links:,} links pointed at Wookieepedia", file=sys.stderr)


HOME = """---
title: Kashyyyk Vault
quartz-properties: false
---
A game master's slice of [Wookieepedia](https://starwars.fandom.com), the Star Wars wiki, from the [Kashyyyk Vault](https://github.com/Doghouse-Mike/kashyyyk-vault): an offline Obsidian copy of all ~262,000 articles. The full vault is far too big to publish as a website, so this site carries the parts most useful at the table; links to anything else go to the article on Wookieepedia.

## What's here

- **[[Cheatsheets/Canon/index|Planet cheatsheets: Canon]]** and **[[Cheatsheets/Legends/index|Legends]]**: {sheets:,} quick-reference sheets. Location, world, people and power, trade, and for the better-documented planets a breakdown per era.
- **[[Canon/Planets/index|Canon planets]]** ({planets:,} articles) and **[[Canon/Species/index|Canon species]]**.
- **Bases**: [[Bases/Planets.base|Planets]] (sortable by region, grid square and trade) and [[Bases/Species.base|Species]].
- Each cheatsheet lists its species, trade routes and rulers as properties. In the [Obsidian vault](https://github.com/Doghouse-Mike/kashyyyk-vault), the Planet lookup Base turns those around: open a species or trade route and see every planet linked to it.

> [!warning] Era summaries are machine-made
> The per-era sections of the cheatsheets were summarised from the articles by a small local language model. They are usually right and occasionally wrong; check the planet's article before relying on a detail.

## Licence

Text from Wookieepedia, by its contributors, under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Each page's `source` property links to the original article and its history. Unofficial fan project, not affiliated with Lucasfilm, Disney or Fandom.
"""

if __name__ == "__main__":
    main()
