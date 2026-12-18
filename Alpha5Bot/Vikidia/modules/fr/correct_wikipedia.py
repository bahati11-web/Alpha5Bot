
import re
import time

import pywikibot

from summaries import CORRECT_WIKIPEDIA
from wiki.connection import vikidia_site, wikipedia_site
from wiki.pages import eligible_page

PLACEHOLDER_RE = re.compile(
    r"\[\[wp:\s*\{\{(?:PAGENAME|FULLPAGENAME)\}\}\s*(?:\|[^\]]*)?\]\]",
    re.IGNORECASE,
)
WP_LINK_RE = re.compile(r"\[\[wp:([^\]|]+)(?:\|[^\]]*)?\]\]", re.IGNORECASE)


def _wikidata_wikipedia_title(page):
    try:
        item = pywikibot.ItemPage.fromPage(page)
        item.get()
        claims = item.claims.get("P12800", [])
        if not any(
            isinstance(claim.getTarget(), str)
            and claim.getTarget().casefold() == f"fr:{page.title()}".casefold()
            for claim in claims
        ):
            return None
        return item.sitelinks.get("frwiki")
    except Exception as exc:
        print(f"! Wikidata {page.title()}: {exc}")
        return None


def process_page(title: str):
    site = vikidia_site("fr")
    wp_site = wikipedia_site("fr")
    page = eligible_page(site, title)
    if page is None:
        return

    old_text = page.text
    new_text = old_text

                                                                                  
    if not re.search(r"\[\[wp:", new_text, re.IGNORECASE):
        wp_title = _wikidata_wikipedia_title(page)
        if wp_title:
            link = f"[[wp:{wp_title}]]"
            categories = list(re.finditer(r"\[\[Catégorie:[^\]]+\]\]", new_text, re.IGNORECASE))
            if categories:
                position = categories[-1].end()
                new_text = new_text[:position] + "\n" + link + new_text[position:]
            else:
                new_text = new_text.rstrip() + "\n\n" + link + "\n"

                                                  
    if PLACEHOLDER_RE.search(new_text):
        wp_page = pywikibot.Page(wp_site, page.title())
        if wp_page.exists():
            replacement = f"[[wp:{page.title()}]]"
            new_text = PLACEHOLDER_RE.sub(replacement, new_text)
        else:
            new_text = PLACEHOLDER_RE.sub("", new_text)
            new_text = re.sub(r"[ \t]{2,}", " ", new_text)
            new_text = re.sub(r"\n{3,}", "\n\n", new_text)

    if new_text != old_text:
        page.text = new_text
        page.save(summary=CORRECT_WIKIPEDIA, minor=True, bot=True)
        print(f"+ [Correct Wikipédia] {title}")
        time.sleep(1)
