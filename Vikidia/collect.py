from datetime import datetime, timezone

from wiki.connection import vikidia_site
from wiki.pages import collect_changed_pages, merge_queue, queue_lock


def main():
    now = datetime.now(timezone.utc)
    all_pages = []
    with queue_lock():
        for language in ("fr", "en"):
            site = vikidia_site(language)
            pages = collect_changed_pages(site, language, now=now)
            print(f"[{language}] {len(pages)} page(s) admissible(s).")
            all_pages.extend(pages)
        total = merge_queue(all_pages)
    print(f"Collecte terminée : {len(all_pages)} entrée(s) ajoutée(s), {total} page(s) en attente.")


if __name__ == "__main__":
    main()
