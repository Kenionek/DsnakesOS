#!/usr/bin/env python3
"""Turns docs/guide/*.md into the help pages that come with DsnakesOS, and
docs/guide/LANGUAGE/*.md into the translated ones.
Knows just the Markdown used there.   make-help.py [--check]"""
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
SOURCE = ROOT / "docs/guide"
OUT = ROOT / "settings/rootfs/usr/share/dsnakesos/help"
# The menu, in this order
LANGUAGES = {
    "en": {"name": "English", "start": "Start here", "search": "Search all guides", "found": "Found", "none": "Nothing found"},
    "nl": {"name": "Nederlands", "start": "Begin hier", "search": "Zoek in alle gidsen", "found": "Gevonden", "none": "Niets gevonden"},
    "pl": {"name": "Polski", "start": "Zacznij tutaj", "search": "Szukaj we wszystkich poradnikach", "found": "Znaleziono", "none": "Nic nie znaleziono"},
}
PAGES = ["index", "windows", "apps", "windows-programs", "gaming", "shortcuts", "dsnakes", "safety", "fix", "commands", "install"]


def inline(text):
    code = []

    def keep(m):
        code.append(f"<code>{m[1]}</code>")
        return f"\0{len(code) - 1}\0"
    text = re.sub(r"`([^`]+)`", keep, html.escape(text.replace("\\|", "|"), False))
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^\]]+)\]\(([a-z-]+)\.md\)", r'<a href="\2.html">\1</a>', text)
    text = re.sub(r"\[([^\]]+)\]\((https://[^)\s\"]+)\)", r'<a href="\2">\1</a>', text)
    return re.sub("\0(\\d+)\0", lambda m: code[int(m[1])], text)


def plain(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", inline(text)))).strip()


def source(name, language):
    """The guide in that language; English when it isn't translated."""
    path = SOURCE / ("" if language == "en" else language) / f"{name}.md"
    return path if path.exists() else SOURCE / f"{name}.md"


def title_of(name, language):
    return re.match(r"# (.+)", source(name, language).read_text())[1]


def address(name, language, to):
    """From a page in one language to a page in another, or to the English one."""
    to = "en" if source(name, to) == SOURCE / f"{name}.md" else to
    return ("" if language == "en" else "../") + ("" if to == "en" else to + "/") + f"{name}.html" if to != language else f"{name}.html"


def convert(name, language):
    """Returns the page, and what can be found on it as [title, anchor, text]."""
    md = source(name, language).read_text()
    say = LANGUAGES[language]
    out, found, table, items = [], [], False, False
    title, slug = title_of(name, language), ""
    for line in [*md.splitlines(), ""]:
        if table and not line.startswith("|"):
            out.append("</tbody></table>")
            table = False
        if items and not line.startswith("- "):
            out.append("</ul>")
            items = False
        if line.startswith("# "):
            out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("## "):
            slug = re.sub(r"\W+", "-", line[3:].lower()).strip("-")
            out.append(f'<h2 id="{slug}">{inline(line[3:])}</h2>')
            found.append([line[3:], slug, title])
        elif line.startswith("|---"):
            continue
        elif line.startswith("|"):
            raw = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
            cells = [inline(c) for c in raw]
            if not table:
                out.append("<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in cells) + "</tr></thead><tbody>")
                table = True
            else:
                out.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
                found.append([plain(raw[0]), slug, " - ".join(plain(c) for c in raw[1:])])
        elif line.startswith("- "):
            if not items:
                out.append("<ul>")
                items = True
            out.append(f"<li>{inline(line[2:])}</li>")
            if name != "index":
                found.append([title, slug, plain(line[2:])])
        elif line.startswith("> "):
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>")
        elif line:
            out.append(f"<p>{inline(line)}</p>")
            if name != "index":
                found.append([title, slug, plain(line)])
    nav = "".join(f'<a href="{address(p, language, language)}"{" class=on" if p == name else ""}>{say["start"] if p == "index" else inline(title_of(p, language))}</a>' for p in PAGES)
    others = " ".join(f'<a href="{address(name, language, code)}" lang="{code}">{LANGUAGES[code]["name"]}</a>' for code in LANGUAGES if code != language and (code == "en" or source(name, code) != SOURCE / f"{name}.md"))
    body = re.sub(r'href="([a-z-]+)\.html"', lambda m: f'href="{address(m[1], language, language)}"', chr(10).join(out))
    return f"""<!doctype html>
<html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{html.escape(title)} - DsnakesOS</title>
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:#141a17;color:#ecefed;font:16px/1.55 Inter,system-ui,sans-serif;display:grid;grid-template-columns:240px minmax(0,860px);gap:48px;padding:40px}}
nav{{position:sticky;top:40px;align-self:start;display:grid;gap:4px}}nav a{{color:#a0a8a3;text-decoration:none;padding:7px 14px;border-radius:12px}}nav a:hover{{background:#232a26;color:#ecefed}}nav a.on{{background:#263a2b;color:#ecefed}}.others{{margin-top:16px;font-size:14px}}main a{{color:#7fd487}}li{{margin:7px 0;color:#c9d0cb}}b{{color:#ecefed}}
input{{background:#202723;border:1px solid #39413c;color:inherit;font:inherit;border-radius:21px;padding:9px 16px;width:100%;margin-bottom:12px}}input:focus{{outline:2px solid #4caf50}}
h1{{font-size:34px;margin:0 0 12px}}h2{{font-size:22px;margin:44px 0 12px}}p{{color:#c9d0cb}}
table{{width:100%;border-collapse:separate;border-spacing:0 6px}}th{{text-align:left;color:#a0a8a3;font-size:13px;font-weight:500;padding:0 16px}}
td{{background:#1d2420;padding:12px 16px;vertical-align:top}}td:first-child{{border-radius:14px 0 0 14px;width:36%}}td:last-child{{border-radius:0 14px 14px 0}}#found a{{display:block;background:#1d2420;border-radius:14px;padding:12px 16px;margin:6px 0;text-decoration:none;color:#c9d0cb}}#found a:hover{{background:#27302b}}#found b{{display:block}}
code{{font:14px/1.5 "JetBrains Mono","Noto Sans Mono",monospace;color:#8fd694;overflow-wrap:anywhere}}
blockquote{{margin:20px 0;padding:14px 18px;border-radius:16px;background:#1f2f22}}
@media(max-width:900px){{body{{display:block;padding:20px}}nav{{position:static;margin-bottom:28px}}}}
</style></head><body>
<nav><input type="search" placeholder="{say["search"]}" aria-label="{say["search"]}">{nav}<div class="others">{others}</div></nav>
<main>{body}</main><main id="found" hidden></main>
<script src="search.js"></script></body></html>
""", [[name, *f] for f in found]


SEARCH = """const box = document.querySelector("input"), [page, found] = document.querySelectorAll("main");
box.oninput = () => {
  const words = box.value.toLowerCase().split(/\\s+/).filter(Boolean);
  page.hidden = words.length > 0; found.hidden = !words.length; found.replaceChildren();
  if (!words.length) return;
  const hits = GUIDES.filter(g => words.every(w => (g[1] + " " + g[3]).toLowerCase().includes(w))).slice(0, 40);
  const h = document.createElement("h1"); h.textContent = hits.length ? FOUND : NONE; found.append(h);
  for (const [file, title, anchor, text] of hits) {
    const a = document.createElement("a"), b = document.createElement("b");
    a.href = file + (anchor ? "#" + anchor : ""); b.textContent = title; a.append(b, text);
    a.onclick = () => { box.value = ""; box.oninput(); }; found.append(a);
  }
};
"""

files = {}
for lang, texts in LANGUAGES.items():
    folder = "" if lang == "en" else lang + "/"
    index = []
    for page_name in PAGES:
        if lang == "en" or source(page_name, lang) != SOURCE / f"{page_name}.md":
            files[f"{folder}{page_name}.html"], entries = convert(page_name, lang)
        else:
            entries = convert(page_name, "en")[1]
        index += [[address(page_name, lang, lang), *e[1:]] for e in entries]
    files[f"{folder}search.js"] = f"const FOUND = {json.dumps(texts['found'], ensure_ascii=False)}, NONE = {json.dumps(texts['none'], ensure_ascii=False)};\nconst GUIDES = " + \
        json.dumps(index, ensure_ascii=False) + ";\n" + SEARCH
for name, text in files.items():
    for target in re.findall(r'href="([a-z./-]+\.html)"', text):
        assert os.path.normpath(os.path.join(os.path.dirname(name), target)) in files, f"{name}: link to missing page {target}"
assert {p.stem for p in SOURCE.glob("**/*.md")} == set(PAGES), "a guide is missing from PAGES"
if "--check" in sys.argv:
    old = [n for n, text in files.items() if not (OUT / n).exists() or (OUT / n).read_text() != text]
    sys.exit(f"out of date, run settings/make-help.py: {old}" if old else 0)
for n, text in files.items():
    (OUT / n).parent.mkdir(parents=True, exist_ok=True)
    (OUT / n).write_text(text)
