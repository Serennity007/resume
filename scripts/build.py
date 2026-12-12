#!/usr/bin/env python3
"""Generate a print-ready index.html from data/resume.json.

Usage:
    python scripts/build.py
    python scripts/build.py --check   # fail if index.html is out of date

The JSON file is the single source of truth. Edit it, then rebuild.
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "resume.json"
OUT = ROOT / "index.html"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def link(url: str, label: str | None = None, cls: str = "") -> str:
    text = esc(label if label is not None else url)
    klass = f' class="{cls}"' if cls else ""
    return f'<a href="{esc(url)}"{klass} target="_blank" rel="noopener noreferrer">{text}</a>'


def bullets(items: list[str]) -> str:
    if not items:
        return ""
    lis = "".join(f"<li>{esc(item)}</li>" for item in items)
    return f'<ul class="bullets">{lis}</ul>'


def section(title: str, body: str, anchor: str) -> str:
    return f"""
    <section class="section" id="{anchor}">
      <div class="section-title"><span>{esc(title)}</span></div>
      {body}
    </section>"""


def build_html(data: dict) -> str:
    basics = data["basics"]
    stats = data.get("stats", [])

    contact_parts = [
        f'<a href="mailto:{esc(basics["email"])}">{esc(basics["email"])}</a>',
        link(basics["github"], "github.com/Serennity007"),
        link(basics["website"], "Portfolio"),
        esc(basics["location"]),
    ]
    contact = " · ".join(contact_parts)

    stat_html = "".join(
        f'<div class="stat"><strong>{esc(item["value"])}</strong><span>{esc(item["label"])}</span></div>'
        for item in stats
    )

    education = []
    for item in data.get("education", []):
        school = esc(item["school"])
        if item.get("school_zh"):
            school += f' <span class="cn-inline">{esc(item["school_zh"])}</span>'
        education.append(
            f"""
        <article class="entry">
          <div class="entry-head"><h3>{school}</h3><span class="period">{esc(item["period"])}</span></div>
          <p class="entry-sub">{esc(item["degree"])}</p>
          {bullets(item.get("details", []))}
        </article>"""
        )

    research = []
    for item in data.get("research", []):
        research.append(
            f"""
        <article class="entry">
          <div class="entry-head"><h3>{esc(item["title"])}</h3><span class="period">{esc(item["period"])}</span></div>
          <p class="entry-sub">{esc(item["role"])}</p>
          {bullets(item.get("details", []))}
        </article>"""
        )
    publications = data.get("publications", [])
    if publications:
        pub_items = "".join(
            f'<li><strong>{esc(pub["title"])}</strong> · {esc(pub["venue"])}'
            f'<span class="pub-note">{esc(pub.get("note", ""))}</span></li>'
            for pub in publications
        )
        research.append(f'<ul class="publications">{pub_items}</ul>')

    projects = []
    for item in data.get("projects", []):
        projects.append(
            f"""
        <article class="project">
          <div class="entry-head">
            <h3>{link(item["url"], item["name"], "project-link")}</h3>
            <span class="meta">{esc(item.get("meta", ""))}</span>
          </div>
          {bullets(item.get("details", []))}
        </article>"""
        )
    cli = data.get("cli_tools", [])
    if cli:
        chips = "".join(
            f'<li>{link(tool["url"], tool["name"], "cli-link")}<span>{esc(tool["desc"])}</span></li>'
            for tool in cli
        )
        projects.append(
            f"""
        <div class="cli">
          <p class="cli-title">npm CLI tools · <code>npx @liangzhengtao/&lt;tool&gt;</code></p>
          <ul class="cli-grid">{chips}</ul>
        </div>"""
        )

    experience = []
    for item in data.get("experience", []):
        experience.append(
            f"""
        <article class="entry">
          <div class="entry-head">
            <h3>{esc(item["company"])} <span class="entry-loc">{esc(item.get("location", ""))}</span></h3>
            <span class="period">{esc(item.get("period", ""))}</span>
          </div>
          <p class="entry-sub">{esc(item["role"])}</p>
          {bullets(item.get("details", []))}
        </article>"""
        )

    awards = []
    for group in data.get("awards", []):
        items = "".join(f"<li>{esc(item)}</li>" for item in group["items"])
        awards.append(
            f'<div class="award-group"><h4>{esc(group["group"])}</h4><ul class="bullets">{items}</ul></div>'
        )

    skill_rows = "".join(
        f'<div class="skill-row"><span class="skill-label">{esc(row["group"])}</span>'
        f'<span class="skill-items">{esc(" · ".join(row["items"]))}</span></div>'
        for row in data.get("skills", [])
    )
    languages = " · ".join(f'{esc(lang["name"])} ({esc(lang["level"])})' for lang in data.get("languages", []))

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Liang Zhengtao — Resume</title>
  <meta name="description" content="Resume of Liang Zhengtao: AI research, LLM agents, RAG and open-source engineering." />
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <div class="toolbar">
    <a class="btn" href="resume.pdf" download>Download PDF</a>
    <a class="btn ghost" href="https://github.com/Serennity007">GitHub ↗</a>
  </div>

  <main class="page">
    <header class="masthead">
      <div class="identity">
        <p class="eyebrow">RESUME · 2026</p>
        <h1>Liang Zhengtao <span class="cn">{esc(basics["name_zh"])}</span></h1>
        <p class="role">{esc(basics["label"])}</p>
        <p class="contact">{contact}</p>
      </div>
      <div class="monogram" aria-hidden="true">LZ</div>
    </header>

    <p class="summary">{esc(basics["summary"])}</p>

    <div class="stats">{stat_html}</div>

    {section("Education", "".join(education), "education")}
    {section("Research & Publications", "".join(research), "research")}
    {section("Selected Open Source", "".join(projects), "projects")}
    {section("Experience", "".join(experience), "experience")}
    {section("Awards", '<div class="awards">' + "".join(awards) + "</div>", "awards")}
    {section("Skills", f'<div class="skills">{skill_rows}<div class="skill-row"><span class="skill-label">Languages</span><span class="skill-items">{languages}</span></div></div>', "skills")}

    <footer class="footer">
      <span>Liang Zhengtao · {esc(basics["location"])}</span>
      <span>Source: {link("https://github.com/Serennity007/resume", "github.com/Serennity007/resume")}</span>
    </footer>
  </main>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if index.html would change")
    args = parser.parse_args()

    data = json.loads(DATA.read_text(encoding="utf-8"))
    rendered = build_html(data)

    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != rendered:
            print("index.html is out of date; run `python scripts/build.py`", file=sys.stderr)
            return 1
        print("index.html is up to date")
        return 0

    OUT.write_text(rendered, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(rendered):,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
