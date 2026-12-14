"""Forward new posts from subreddits to a Telegram chat.

Run:  python bot.py              (start the bot, keeps running)
      python bot.py --once       (check once and exit; used by GitHub Actions)
      python bot.py --chat-id    (print the chat id of whoever messaged your bot)
"""
import html
import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
SUBREDDITS = [s.strip().removeprefix("r/") for s in os.getenv("SUBREDDITS", "buildapcsales").split(",") if s.strip()]
POLL_MINUTES = float(os.getenv("POLL_MINUTES", "5"))
MIN_SCORE = int(os.getenv("MIN_SCORE", "0"))
KEYWORDS = [k.strip().lower() for k in os.getenv("KEYWORDS", "").split(",") if k.strip()]
SKIP_NSFW = os.getenv("SKIP_NSFW", "true").lower() == "true"
SEND_EXISTING_ON_START = os.getenv("SEND_EXISTING_ON_START", "false").lower() == "true"

SEEN_FILE = Path(__file__).with_name("seen.json")
UA = {"User-Agent": "python:subreddit-telegram-forwarder:1.0 (personal use)"}
TG = f"https://api.telegram.org/bot{TOKEN}"


def load_seen():
    if SEEN_FILE.exists():
        return set(json.loads(SEEN_FILE.read_text()))
    return set()


def save_seen(seen):
    # keep the file small: remember only the latest 5000 ids
    SEEN_FILE.write_text(json.dumps(list(seen)[-5000:]))


def fetch_json(sub):
    r = requests.get(f"https://www.reddit.com/r/{sub}/new.json?limit=25", headers=UA, timeout=20)
    r.raise_for_status()
    posts = []
    for child in r.json()["data"]["children"]:
        d = child["data"]
        posts.append({
            "id": d["name"],
            "sub": d["subreddit"],
            "title": d["title"],
            "author": d.get("author", ""),
            "url": "https://www.reddit.com" + d["permalink"],
            "link": d.get("url_overridden_by_dest") or "",
            "text": d.get("selftext", ""),
            "score": d.get("score", 0),
            "nsfw": d.get("over_18", False),
            "created": d.get("created_utc", 0),
        })
    return posts


def fetch_rss(sub):
    """Fallback when Reddit blocks the JSON endpoint. No score/NSFW info here."""
    r = requests.get(f"https://www.reddit.com/r/{sub}/new/.rss?limit=25", headers=UA, timeout=20)
    r.raise_for_status()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    posts = []
    for e in ET.fromstring(r.content).findall("a:entry", ns):
        link = e.find("a:link", ns).get("href")
        author = e.findtext("a:author/a:name", "", ns).removeprefix("/u/")
        posts.append({
            "id": e.findtext("a:id", "", ns), "sub": sub, "title": e.findtext("a:title", "", ns),
            "author": author, "url": link, "link": "", "text": "", "score": None,
            "nsfw": False, "created": 0,
        })
    return posts


def fetch(sub):
    try:
        return fetch_json(sub)
    except Exception as ex:
        print(f"[r/{sub}] JSON failed ({ex}), trying RSS")
        return fetch_rss(sub)


def wanted(p):
    if SKIP_NSFW and p["nsfw"]:
        return False
    if p["score"] is not None and p["score"] < MIN_SCORE:
        return False
    if KEYWORDS:
        hay = (p["title"] + " " + p["text"]).lower()
        if not any(k in hay for k in KEYWORDS):
            return False
    return True


def send(p):
    e = html.escape
    msg = f"<b>r/{e(p['sub'])}</b> · u/{e(p['author'])}\n\n<b>{e(p['title'])}</b>"
    if p["text"]:
        snippet = p["text"][:500] + ("…" if len(p["text"]) > 500 else "")
        msg += f"\n\n{e(snippet)}"
    if p["link"] and "reddit.com" not in p["link"]:
        msg += f"\n\n🔗 {e(p['link'])}"
    msg += f"\n\n<a href=\"{e(p['url'])}\">Open on Reddit</a>"
    r = requests.post(f"{TG}/sendMessage", timeout=20, data={
        "chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML",
    })
    if r.status_code == 429:  # Telegram rate limit
        time.sleep(r.json().get("parameters", {}).get("retry_after", 5))
        return send(p)
    if not r.ok:
        print("Telegram error:", r.text)
    return r.ok


def print_chat_id():
    r = requests.get(f"{TG}/getUpdates", timeout=20).json()
    if not r.get("ok"):
        sys.exit(f"Telegram said: {r}. Is TELEGRAM_BOT_TOKEN right?")
    chats = {u["message"]["chat"]["id"]: u["message"]["chat"] for u in r["result"] if "message" in u}
    if not chats:
        sys.exit("No messages yet. Open your bot in Telegram, send it any message, then run this again.")
    for cid, c in chats.items():
        print(f"TELEGRAM_CHAT_ID={cid}   ({c.get('username') or c.get('title') or c.get('first_name')})")


def main():
    if not TOKEN:
        sys.exit("Set TELEGRAM_BOT_TOKEN in .env first (see README.md).")
    if "--chat-id" in sys.argv:
        return print_chat_id()
    if not CHAT_ID:
        sys.exit("Set TELEGRAM_CHAT_ID in .env (run: python bot.py --chat-id).")

    seen = load_seen()
    first_run = not SEEN_FILE.exists()
    print(f"Watching {', '.join('r/' + s for s in SUBREDDITS)} every {POLL_MINUTES:g} min")

    while True:
        for sub in SUBREDDITS:
            try:
                posts = sorted(fetch(sub), key=lambda p: p["created"])
            except Exception as ex:
                print(f"[r/{sub}] fetch failed: {ex}")
                continue
            for p in posts:
                if p["id"] in seen:
                    continue
                seen.add(p["id"])
                if first_run and not SEND_EXISTING_ON_START:
                    continue  # don't flood you with old posts on the very first run
                if wanted(p):
                    send(p)
                    time.sleep(1)
            time.sleep(2)  # be gentle with Reddit
        save_seen(seen)
        first_run = False
        if "--once" in sys.argv:
            return
        time.sleep(POLL_MINUTES * 60)


if __name__ == "__main__":
    main()
