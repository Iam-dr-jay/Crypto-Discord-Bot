# Import necessary libraries
import discord
from discord.ext import commands, tasks
import requests
import asyncio
import os
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
WALLET_ADDRESS = os.getenv("WALLET_ADDRESS")
BINANCE_API_URL = os.getenv("BINANCE_API_URL", "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT")

# Set bot command prefix and intents
intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Function to fetch BTC price from Binance API
async def get_btc_price():
    try:
        response = requests.get(BINANCE_API_URL)
        data = response.json()
        price = data["price"]
        return f"Current BTC Price: ${price}"
    except Exception as e:
        return f"Error fetching price: {e}"

# Verify whether this specific member's payment is confirmed.
async def verify_payment(member):
    path = os.getenv("PAID_USER_IDS_FILE")
    if path:
        try:
            with open(path, encoding="utf-8") as f:
                paid_ids = json.load(f)
            if not isinstance(paid_ids, list) or not all(
                isinstance(user_id, str) and user_id.isascii() and user_id.isdigit()
                for user_id in paid_ids
            ):
                raise ValueError("Expected a JSON array of Discord user ID strings")
            if str(member.id) in paid_ids:
                return True
        except (OSError, ValueError) as e:
            logger.error("Could not read paid user list: %s", e)
            return False

    # TODO: Add the actual payment provider here.
    # Return True only after confirming that this member's payment is complete.
    return False

# Background task to fetch BTC price updates
@tasks.loop(minutes=5)
async def btc_price_update():
    price = await get_btc_price()
    for guild in bot.guilds:
        for channel in guild.text_channels:
            if "market-feed" in channel.name:  # Send to market-feed channel
                await channel.send(price)

# Background task to check payments
@tasks.loop(minutes=10)
async def check_payments():
    for guild in bot.guilds:
        vip_role = discord.utils.get(guild.roles, name="VIP Member")
        if vip_role:
            for member in guild.members:
                if member.bot or vip_role in member.roles:
                    continue
                try:
                    verified = await verify_payment(member)
                except Exception:
                    logger.exception("Payment verification failed for user %s in guild %s", member.id, guild.id)
                    verified = False
                if verified is not True:
                    logger.info("VIP access not granted: payment unverified for user %s in guild %s", member.id, guild.id)
                    continue
                await member.add_roles(vip_role)
                try:
                    await member.send("Your payment has been verified. You have been granted VIP access.")
                except discord.HTTPException:
                    logger.warning("VIP access granted, but could not message user %s", member.id)

# Event: Bot Ready
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    btc_price_update.start()
    check_payments.start()

# Command: Get BTC Price
@bot.command()
async def btc(ctx):
    price = await get_btc_price()
    await ctx.send(price)

# Run bot
bot.run(DISCORD_BOT_TOKEN)