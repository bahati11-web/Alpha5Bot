import os
import warnings
warnings.filterwarnings("ignore")

os.environ["PYWIKIBOT_DIR"] = ""

import pywikibot
import re
import time

site = pywikibot.Site("en", "vikidia")
wp_site = pywikibot.Site("en", "wikipedia")

print("- Connected to Vikidia EN")

MAX_PAGES = 250
MAX_EDIT = 100

analysed = 0
edited = 0

for page in site.randompages(total=MAX_PAGES, namespaces=[0]):

    if edited >= MAX_EDIT:
        break

    analysed += 1
    title = page.title()

    try:
        if page.isRedirectPage():
            print(f"- {title} : redirect")
            continue

        text = page.text
        lower = text.lower()

        if "{{travaux" in lower:
            print(f"- {title} : travaux")
            continue

        if "{{homonymie" in lower:
            print(f"- {title} : homonymie")
            continue

        if "[[simple:" in lower:
            print(f"- {title} : already linked")
            continue

        match = re.search(r"\[\[wp:([^\]|]+)", text, re.IGNORECASE)

        if not match:
            print(f"- {title} : no Wikipedia link")
            continue

        wp_title = match.group(1).strip()

        wp_page = pywikibot.Page(wp_site, wp_title)

        if not wp_page.exists():
            print(f"- {title} : Wikipedia article absent")
            continue

        simple_title = None

        for lang in wp_page.langlinks():
            if lang.site.code == "simple":
                simple_title = lang.title
                break

        if not simple_title:
            print(f"- {title} : no Simple English article")
            continue

        wp_link = f"[[wp:{wp_title}]]"
        simple_link = f"[[simple:{simple_title}]]"

        new_text = text.replace(
            wp_link,
            wp_link + "\n" + simple_link,
            1
        )

        if new_text == text:
            print(f"- {title} : no modification")
            continue

        page.text = new_text

        page.save(
            summary=f"Adding [[simple:{simple_title}]]",
            minor=True,
            bot=True
        )

        edited += 1
        print(f"+ {title} ({edited}/{MAX_EDIT})")

        time.sleep(0.5)

    except Exception as e:
        print(f"! {title} : {e}")

print(
    f"\nFinished: {edited} pages edited "
    f"out of {analysed} analyzed."
)
