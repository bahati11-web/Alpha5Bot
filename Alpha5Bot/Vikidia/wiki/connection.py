import pywikibot


def vikidia_site(language: str):
    if language not in {"fr", "en"}:
        raise ValueError(f"Unsupported Vikidia language: {language}")
    return pywikibot.Site(language, "vikidia")


def wikipedia_site(language: str):
    if language not in {"fr", "en"}:
        raise ValueError(f"Unsupported Wikipedia language: {language}")
    return pywikibot.Site(language, "wikipedia")


def wikidata_site():
    return pywikibot.Site("wikidata", "wikidata")
