#!/usr/bin/env python3
"""Check the built site against the acceptance criteria in the design spec.

Usage: python3 script/verify.py
Exits 0 if every check passes, 1 otherwise.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "_site")
INDEX = os.path.join(SITE, "index.html")

failures = []
notes = []


def check(name, ok, detail=""):
    if ok:
        print("  PASS  " + name)
    else:
        print("  FAIL  " + name + ("  -- " + detail if detail else ""))
        failures.append(name)


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * srgb_to_linear(r)
            + 0.7152 * srgb_to_linear(g)
            + 0.0722 * srgb_to_linear(b))


def contrast(fg, bg):
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def parse_block(css, selector):
    """Return {token: hex} for the custom properties in one rule block."""
    rule = re.compile(r"(?m)^\s*" + re.escape(selector) + r"\s*\{")
    matches = list(rule.finditer(css))
    if len(matches) != 1:
        return {}
    body_start = matches[0].end()
    depth = 1
    top_level = []  # only this block's own declarations, not nested at-rules
    for ch in css[body_start:]:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        elif depth == 1:
            top_level.append(ch)
    if depth:
        return {}
    body = "".join(top_level)
    return dict(re.findall(r"--([\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})", body))


# ---------------------------------------------------------------- load
if not os.path.exists(INDEX):
    print("FATAL: _site/index.html not found. Run: bundle exec jekyll build")
    sys.exit(1)

# Jekyll keeps the previous _site when a build fails, so refuse to judge
# output that is older than any source feeding it.
SOURCE_FILES = [os.path.join(ROOT, "_config.yml")]
for src_dir in ("_pages", "_layouts", "_includes", "assets"):
    for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, src_dir)):
        for fn in filenames:
            SOURCE_FILES.append(os.path.join(dirpath, fn))
SOURCE_FILES = [p for p in SOURCE_FILES if os.path.exists(p)]
newest = max(SOURCE_FILES, key=os.path.getmtime)
if os.path.getmtime(newest) > os.path.getmtime(INDEX) + 1:
    print("FATAL: stale build. " + os.path.relpath(newest, ROOT)
          + " is newer than _site/index.html.")
    print("Re-run: bundle exec jekyll build")
    sys.exit(1)

with open(INDEX, encoding="utf-8") as f:
    html = f.read()

css_path = os.path.join(SITE, "assets", "css", "site.css")
css = ""
if os.path.exists(css_path):
    with open(css_path, encoding="utf-8") as f:
        css = f.read()

# ------------------------------------------------- 1. no al-folio payload
print("\n[1] No al-folio CDN payload")
payload = (html + "\n" + css).lower()
for lib in ["bootstrap", "mdb", "font-awesome", "academicons",
            "jquery", "mathjax", "Roboto"]:
    check("absent: " + lib, lib.lower() not in payload)

# ------------------------------------------------------------ 2. content
print("\n[2] Required copy")
required = [
    "Zeyun Lu",
    "Dana-Farber Cancer Institute",
    "My work sits at the intersection of genetics, statistics, and software",
    "how genetic variants influence complex disease",
    "other scientists use in their own work",
    "widely used in the human genetics community",
    "114 reviews for 42 journals",
    "Abstract judge, ASHG 2026",
    "Commencement Student Speaker",
    "Lagotto Romagnolo",
    "riichi mahjong",
    "Colossians 2:3",
]
for s in required:
    check("present: " + s[:46], s in html)

for label in ["Papers", "Software", "Service", "Speaking"]:
    check("facts row: " + label, "<dt>" + label + "</dt>" in html)
check("four fact rows", html.count('<div class="fact">') == 4,
      "found %d" % html.count('<div class="fact">'))

check("at least 7 paragraphs",
      html.count("<p>") >= 7, "found %d <p>" % html.count("<p>"))

# -------------------------------------------------------------- 3. links
print("\n[3] Links")
anchors = re.findall(r"<a\s[^>]*>", html)
check("15 anchors", len(anchors) == 15, "found %d" % len(anchors))

hrefs = []
for a in anchors:
    m = re.search(r'href="([^"]+)"', a)
    if m:
        hrefs.append(m.group(1))
    if 'target="_blank"' not in a:
        check("target=_blank on " + (m.group(1) if m else a)[:50], False)
    if "noopener" not in a or "noreferrer" not in a:
        check("rel=noopener noreferrer on " + (m.group(1) if m else a)[:40], False)

check("all anchors target=_blank",
      all('target="_blank"' in a for a in anchors))
check("all anchors rel noopener noreferrer",
      all("noopener" in a and "noreferrer" in a for a in anchors))
check("13 distinct targets", len(set(hrefs)) == 13,
      "found %d: %s" % (len(set(hrefs)), sorted(set(hrefs))))

expected_hosts = [
    "gusevlab.org", "mancusolab.github.io",
    "doi.org/10.1038/s41588-025-02262-7",
    "doi.org/10.1016/j.xgen.2026.101429",
    "doi.org/10.1016/j.ajhg.2022.07.002",
    "github.com/mancusolab/sushie",
    "github.com/gusevlab/mrpeg",
    "github.com/mancusolab/ma-focus",
    "youtube.com/live/DGYKWieETKM",
    "Lu_Zeyun_CV.pdf",
    "scholar.google.com/citations?user=1tOpQbsAAAAJ",
    "linkedin.com/in/zeyunlu",
    "x.com/zeyun_lu",
]
joined = " ".join(hrefs)
for h in expected_hosts:
    check("target present: " + h[:46], h in joined)

for target in ("https://www.linkedin.com/in/zeyunlu", "https://x.com/zeyun_lu"):
    check("appears exactly twice: " + target, hrefs.count(target) == 2,
          "found %d" % hrefs.count(target))

check("no link to the old CV", "Lu_Zeyun_CV_web.pdf" not in html)

# ----------------------------------------------------------- 4. emphasis
print("\n[4] Emphasis and icons")
check("exactly one accent band",
      html.count('class="hl"') == 1, "found %d" % html.count('class="hl"'))
links_row = re.search(r'<div class="links">(.*?)</div>', html, re.S)
check("icon row present", links_row is not None)
if links_row:
    check("three icon SVGs", links_row.group(1).count("<svg") == 3,
          "found %d" % links_row.group(1).count("<svg"))
# Drop <link> tags first: the favicon data URI holds a literal "<svg" in an attribute.
stripped = re.sub(r"""<link\b(?:"[^"]*"|'[^']*'|[^>"'])*>""", "", html)
svg_tags = re.findall(r"<svg\b[^>]*>", stripped)
missing = [t for t in svg_tags if "aria-hidden" not in t]
check("every svg has aria-hidden", len(svg_tags) > 0 and not missing,
      "%d svg elements, %d without aria-hidden" % (len(svg_tags), len(missing)))

# ----------------------------------------------------------- 5. contrast
print("\n[5] Contrast (WCAG AA, 4.5:1)")
if not css:
    check("site.css built", False, css_path + " missing")
else:
    for selector, label in ((":root", "light"), ('html[data-theme="dark"]', "dark")):
        tokens = parse_block(css, selector)
        if "paper" not in tokens:
            check(label + " palette parsed", False, str(tokens))
            continue
        bg = tokens["paper"]
        for name in ["ink", "body", "muted", "faint", "accent"]:
            if name not in tokens:
                check("%s --%s defined" % (label, name), False)
                continue
            ratio = contrast(tokens[name], bg)
            check("%s --%s %s on %s = %.2f" % (label, name, tokens[name], bg, ratio),
                  ratio >= 4.5)

# ----------------------------------------------------------- 6. payload
print("\n[6] Transfer size")
budget = 400 * 1024
parts = ["index.html", "assets/css/site.css",
         "assets/js/theme-toggle.js", "assets/img/profile.jpg"]
total = 0
for rel in parts:
    p = os.path.join(SITE, rel)
    if os.path.exists(p):
        size = os.path.getsize(p)
        total += size
        print("        %-32s %7.1f KB" % (rel, size / 1024.0))
    else:
        check("built: " + rel, False)
check("total under 400KB", total < budget, "%.1f KB" % (total / 1024.0))
notes.append("Self-hosted bytes: %.1f KB. Google Fonts adds roughly 90 KB more."
             % (total / 1024.0))

# ------------------------------------------------------------- 7. footer
print("\n[7] Footer")
footer_m = re.search(r"<footer\b.*?</footer>", html, re.S)
check("footer element present", footer_m is not None)
footer = footer_m.group(0) if footer_m else ""
months = ("January|February|March|April|May|June|July|August|September|"
          "October|November|December")
check("footer date",
      re.search(r"Last updated (?:%s) \d{1,2}, \d{4}" % months, footer) is not None)
check("copyright year", re.search(r"&copy; \d{4} Zeyun Lu", footer) is not None)

# -------------------------------------------------------------- summary
print("\n" + "=" * 60)
for n in notes:
    print("note: " + n)
if failures:
    print("FAILED: %d check(s)" % len(failures))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("All checks passed.")
sys.exit(0)
