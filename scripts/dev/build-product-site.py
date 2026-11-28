#!/usr/bin/env python3
"""Build the static English home page and a real page for every other locale."""

import argparse
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "site"
PUBLIC_URL = "https://erfnemati.github.io/mirza/"
LANGUAGES = {
    "en": ("English", "gb"), "ar": ("العربية", "sa"), "de": ("Deutsch", "de"),
    "es": ("Español", "es"), "fa": ("فارسی", "ir"), "fr": ("Français", "fr"),
    "hi": ("हिन्दी", "in"), "id": ("Bahasa Indonesia", "id"), "it": ("Italiano", "it"),
    "ja": ("日本語", "jp"), "ko": ("한국어", "kr"), "nl": ("Nederlands", "nl"),
    "pt": ("Português", "br"), "ru": ("Русский", "ru"), "tr": ("Türkçe", "tr"),
    "zh": ("简体中文", "cn"),
}

LEAF = re.compile(r'(<[a-z][\w-]*\b[^>]*\sdata-i18n="([\w]+)"[^>]*>)([^<]*)(</[a-z][\w-]*>)')
RUNTIME_KEYS = {"get", "getFor", "latestVersion", "fallback"}
DIGITS = {"fa": "۰۱۲۳۴۵۶۷۸۹", "ar": "٠١٢٣٤٥٦٧٨٩"}
# style.css draws the italic serif only in Latin and Cyrillic headings.
NO_SERIF = {"ar", "fa", "hi", "ja", "ko", "zh"}


def replace_one(page, marker, value):
    if page.count(marker) != 1:
        raise ValueError(f"Expected one template marker: {marker}")
    return page.replace(marker, value, 1)


def menu(locale, label, prefix):
    def item(code):
        name, flag = LANGUAGES[code]
        return (f'<img src="{prefix}assets/flags/{flag}.svg" alt="" width="20" height="15">'
                f'<bdi lang="{code}">{html.escape(name)}</bdi>')

    links = []
    for code in LANGUAGES:
        path = prefix if code == "en" else prefix + code + "/"
        current = ' aria-current="page"' if code == locale else ""
        links.append(f'<li><a href="{path}" hreflang="{code}" data-locale="{code}"{current}>{item(code)}</a></li>')
    return (f'<details class="locale-switch"><summary><span class="sr-only">{html.escape(label)}: </span>'
            f'{item(locale)}</summary><ul class="locale-options">{"".join(links)}</ul></details>')


def render(template, locale, dictionary, sample):
    """`sample` is the locale's dictation clip: what is said and what gets typed."""
    direction = "rtl" if locale in ("ar", "fa") else "ltr"
    prefix = "./" if locale == "en" else "../"
    url = PUBLIC_URL + ("" if locale == "en" else locale + "/")
    page = replace_one(template, '<html lang="en">', f'<html lang="{locale}" dir="{direction}">')
    page = re.sub(r'((?:href|src)=")\./', lambda m: m[1] + prefix, page)
    if locale in NO_SERIF:
        serif = f'<link rel="preload" href="{prefix}assets/fonts/instrument-serif-italic.woff2" as="font" type="font/woff2" crossorigin>'
        vazirmatn = serif.replace("instrument-serif-italic", "vazirmatn-arabic")
        page = replace_one(page, serif, vazirmatn if direction == "rtl" else "")
    page = replace_one(page, "<p data-written></p>", f'<p data-written>{html.escape(sample["written"])}</p>')

    values = dict(dictionary, initialTranscript=sample["spoken"])
    local_digits = str.maketrans("0123456789", DIGITS.get(locale, "0123456789"))

    def localize(match):
        tag, key, _, close = match.groups()
        text = values[key]
        for unit, number in re.findall(r'data-(hours|months)="(\d+)"', tag):
            text = text.replace("{" + unit + "}", number.translate(local_digits))
        return tag + html.escape(text) + close

    tagged = page.count(' data-i18n="')
    page, rendered = LEAF.subn(localize, page)
    if rendered != tagged:
        raise ValueError("Each data-i18n element must contain plain text only.")

    def translate_attr(match):
        tag, name, key = match.groups()
        attribute = "aria-label" if name == "label" else "alt"
        value = html.escape(values[key], quote=True)
        return re.sub(fr' {attribute}="[^"]*"', f' {attribute}="{value}"', tag, count=1)

    page = re.sub(r'(<[^<>]*\bdata-i18n-(label|alt)="([\w]+)"[^<>]*>)', translate_attr, page)
    page = re.sub(r"<title>[^<]*</title>", lambda m: f'<title>{html.escape(values["title"])}</title>', page)
    for attr, key in (('name="description"', "description"), ('property="og:title"', "title"),
                      ('property="og:description"', "description"), ('property="og:url"', None)):
        page = re.sub(fr'(<meta {attr} content=")[^"]*(">)',
                      lambda m: m[1] + html.escape(values[key] if key else url, quote=True) + m[2], page)
    links = [f'<link rel="canonical" href="{url}">', f'<link rel="alternate" hreflang="x-default" href="{PUBLIC_URL}">']
    for code in LANGUAGES:
        href = PUBLIC_URL + ("" if code == "en" else code + "/")
        links.append(f'<link rel="alternate" hreflang="{code}" href="{href}">')
    page = replace_one(page, "<!-- language-links -->", "\n  ".join(links))
    page = replace_one(page, "<!-- language-menu -->", menu(locale, values["language"], prefix))
    link = f'<a href="https://github.com/aliomidvarrr"><bdi>{html.escape(values["acknowledgmentName"])}</bdi></a>'
    ack = html.escape(values["acknowledgment"]).replace("{name}", link)
    page = replace_one(page, "<!-- acknowledgment -->", '<p class="acknowledgment">' + ack + "</p>")
    labels = {k: v for k, v in dictionary.items() if k.startswith("player") or k in RUNTIME_KEYS}
    json_labels = json.dumps(labels, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return replace_one(page, "<!-- locale-strings -->", f'<script type="application/json" id="locale-strings">{json_labels}</script>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "target/product-site")
    args = parser.parse_args()
    target = args.output.resolve()
    if target == SOURCE or target.is_relative_to(SOURCE) or SOURCE.is_relative_to(target):
        parser.error("Output must be separate from the source site.")
    template = (SOURCE / "index.html").read_text(encoding="utf-8")
    pages = {}
    for locale in LANGUAGES:
        dictionary = json.loads((SOURCE / "i18n" / f"{locale}.json").read_text(encoding="utf-8"))
        example = json.loads((SOURCE / "examples" / f"{locale}.json").read_text(encoding="utf-8"))
        pages[locale] = render(template, locale, dictionary, example["clips"]["dictate"])
    # Start clean, so files removed from site/ don't linger in a local preview.
    if target.exists():
        if any(target.iterdir()) and not (target / "sitemap.xml").is_file():
            parser.error(f"{target} isn't empty and isn't an earlier site build.")
        shutil.rmtree(target)
    shutil.copytree(SOURCE, target, ignore=lambda path, names: (
        {"index.html", "i18n"} if Path(path) == SOURCE else set()
    ))
    for locale, content in pages.items():
        path = target if locale == "en" else target / locale
        path.mkdir(parents=True, exist_ok=True)
        (path / "index.html").write_text(content, encoding="utf-8")
    paths = [PUBLIC_URL if code == "en" else PUBLIC_URL + code + "/" for code in LANGUAGES]
    urls = "".join(f"<url><loc>{url}</loc></url>" for url in paths)
    (target / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + '</urlset>\n',
        encoding="utf-8",
    )
    print(f"Built {len(pages)} pages in {target}")


if __name__ == "__main__":
    main()
