
import re
import time

import pywikibot

from summaries import FR_INTERWIKI
from wiki.connection import vikidia_site, wikipedia_site
from wiki.pages import eligible_page

WP_LINK_RE = re.compile(r"\[\[wp:([^\]|]+)(?:\|[^\]]*)?\]\]", re.IGNORECASE)


def _wikidata_target(wp_page, property_id, prefix=None):
    try:
        item = pywikibot.ItemPage.fromPage(wp_page)
        item.get()
        for claim in item.claims.get(property_id, []):
            value = claim.getTarget()
            if not isinstance(value, str):
                continue
            if prefix:
                if value.startswith(prefix):
                    return value.split(":", 1)[1]
            else:
                return value
    except Exception as exc:
        print(f"! Wikidata {property_id}: {exc}")
    return None


def process_page(title: str):
    site = vikidia_site("fr")
    wp_site = wikipedia_site("fr")
    page = eligible_page(site, title)
    if page is None:
        return

    text = page.text
    match = WP_LINK_RE.search(text)
    if not match:
        return

    wp_title = match.group(1).strip()
    wp_page = pywikibot.Page(wp_site, wp_title)
    if not wp_page.exists():
        return

    new_text = text
    additions = []

    if not re.search(r"\[\[simple:", new_text, re.IGNORECASE):
        simple_title = next(
            (link.title for link in wp_page.langlinks() if link.site.code == "simple"),
            None,
        )
        if simple_title:
            current_match = WP_LINK_RE.search(new_text)
            if current_match:
                link = f"[[simple:{simple_title}]]"
                new_text = new_text[:current_match.end()] + "\n" + link + new_text[current_match.end():]
                additions.append(link)

    if not re.search(r"\[\[it:", new_text, re.IGNORECASE):
        italian_title = _wikidata_target(wp_page, "P12800", "it:")
        if italian_title:
            link = f"[[it:{italian_title}]]"
            new_text = new_text.rstrip() + "\n" + link
            additions.append(link)

    if not re.search(r"\[\[nl:", new_text, re.IGNORECASE):
        dutch_title = _wikidata_target(wp_page, "P12086")
        if dutch_title:
            link = f"[[nl:{dutch_title}]]"
            new_text = new_text.rstrip() + "\n" + link
            additions.append(link)

    if new_text != text:
        page.text = new_text
        page.save(summary=FR_INTERWIKI, minor=True, bot=True)
        print(f"+ [FR interwiki] {title}: {', '.join(additions)}")
        time.sleep(1)
