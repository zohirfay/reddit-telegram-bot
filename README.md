# Subreddit → Telegram bot

Checks one or more subreddits every few minutes and sends each new post to you in Telegram.

## Setup (about 5 minutes)

1. **Install Python 3.9+** (python.org) if you don't have it.
2. **Create the bot.** In Telegram, open **@BotFather**, send `/newbot`, pick a name and username. BotFather gives you a token like `123456:ABC...`.
3. **Install and configure.** In this folder:
   ```
   pip install -r requirements.txt
   cp .env.example .env        (Windows: copy .env.example .env)
   ```
   Open `.env` and paste the token after `TELEGRAM_BOT_TOKEN=`. Set `SUBREDDITS=` to the ones you want.
4. **Get your chat id.** Open your new bot in Telegram, press **Start** and send it any message. Then run:
   ```
   python bot.py --chat-id
   ```
   Copy the number into `TELEGRAM_CHAT_ID=` in `.env`.
5. **Run it:**
   ```
   python bot.py
   ```
   On the first run it remembers the current posts without sending them, so you only get posts made from now on. (Set `SEND_EXISTING_ON_START=true` to get them anyway.)

## Settings (in `.env`)

| Setting | What it does |
|---|---|
| `SUBREDDITS` | Comma-separated, e.g. `python,worldnews` |
| `POLL_MINUTES` | How often to check (default 5) |
| `MIN_SCORE` | Skip posts with fewer upvotes than this |
| `KEYWORDS` | Only send posts containing one of these words |
| `SKIP_NSFW` | `true` to skip NSFW posts |

## Keeping it running

The bot only works while `python bot.py` is running. Options:
- **Your PC:** leave the terminal open, or add it to startup.
- **A Linux server / VPS / Raspberry Pi:** run it with `nohup python bot.py &` or a systemd service.
- **Free hosting:** services like PythonAnywhere or Railway can run it.

## Notes

- Uses Reddit's public feeds, so no Reddit account or API key is needed. If Reddit blocks the JSON feed it falls back to RSS automatically.
- `seen.json` stores which posts were already sent; delete it to reset.
