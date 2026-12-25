#!/usr/bin/env python3
"""Static SEO checks for the avisherut.info site. Run from the repository root."""

from __future__ import annotations

import json
import re
import sys
from html import unescape
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_TYPES = {
    "OpeningHoursSpecification",
    "WebPage",
    "WebSite",
    "BreadcrumbList",
    "ListItem",
    "Service",
    "City",
    "LocalBusiness",
    "HomeAndConstructionBusiness",
    "FAQPage",
    "Question",
    "Answer",
    "Person",
    "ImageObject",
}
# Claims the owner has not confirmed (docs/seo-fact-registry.md). Checked on every page.
# "35 שנות" and the ten brand names were confirmed on 22 December 2026.
BANNED_CLAIMS = [
    "מורשה",
    "אחריות",
    "חלקי חילוף מקוריים",
    "חלפים מקוריים",
    "כל המותגים",
    "קריסטל",
    "Crystal",
    "Brother",
    "אותו היום",
    "תוך שעות",
    "תוך מספר שעות",
    "אסירי ציון",
    "19:00",
    "19:30",
    "20:00",
    "שירות באנגלית",
    "המוביל",
    "הטוב ביותר",
    "מומחה",
    "aggregateRating",
]
PROTECTED = {
    "index.html": {
        "title": "טכנאי מכונות כביסה ומוצרי חשמל בהוד השרון | אבי צדקי",
        "h1": "אבי צדקי, טכנאי מוצרי חשמל בהוד השרון",
        "canonical": "https://avisherut.info/",
    }
}
SITE = "https://avisherut.info"
SITEMAP_FILES = {
    f"{SITE}/": "index.html",
    f"{SITE}/accessibility.html": "accessibility.html",
    f"{SITE}/services/washing-machines/": "services/washing-machines/index.html",
    f"{SITE}/services/dryers/": "services/dryers/index.html",
    f"{SITE}/services/dishwashers/": "services/dishwashers/index.html",
    f"{SITE}/services/ovens/": "services/ovens/index.html",
    f"{SITE}/areas/kfar-saba/": "areas/kfar-saba/index.html",
    f"{SITE}/areas/raanana/": "areas/raanana/index.html",
    f"{SITE}/areas/herzliya/": "areas/herzliya/index.html",
    f"{SITE}/areas/ramat-hasharon/": "areas/ramat-hasharon/index.html",
    f"{SITE}/areas/hod-hasharon/washing-machines/": "areas/hod-hasharon/washing-machines/index.html",
    f"{SITE}/areas/kfar-saba/washing-machines/": "areas/kfar-saba/washing-machines/index.html",
    f"{SITE}/areas/raanana/washing-machines/": "areas/raanana/washing-machines/index.html",
    f"{SITE}/areas/herzliya/washing-machines/": "areas/herzliya/washing-machines/index.html",
    f"{SITE}/areas/ramat-hasharon/washing-machines/": "areas/ramat-hasharon/washing-machines/index.html",
}
EXPECTED_CANONICAL = {name: url for url, name in SITEMAP_FILES.items()}
MAX_SIMILARITY = 0.45


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.in_title = False
        self.h1: list[str] = []
        self.h1_parts: list[str] = []
        self.in_h1 = False
        self.metas: list[tuple[str, str]] = []
        self.canonical = ""
        self.hreflang: list[tuple[str, str]] = []
        self.links: list[str] = []
        self.images: list[tuple[str, str | None, bool]] = []
        self.jsonld: list[str] = []
        self.in_json = False
        self.json_parts: list[str] = []
        self.ids: set[str] = set()
        self.main_parts: list[str] = []
        self.in_main = False
        self.skip_depth = 0
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {k: (v or "") for k, v in attrs}
        if "id" in data and data["id"]:
            self.ids.add(data["id"])
        if tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.in_h1 = True
            self.h1_parts = []
        elif tag == "meta":
            key = data.get("name") or data.get("property") or ""
            if key:
                self.metas.append((key.lower(), data.get("content", "")))
        elif tag == "link":
            rel = data.get("rel", "")
            href = data.get("href", "")
            if "canonical" in rel.split():
                self.canonical = href
            if "alternate" in rel.split() and data.get("hreflang"):
                self.hreflang.append((data["hreflang"], href))
        elif tag == "a" and data.get("href"):
            self.links.append(data["href"])
        elif tag == "img":
            hidden = (data.get("aria-hidden") or "").lower() == "true"
            alt = data["alt"] if "alt" in data else None
            self.images.append((data.get("src", ""), alt, hidden))
        elif tag == "script" and data.get("type") == "application/ld+json":
            self.in_json = True
            self.json_parts = []
        elif tag == "main":
            self.in_main = True
        if tag in {"script", "style"} and tag != "script":
            self.skip_depth += 1
        elif tag == "script":
            self.skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "h1":
            self.in_h1 = False
            self.h1.append("".join(self.h1_parts).strip())
        elif tag == "script" and self.in_json:
            self.jsonld.append("".join(self.json_parts))
            self.in_json = False
        elif tag == "main":
            self.in_main = False
        if tag in {"script", "style"} and self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_h1:
            self.h1_parts.append(data)
        if self.in_json:
            self.json_parts.append(data)
        if self.in_main and self.skip_depth == 0:
            self.main_parts.append(data)

    def error(self, message: str) -> None:
        self.errors.append(message)


def html_files() -> list[Path]:
    files = [ROOT / "index.html", ROOT / "accessibility.html"]
    files += sorted((ROOT / "services").rglob("index.html"))
    files += sorted((ROOT / "areas").rglob("index.html"))
    return [p for p in files if p.exists()]


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def resolve_local(href: str, page: Path) -> Path | None:
    if href.startswith(("tel:", "mailto:", "javascript:")):
        return None
    if href.startswith("#"):
        return page
    bare = href.split("#", 1)[0]
    if bare.startswith(("http://", "https://")):
        if bare.startswith("https://avisherut.info"):
            bare = bare[len("https://avisherut.info") :] or "/"
        else:
            return None
    if not bare:
        return page
    if bare.startswith("/"):
        target = ROOT / bare.lstrip("/")
    else:
        target = (page.parent / bare).resolve()
    if bare.endswith("/"):
        target = target / "index.html"
    return target


def shingles(text: str, n: int = 4) -> set[tuple[str, ...]]:
    words = re.findall(r"[א-תA-Za-z0-9]{2,}", text)
    if len(words) < n:
        return set()
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def jaccard(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def walk_types(node, found: list[str]) -> None:
    if isinstance(node, dict):
        raw = node.get("@type")
        if isinstance(raw, str):
            found.append(raw)
        elif isinstance(raw, list):
            found.extend(str(x) for x in raw)
        for value in node.values():
            walk_types(value, found)
    elif isinstance(node, list):
        for item in node:
            walk_types(item, found)


def faq_mismatches(data, source: str) -> list[str]:
    """FAQPage markup must repeat the visible questions and answers exactly."""
    visible = [
        (unescape(q), unescape(a))
        for q, a in re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", source, flags=re.S)
    ]
    nodes = data.get("@graph", [data]) if isinstance(data, dict) else []
    marked = [
        (item["name"], item["acceptedAnswer"]["text"])
        for node in nodes
        if node.get("@type") == "FAQPage"
        for item in node["mainEntity"]
    ]
    return [] if marked == visible else ["FAQPage markup differs from the visible FAQ"]


def hours_mismatches(source: str) -> list[str]:
    """Homepage opening hours must match the hours shown in its text."""
    found = re.search(r'"openingHoursSpecification":\s*(\{.*?\})', source, flags=re.S)
    if not found:
        return ["missing openingHoursSpecification"]
    spec = json.loads(found.group(1))
    problems = []
    if spec.get("dayOfWeek") != ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]:
        problems.append("opening days differ from Sunday-Thursday")
    shown = f"{spec['opens'].lstrip('0')}–{spec['closes'].lstrip('0')}"
    text = re.sub(r"<[^>]+>", "", re.sub(r"<script.*?</script>", " ", source, flags=re.S))
    visible = re.findall(r"ראשון–חמישי ([\d:]+–[\d:]+)", text)
    if set(visible) != {shown}:
        problems.append(f"visible hours {visible} do not match structured data {shown}")
    return problems


def main() -> int:
    failures: list[str] = []
    pages: dict[str, PageParser] = {}
    footers: dict[str, list[str]] = {}

    for path in html_files():
        parser = PageParser()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[rel(path)] = parser
        name = rel(path)
        title = "".join(parser.title_parts).strip()
        description = next((v for k, v in parser.metas if k == "description"), "")
        robots = next((v for k, v in parser.metas if k == "robots"), "")

        if not title:
            failures.append(f"{name}: missing title")
        if not description:
            failures.append(f"{name}: missing meta description")
        if len(parser.h1) != 1:
            failures.append(f"{name}: expected 1 h1, found {len(parser.h1)} {parser.h1}")
        if not parser.canonical:
            failures.append(f"{name}: missing canonical")
        elif EXPECTED_CANONICAL.get(name) and parser.canonical != EXPECTED_CANONICAL[name]:
            failures.append(f"{name}: canonical {parser.canonical} != {EXPECTED_CANONICAL[name]}")
        if "noindex" in robots and name in SITEMAP_FILES.values():
            failures.append(f"{name}: noindex page must not be planned for the sitemap")

        protected = PROTECTED.get(name)
        if protected:
            if title != protected["title"]:
                failures.append(f"{name}: homepage title changed")
            if parser.h1 != [protected["h1"]]:
                failures.append(f"{name}: homepage h1 changed: {parser.h1}")
            if parser.canonical != protected["canonical"]:
                failures.append(f"{name}: homepage canonical changed")

        source = path.read_text(encoding="utf-8")
        visible = re.sub(r"<!--.*?-->", " ", source, flags=re.S)
        for phrase in BANNED_CLAIMS:
            if phrase in visible:
                failures.append(f"{name}: banned unverified phrase {phrase!r}")

        if '<html lang="he" dir="rtl">' not in source:
            failures.append(f"{name}: missing lang=he dir=rtl")
        if name == "index.html":
            failures.extend(f"{name}: {problem}" for problem in hours_mismatches(source))
        footers.setdefault("".join(re.findall(r"<footer.*?</footer>", source, flags=re.S)), []).append(name)

        for blob in parser.jsonld:
            try:
                data = json.loads(blob)
            except json.JSONDecodeError as exc:
                failures.append(f"{name}: invalid JSON-LD ({exc})")
                continue
            types: list[str] = []
            walk_types(data, types)
            if not types:
                failures.append(f"{name}: JSON-LD has no @type")
            failures.extend(f"{name}: {problem}" for problem in faq_mismatches(data, source))
            for schema_type in types:
                if schema_type not in ALLOWED_TYPES:
                    failures.append(f"{name}: disallowed schema type {schema_type}")

        for src, alt, hidden in parser.images:
            if not src:
                failures.append(f"{name}: image without src")
                continue
            target = resolve_local(src, path)
            if target is not None and not target.is_file():
                failures.append(f"{name}: missing image {src}")
            if alt is None and not hidden:
                failures.append(f"{name}: image missing alt {src}")

        for href in parser.links:
            hash_part = href.split("#", 1)[1] if "#" in href else ""
            target = resolve_local(href, path)
            if target is None:
                if href.startswith("tel:") and not re.fullmatch(r"tel:\+?[0-9]+", href):
                    failures.append(f"{name}: malformed tel link {href}")
                if href.startswith("https://wa.me/") and not href.startswith("https://wa.me/972522230741"):
                    failures.append(f"{name}: unexpected WhatsApp URL {href}")
                continue
            if not target.is_file():
                failures.append(f"{name}: broken internal link {href}")
            if hash_part and target in pages or rel(target) in pages or target.is_file():
                # id check after all pages are parsed
                pass

        for lang, href in parser.hreflang:
            if not href:
                failures.append(f"{name}: empty hreflang {lang}")

    titles = {}
    for name, parser in pages.items():
        title = "".join(parser.title_parts).strip()
        titles.setdefault(title, []).append(name)
    for title, names in titles.items():
        if title and len(names) > 1:
            failures.append(f"duplicate title {title!r}: {names}")

    for name, parser in pages.items():
        page = ROOT / name
        for href in parser.links:
            if "#" not in href:
                continue
            hash_part = href.split("#", 1)[1]
            if not hash_part:
                continue
            target = resolve_local(href, page)
            if target is None or not target.is_file():
                continue
            target_name = rel(target)
            target_parser = pages.get(target_name)
            if target_parser and hash_part not in target_parser.ids:
                failures.append(f"{name}: missing target id #{hash_part} in {target_name}")

    linked: set[str] = set()
    for name, parser in pages.items():
        for href in parser.links:
            target = resolve_local(href, ROOT / name)
            if target is not None and target.is_file():
                try:
                    linked.add(rel(target))
                except ValueError:
                    continue
    for name in pages:
        if name != "index.html" and name not in linked:
            failures.append(f"{name}: orphan page")

    if len(footers) != 1:
        failures.append(f"footer hub differs between pages: {list(footers.values())}")

    sets = {
        name: shingles(" ".join(parser.main_parts))
        for name, parser in pages.items()
        if name.startswith(("services/", "areas/"))
    }
    scores = [(jaccard(sets[a], sets[b]), a, b) for a, b in combinations(sorted(sets), 2)]
    score, first, second = max(scores)
    print(f"highest main-content similarity jaccard={score:.3f} ({first} / {second})")
    for score, first, second in scores:
        if score > MAX_SIMILARITY:
            failures.append(f"commercial pages too similar: {first} / {second} jaccard {score:.3f}")

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
    if sorted(locs) != sorted(SITEMAP_FILES):
        failures.append(f"sitemap URLs {locs} != {list(SITEMAP_FILES)}")
    for loc, filename in SITEMAP_FILES.items():
        parser = pages[filename]
        if parser.canonical != loc:
            failures.append(f"sitemap/canonical mismatch {loc} vs {parser.canonical}")
        if not (ROOT / filename).is_file():
            failures.append(f"sitemap file missing {filename}")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    for prefix in ("/services/", "/areas/", "/brands/", "/guides/", "/en/"):
        if re.search(rf"(?m)^Disallow:\s*{re.escape(prefix)}\s*$", robots):
            failures.append(f"robots blocks {prefix}")
    if "Sitemap: https://avisherut.info/sitemap.xml" not in robots:
        failures.append("robots missing sitemap directive")

    for asset in (
        "favicon.ico",
        "favicon-16x16.png",
        "favicon-32x32.png",
        "apple-touch-icon.png",
        "android-chrome-192x192.png",
        "android-chrome-512x512.png",
        "site.webmanifest",
        "assets/styles.css",
        "assets/a11y.js",
        "assets/img/logo.png",
        "assets/img/avi.jpg",
        "assets/img/share.jpg",
        "assets/fonts/heebo-hebrew.woff2",
        "assets/fonts/heebo-latin.woff2",
    ):
        if not (ROOT / asset).is_file():
            failures.append(f"missing asset {asset}")

    manifest = json.loads((ROOT / "site.webmanifest").read_text(encoding="utf-8"))
    for icon in manifest.get("icons", []):
        src = icon["src"].lstrip("/")
        if not (ROOT / src).is_file():
            failures.append(f"manifest icon missing {src}")

    if failures:
        print(f"FAIL {len(failures)}")
        for item in failures:
            print(f"- {item}")
        return 1
    print(f"PASS {len(pages)} html pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
