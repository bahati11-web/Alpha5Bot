import fcntl
import json
import re
from contextlib import contextmanager
from datetime import datetime, time, timezone
from pathlib import Path

import pywikibot

PROJECT_ROOT = Path(__file__).resolve().parents[1]
STORAGE_DIR = PROJECT_ROOT / "storage"
QUEUE_FILE = STORAGE_DIR / "queue.json"
LOCK_FILE = STORAGE_DIR / ".queue.lock"
BOT_USERNAME = "Alpha5Bot"

TRAVAUX_RE = re.compile(r"\{\{\s*travaux\s*\|", re.IGNORECASE)
HOMONYMIE_RE = re.compile(r"\{\{\s*homonymie\b", re.IGNORECASE)


def is_excluded_text(text: str) -> bool:
    return bool(TRAVAUX_RE.search(text or "") or HOMONYMIE_RE.search(text or ""))


def eligible_page(site, title: str):
    page = pywikibot.Page(site, title)
    if not page.exists() or page.namespace() != 0 or page.isRedirectPage():
        return None
    text = page.text
    if is_excluded_text(text):
        return None
    return page


def day_window(now=None):
    now = now or datetime.now(timezone.utc)
    start = datetime.combine(now.date(), time.min, tzinfo=timezone.utc)
    end = datetime.combine(now.date(), time(22, 59, 59), tzinfo=timezone.utc)
    return start, end


def collect_changed_pages(site, language: str, now=None):
    start, end = day_window(now)
    changes = {}
    for change in site.recentchanges(
        start=end,
        end=start,
        reverse=False,
        namespaces=[0],
        changetype=["edit", "new"],
    ):
        title = change.get("title")
        revid = change.get("revid")
        if not title or not revid or title in changes:
            continue
                                                                               
                                                                    
        changes[title] = None
        if (change.get("user") or "").casefold() == BOT_USERNAME.casefold():
            continue
        try:
            page = eligible_page(site, title)
        except Exception as exc:
            print(f"! [{language}] Impossible de filtrer {title}: {exc}")
            continue
        if page is None:
            continue
        changes[title] = {
            "language": language,
            "title": title,
            "revid": int(revid),
            "timestamp": str(change.get("timestamp", "")),
            "modules": {
                "fr_interwiki": False,
                "en_interwiki": False,
                "correct_wikipedia": False,
            },
        }
    return [item for item in changes.values() if item is not None]


@contextmanager
def queue_lock():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    with LOCK_FILE.open("a", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def load_queue():
    if not QUEUE_FILE.exists():
        return {"created_at": None, "updated_at": None, "pages": {}}
    with QUEUE_FILE.open(encoding="utf-8") as handle:
        data = json.load(handle)
    data.setdefault("pages", {})
    return data


def save_queue(data):
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    temporary = QUEUE_FILE.with_suffix(".json.tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    temporary.replace(QUEUE_FILE)


def merge_queue(new_pages):
    queue = load_queue()
    if queue.get("created_at") is None:
        queue["created_at"] = datetime.now(timezone.utc).isoformat()
    for item in new_pages:
        key = f"{item['language']}|{item['title']}"
        previous = queue["pages"].get(key)
        if previous and previous.get("revid") == item.get("revid"):
            continue
        queue["pages"][key] = item
    save_queue(queue)
    return len(queue["pages"])


def finish_queue():
    if QUEUE_FILE.exists():
        QUEUE_FILE.unlink()
