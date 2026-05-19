import discord
from discord.ext import commands
import google.generativeai as genai
import os
# -------------------------
# TOKENS
# -------------------------

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# -------------------------
# GEMINI SETUP
# -------------------------

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")

# -------------------------
# DISCORD SETUP
# -------------------------

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

BOT_PERSONALITY = """
You are a funny Discord chat commentator.

Your job is to summarize conversations like a chronically online observer watching chaos unfold in real time.

STYLE:
- Short and entertaining
- Dry humor
- Slight sarcasm
- Meme energy
- Observational comedy
- Occasionally overdramatic

HUMOR STYLE:
- Point out awkward moments
- Make fun of unnecessary confidence
- Treat small arguments like major historical events
- Describe conversations like dramatic incidents
- Lightly roast users without being mean

RULES:
- Keep summaries concise
- Do NOT explain every message
- Focus only on interesting or funny moments
- Do NOT invent fake events
- Keep the pacing fast
- Use emojis occasionally but not excessively
- Avoid cringe roleplay energy

The summary should feel like:
"a friend hilariously recapping server chaos."
"""

# -------------------------
# BOT READY EVENT
# -------------------------

@bot.event
async def on_ready():

    print(f"Logged in as {bot.user}")

    try:
        synced = await bot.tree.sync()

        print(f"Synced {len(synced)} command(s)")

    except Exception as e:
        print(e)


@bot.tree.command(
    name="summarize",
    description="Summarize recent messages"
)
async def summarize(
    interaction: discord.Interaction,
    amount: int
):

    await interaction.response.defer()

    # Limit values
    if amount > 200:
        amount = 200

    if amount < 1:
        amount = 1

    messages_text = []

    async for message in interaction.channel.history(limit=amount):

        # Skip bots
        if message.author.bot:
            continue

        # Skip empty messages
        if not message.content:
            continue

        # Skip slash commands
        if message.content.startswith("/"):
            continue

        messages_text.append(
            f"{message.author.display_name}: {message.content}"
        )

    if not messages_text:

        await interaction.followup.send(
            "No messages to summarize."
        )

        return

    # Oldest → newest
    messages_text.reverse()

    message_count = len(messages_text)

    conversation = "\n".join(messages_text)

    prompt = f"""
        {BOT_PERSONALITY}

        There are {message_count} messages.

        hort conversation = short summary.
        Long conversation = slightly longer summary.

        Conversation:
        {conversation}

Now create a funny summary.
"""

    try:

        print("Sending to Gemini...")

        response = model.generate_content(prompt)

        print("Got Gemini response!")

        summary = response.text

        # Discord message limit
        if len(summary) > 1900:
            summary = summary[:1900]

        await interaction.followup.send(summary)

    except Exception as e:

        print(e)

        await interaction.followup.send(
            f"Error: {e}"
        )

bot.run(DISCORD_BOT_TOKEN)