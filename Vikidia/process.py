from modules.en.interwiki import process_page as process_en_interwiki
from modules.fr.correct_wikipedia import process_page as process_correct_wikipedia
from modules.fr.interwiki import process_page as process_fr_interwiki
from wiki.pages import finish_queue, load_queue, queue_lock, save_queue

PHASES = (
    ("fr_interwiki", "fr", process_fr_interwiki),
    ("en_interwiki", "en", process_en_interwiki),
    ("correct_wikipedia", "fr", process_correct_wikipedia),
)


def main():
    with queue_lock():
        from wiki.pages import QUEUE_FILE
        if not QUEUE_FILE.exists():
            raise RuntimeError("Fichier de collecte absent : le job de 23:00 a peut-être échoué.")
        queue = load_queue()
        pages = queue.get("pages", {})
        if not pages:
            print("Aucune page en attente.")
            finish_queue()
            return

        for module_key, language, handler in PHASES:
            pending = [
                (key, item) for key, item in pages.items()
                if item.get("language") == language
                and not item.get("modules", {}).get(module_key, False)
            ]
            print(f"Début {module_key}: {len(pending)} page(s) en attente.")
            failures = 0
            for key, item in pending:
                try:
                    handler(item["title"])
                    item.setdefault("modules", {})[module_key] = True
                    save_queue(queue)
                except Exception as exc:
                    failures += 1
                    print(f"! {module_key} / {item['title']}: {exc}")
            if failures:
                print(f"{module_key}: {failures} échec(s). Le stockage est conservé pour reprise.")
                return
            print(f"Fin {module_key}.")

        unfinished = [
            item for item in pages.values()
            if not all(item.get("modules", {}).get(key, False) for key in (
                "fr_interwiki", "en_interwiki", "correct_wikipedia"
            ) if (key != "fr_interwiki" or item.get("language") == "fr")
              and (key != "en_interwiki" or item.get("language") == "en")
              and (key != "correct_wikipedia" or item.get("language") == "fr"))
        ]
        if unfinished:
            print(f"{len(unfinished)} page(s) restent en attente. Stockage conservé.")
            return

        finish_queue()
        print("Tous les modules ont terminé. Le stockage temporaire a été supprimé.")


if __name__ == "__main__":
    main()
