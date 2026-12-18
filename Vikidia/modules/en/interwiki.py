
import re
import time

import pywikibot

from summaries import EN_INTERWIKI
from wiki.connection import vikidia_site, wikipedia_site
from wiki.pages import eligible_page

WP_LINK_RE = re.compile(r"\[\[wp:([^\]|]+)(?:\|[^\]]*)?\]\]", re.IGNORECASE)


def process_page(title: str):
    site = vikidia_site("en")
    wp_site = wikipedia_site("en")
    page = eligible_page(site, title)
    if page is None:
        return

    text = page.text
    if re.search(r"\[\[simple:", text, re.IGNORECASE):
        return

    match = WP_LINK_RE.search(text)
    if not match:
        return

    wp_page = pywikibot.Page(wp_site, match.group(1).strip())
    if not wp_page.exists():
        return

    simple_title = next(
        (link.title for link in wp_page.langlinks() if link.site.code == "simple"),
        None,
    )
    if not simple_title:
        return

    simple_link = f"[[simple:{simple_title}]]"
    new_text = text[:match.end()] + "\n" + simple_link + text[match.end():]
    if new_text == text:
        return

    page.text = new_text
    page.save(summary=EN_INTERWIKI, minor=True, bot=True)
    print(f"+ [EN interwiki] {title}: {simple_link}")
    time.sleep(0.5)
