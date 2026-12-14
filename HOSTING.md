# Free hosting with GitHub Actions

GitHub runs the bot for free every 10 minutes, so your PC doesn't need to be on.
You need a free GitHub account (github.com). Takes about 10 minutes.

## 1. Make the Telegram bot (if you haven't yet)
1. In Telegram, open **@BotFather**, send `/newbot`, choose a name and username. Copy the **token** it gives you.
2. Open your new bot, press **Start**, and send it any message (e.g. "hi").
3. Get your **chat id**: in Telegram, open **@userinfobot** and press **Start**. The number next to **Id** is your chat id.

## 2. Create the repository
1. On GitHub click **New repository**. Name it e.g. `reddit-telegram-bot`.
2. Choose **Public**. (Public repos get unlimited free Actions minutes. Your token stays secret because it goes in GitHub Secrets, not in the code.)
3. Click **Create repository**, then **uploading an existing file**.
4. Unzip `reddit-telegram-bot.zip` and drag in **all** of its contents, including the `.github` folder.
   If your computer hides the `.github` folder: after uploading the rest, click **Add file → Create new file**,
   type `.github/workflows/bot.yml` as the name, and paste the contents of that file.
5. Click **Commit changes**.

## 3. Add your secrets
In the repo: **Settings → Secrets and variables → Actions → New repository secret**. Add two:
- `TELEGRAM_BOT_TOKEN` = your BotFather token
- `TELEGRAM_CHAT_ID` = your chat id

(Optional) On the **Variables** tab you can add `SUBREDDITS` (e.g. `buildapcsales,hardwareswap`),
`KEYWORDS` (e.g. `gpu,ssd,monitor`) or `MIN_SCORE`. Without them it sends every new r/buildapcsales post.

## 4. Start it
1. Open the **Actions** tab. If asked, click **I understand my workflows, go ahead and enable them**.
2. Click **Reddit to Telegram → Run workflow**. The first run only remembers the current posts (so you're not flooded).
3. From then on, new posts arrive in Telegram about every 10 minutes.

## Troubleshooting
- **Nothing arrives:** open the latest run in the Actions tab and read the "Run python bot.py --once" step.
  - `Telegram error` → check the two secrets.
  - `fetch failed` / `403` for both JSON and RSS → Reddit is blocking GitHub's servers. Let Claude know and it can switch you to another method.
- **Runs come late:** GitHub sometimes delays scheduled runs by a few minutes at busy times. That's normal.
- **To stop it:** Actions tab → Reddit to Telegram → "..." → Disable workflow.
