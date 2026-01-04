import os
from discord.ext import commands
import asyncio
from collections import defaultdict
import time

# ---------- INTENTS ----------
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="+", intents=intents)

# ---------- ON READY ----------
@bot.event
async def on_ready():
    print(f"✅ Bot connecté en tant que {bot.user}")

# ---------- CLEAR ----------
@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f"🧹 {amount} messages supprimés")
    await asyncio.sleep(3)
    await msg.delete()

# ---------- NUKE ----------
@bot.command()
@commands.has_permissions(manage_messages=True)
async def nuke(ctx):
    await ctx.channel.purge()
    await ctx.send("💣 Salon nettoyé", delete_after=3)

# ---------- BAN ----------
@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="Aucune raison"):
    await member.ban(reason=reason)
    await ctx.send(f"🔨 {member.name} a été banni")

# ---------- DEBAN ----------
@bot.command()
@commands.has_permissions(ban_members=True)
async def deban(ctx, user_id: int):
    user = await bot.fetch_user(user_id)
    await ctx.guild.unban(user)
    await ctx.send(f"♻️ {user.name} a été débanni")

# ---------- ADD ROLE ----------
@bot.command()
@commands.has_permissions(manage_roles=True)
async def add(ctx, role: discord.Role, member: discord.Member):
    await member.add_roles(role)
    await ctx.send(f"✅ Rôle **{role.name}** ajouté à **{member.name}**")

# ---------- ANTI RAID ----------
user_messages = defaultdict(list)

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    now = time.time()
    user_messages[message.author.id].append(now)
    user_messages[message.author.id] = [
        t for t in user_messages[message.author.id] if now - t < 5
    ]

    if len(user_messages[message.author.id]) >= 6:
        try:
            await message.author.timeout(
                discord.utils.utcnow() + discord.timedelta(minutes=5),
                reason="Anti-raid"
            )
            await message.channel.send(
                f"🚨 {message.author.mention} mute auto (anti-raid)"
            )
        except:
            pass

    await bot.process_commands(message)

# -------- RUN --------
TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)