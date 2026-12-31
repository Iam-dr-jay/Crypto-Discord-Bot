# Crypto Discord Bot

A Discord bot that posts the Bitcoin price from Binance every 5 minutes to text channels whose names contain `market-feed`. Use `!btc` to get the current price on demand. Every 10 minutes, the bot also checks members' payments and grants the `VIP Member` role to verified members.

## Setup

1. Create a bot in the [Discord Developer Portal](https://discord.com/developers/applications) and enable the **Server Members Intent** for it.
2. Create a role named `VIP Member` in your server. Give the bot permission to manage roles and place the bot's role above `VIP Member`. Create a text channel with `market-feed` in its name.
3. Install the dependencies with Python 3:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

4. Set the environment variables and run the bot:

```bash
export DISCORD_BOT_TOKEN="your-discord-bot-token"
python Bot.py
```

The bot reads variables directly from the process environment. It does not load a `.env` file, even though `python-dotenv` is listed in the requirements. Never commit your token.

| Variable | Required | Purpose |
| --- | --- | --- |
| `DISCORD_BOT_TOKEN` | Yes | Discord bot token. |
| `BINANCE_API_URL` | No | Price endpoint. Defaults to Binance's BTC/USDT ticker. |
| `PAID_USER_IDS_FILE` | No | Path to a private JSON file listing Discord user IDs whose payments have been confirmed. |
| `WALLET_ADDRESS` | No | Read by the bot, but currently unused. |


## VIP verification

No payment provider is connected. By default, `verify_payment(member)` returns `False`, so the bot grants no new VIP access and logs the unverified members. Verification errors also deny access.

To approve payments manually, create a JSON file outside this repository containing the Discord user IDs of people whose payments you have confirmed:

```json
["123456789012345678"]
```

Then set `PAID_USER_IDS_FILE=/path/to/paid-users.json` before starting the bot. The file is read again on each check. A missing or invalid file denies access.

To automate verification, replace the `TODO` at the end of `verify_payment(member)` in `Bot.py` with your payment provider's check. Return `True` only when that specific member's payment is confirmed complete. `WALLET_ADDRESS` does not enable any transaction monitoring.

The bot only adds roles. It does not remove VIP access from existing `VIP Member` holders, including anyone who received the role under the previous behavior. Review that role in your server and remove anyone who should not have it.
