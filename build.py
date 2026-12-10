#!/usr/bin/env python3
"""Build the landing pages from page.html and texts.json.

Usage: python3 build.py [-d]

  -d  first ask the running API (DABAFLOW_API_URL, default http://localhost:4322)
      for the diagram of the sample text and save it as site/assets/diagram.svg.
      The app draws only for who is signed in: DABAFLOW_EMAIL and
      DABAFLOW_PASSWORD are a development account of that app

Writes site/index.html (Italian) and site/en/index.html (English). Both are
generated: edit page.html or texts.json and run this again, never the output.
Needs only the Python standard library.
"""

import html
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SITE = HERE / "site"

# The product name: the pages say it only through this.
NAME = "Dabaflow"

# Line icons of the feature cards, drawn on a 24x24 grid.
ICONS = {
    "text": "M4 6h16M4 12h10M8 18h12",
    "tree": "M12 3v6M5 21v-6h14v6M12 9v6",
    "file": "M7 3h7l4 4v14H7zM14 3v4h4M10 12h5M10 16h5",
    "send": "M4 12 20 4l-5 16-3.5-6.5zM11.5 13.5 20 4",
    "folder": "M3 7h6l2 2h10v10H3zM3 11h18",
}

KEYWORDS = "PK|FK|NULL|UNIQUE|INDEX|AUTOINCREMENT|IDENTITY"
TOKEN = re.compile(r'(#.*$)|("[^"]*")|(\S+)')
DASHES = re.compile(r"^\s*-+\s*$")


def named(value):
    """The copy says {name} where the product is named."""
    if isinstance(value, str):
        return value.replace("{name}", NAME)
    if isinstance(value, list):
        return [named(item) for item in value]
    return value


def highlight(code: str) -> str:
    """Colour the sample the way the editor does: headings bold, keywords, signs, comments."""
    lines = code.split("\n")
    out = []
    for number, line in enumerate(lines):
        heading = line.strip() and not DASHES.match(line) and number + 1 < len(lines) and DASHES.match(lines[number + 1])
        if DASHES.match(line):
            out.append(f'<span class="c">{html.escape(line)}</span>')
            continue
        parts = []
        last = 0
        for index, m in enumerate(TOKEN.finditer(line)):
            parts.append(html.escape(line[last : m.start()]))
            last = m.end()
            text = html.escape(m.group(0))
            word = m.group(0)
            if m.group(1):
                css = "c"
            elif heading:
                css = "k" if word in ("view", "as") and index != len(line.split()) - 1 else "t"
            elif re.fullmatch(KEYWORDS, word, re.I) and index > 0:
                css = "k"
            elif re.fullmatch(r">?0?-0?<?|<-", word):
                css = "n"
            elif index > 0 and "." in word and not word.startswith("default="):
                css = "k"
            elif index > 0:
                css = "s"
            else:
                css = ""
            parts.append(f'<span class="{css}">{text}</span>' if css else text)
        out.append("".join(parts))
    return "\n".join(out)


def image_size(path: Path) -> tuple[int, int]:
    """Width and height of the drawing, read from the file: the page reserves the room before it loads."""
    size = re.search(r'<svg[^>]*\swidth="([\d.]+)"[^>]*\sheight="([\d.]+)"', path.read_text(encoding="utf-8"))
    return round(float(size.group(1))), round(float(size.group(2)))


def render(template: str, lang: str, texts: dict) -> str:
    texts = {key: named(value) for key, value in texts.items()}
    values = {k: v for k, v in texts.items() if isinstance(v, str)}
    values["name"] = NAME
    values["lang"] = lang
    values["base"] = "" if lang == "it" else "../"
    values["lang_switch"] = (
        '<strong>IT</strong><a href="en/" hreflang="en" lang="en">EN</a>'
        if lang == "it"
        else '<a href="../" hreflang="it" lang="it">IT</a><strong>EN</strong>'
    )
    values["code"] = highlight(texts["code"])
    # The headline is the first claim; the page script rotates the others in.
    values["h1"] = texts["claims"][0]
    values["claims"] = html.escape(json.dumps(texts["claims"], ensure_ascii=False))
    values["faq"] = "\n".join(f"          <details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in texts["faq"])
    for key in ("eyebrow", "description", "demo_alt", "video_label"):
        values[key] = html.escape(texts[key])
    width, height = image_size(SITE / "assets" / "diagram.svg")
    values["demo_width"], values["demo_height"] = str(width), str(height)
    values["steps"] = "\n".join(f"          <li><b>{i}</b><h3>{title}</h3><p>{text}</p></li>" for i, (title, text) in enumerate(texts["steps"], 1))
    # A group of features: an icon, a verb, and what it means in a few lines.
    values["groups"] = "\n".join(
        f'          <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[icon]}"/></svg>'
        f"<h3>{title}</h3><ul>" + "".join(f"<li>{item}</li>" for item in items) + "</ul></li>"
        for icon, title, items in texts["groups"]
    )

    def fill(match: re.Match) -> str:
        return values[match.group(1)]  # A missing text must stop the build.

    return re.sub(r"\{\{(\w+)\}\}", fill, template)


def fetch_diagram(code: str) -> None:
    """The sample text drawn by the app itself: the picture on the page is real output."""
    api = os.environ.get("DABAFLOW_API_URL", "http://localhost:4322").rstrip("/")
    email, password = os.environ.get("DABAFLOW_EMAIL"), os.environ.get("DABAFLOW_PASSWORD")
    if not email or not password:
        sys.exit("DABAFLOW_EMAIL and DABAFLOW_PASSWORD are needed: see -h.")
    headers = {"content-type": "application/json"}
    login = urllib.request.Request(f"{api}/auth/login", data=json.dumps({"email": email, "password": password}).encode(), headers=headers)
    with urllib.request.urlopen(login, timeout=20) as response:
        token = json.load(response)["access_token"]
    body = json.dumps({"source": code, "view": "diagram", "lang": "en"}).encode()
    request = urllib.request.Request(f"{api}/schema/export", data=body, headers={**headers, "authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=20) as response:
        (SITE / "assets" / "diagram.svg").write_bytes(response.read())
    print("wrote site/assets/diagram.svg")


def main() -> None:
    if any(arg in ("-h", "--help") for arg in sys.argv[1:]):
        print(__doc__)
        return
    template = (HERE / "page.html").read_text(encoding="utf-8")
    texts = json.loads((HERE / "texts.json").read_text(encoding="utf-8"))
    if "-d" in sys.argv[1:]:
        fetch_diagram(texts["it"]["code"])
    for lang, target in (("it", SITE / "index.html"), ("en", SITE / "en" / "index.html")):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(template, lang, texts[lang]), encoding="utf-8")
        print(f"wrote {target.relative_to(HERE)}")


if __name__ == "__main__":
    main()
