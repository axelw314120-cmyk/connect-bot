"""
Personal Discord bot: slash commands for IP info, status, and a screen snapshot.

Run from this folder:
  pip install -r requirements.txt
  copy .env.example .env
  # Edit .env with DISCORD_TOKEN (never commit it)
  python discord_bot.py

Security:
  - Revoke any bot token that was pasted in chat or checked into git; create a new one.
  - Prefer setting DISCORD_OWNER_ID so only your account can trigger commands.
  - This is not a replacement for real remote desktop (RDP, RustDesk, Tailscale, etc.).
"""

from __future__ import annotations

import asyncio
import io
import os
import platform
import sys
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv
from PIL import Image, ImageGrab

from extra_slash import FUN_COMMAND_HELP, register_extras
from ip_info import get_hostname, get_local_ip, get_public_ip

# Load .env next to this file (not from the shell's current directory).
_CONNECT_DIR = Path(__file__).resolve().parent
_ENV_FILE = _CONNECT_DIR / ".env"
load_dotenv(_ENV_FILE)


def _clean_env_value(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        s = s[1:-1].strip()
    return s


TOKEN = _clean_env_value(os.getenv("DISCORD_TOKEN", ""))
CHANNEL_ID = int(os.getenv("DISCORD_CHANNEL_ID", "0"))
OWNER_ID_RAW = os.getenv("DISCORD_OWNER_ID", "").strip()
OWNER_ID: int | None = int(OWNER_ID_RAW) if OWNER_ID_RAW.isdigit() else None
GUILD_ID_RAW = os.getenv("DISCORD_GUILD_ID", "").strip()
GUILD_ID: int | None = int(GUILD_ID_RAW) if GUILD_ID_RAW.isdigit() else None
GIT_REPO_ROOT_RAW = os.getenv("GIT_REPO_ROOT", "").strip()
GIT_REPO_ROOT: Path | None = (
    Path(GIT_REPO_ROOT_RAW).expanduser().resolve() if GIT_REPO_ROOT_RAW else None
)

# Human-readable registry for /list (core + extras).
_CORE_COMMANDS: tuple[tuple[str, str], ...] = (
    ("/get_ip", "Show this PC's hostname, local IPv4, and public IPv4."),
    ("/list", "List all slash commands and short descriptions."),
    ("/ping", "Bot gateway latency (rough health check)."),
    ("/status", "Hostname, OS, and Python version."),
    ("/view", "Capture the primary screen and upload a snapshot (read-only)."),
)
COMMAND_ENTRIES: tuple[tuple[str, str], ...] = _CORE_COMMANDS + FUN_COMMAND_HELP


def _format_command_list() -> str:
    lines = [f"{name} — {desc}" for name, desc in COMMAND_ENTRIES]
    return "**Commands**\n" + "\n".join(lines)


_LIST_CHAR_SOFT_LIMIT = 1900


def _allowed_channel(interaction: discord.Interaction) -> bool:
    if CHANNEL_ID and interaction.channel_id != CHANNEL_ID:
        return False
    return True


def _allowed_user(interaction: discord.Interaction) -> bool:
    if OWNER_ID is None:
        return True
    return interaction.user.id == OWNER_ID


async def _ensure_access(interaction: discord.Interaction) -> bool:
    if not _allowed_user(interaction):
        await interaction.response.send_message(
            "You are not allowed to use this bot.", ephemeral=True
        )
        return False
    if not _allowed_channel(interaction):
        await interaction.response.send_message(
            "Use this bot in the configured channel only.", ephemeral=True
        )
        return False
    return True


def _capture_screen_jpeg(max_width: int = 1920, quality: int = 82) -> io.BytesIO:
    img = ImageGrab.grab()
    w, h = img.size
    if w > max_width:
        ratio = max_width / float(w)
        img = img.resize((max_width, max(int(h * ratio), 1)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True)
    buf.seek(0)
    return buf


intents = discord.Intents.default()
intents.guilds = True

bot = commands.Bot(command_prefix="\u200b", intents=intents)
bot.started_at = None  # set in on_ready (for /bot_uptime)


@bot.event
async def on_ready() -> None:
    assert bot.user is not None
    bot.started_at = discord.utils.utcnow()
    print(f"Logged in as {bot.user} (id={bot.user.id})")
    if GUILD_ID:
        g = discord.Object(id=GUILD_ID)
        bot.tree.copy_global_to(guild=g)
        await bot.tree.sync(guild=g)
        print(f"Slash commands synced to guild {GUILD_ID}.")
    else:
        await bot.tree.sync()
        print("Slash commands synced globally (may take a few minutes to appear).")


@bot.tree.command(name="get_ip", description="Show local and public IPv4 for this PC.")
async def slash_get_ip(interaction: discord.Interaction) -> None:
    if not await _ensure_access(interaction):
        return
    await interaction.response.defer(thinking=True, ephemeral=True)
    local_ip = get_local_ip()
    public_ip = get_public_ip()
    host = get_hostname()
    pub = public_ip or "(unreachable — check internet / firewall)"
    text = (
        f"**Hostname:** `{host}`\n"
        f"**Local IP:** `{local_ip}`\n"
        f"**Public IP:** `{pub}`"
    )
    await interaction.followup.send(text, ephemeral=True)


@bot.tree.command(name="list", description="List all bot slash commands.")
async def slash_list(interaction: discord.Interaction) -> None:
    if not await _ensure_access(interaction):
        return
    text = _format_command_list()
    if len(text) <= _LIST_CHAR_SOFT_LIMIT:
        await interaction.response.send_message(text, ephemeral=True)
        return
    buf = io.BytesIO(text.encode("utf-8"))
    await interaction.response.send_message(
        "Full command list (long) — see `commands.txt`.",
        file=discord.File(buf, "commands.txt"),
        ephemeral=True,
    )


@bot.tree.command(name="ping", description="Bot latency check.")
async def slash_ping(interaction: discord.Interaction) -> None:
    if not await _ensure_access(interaction):
        return
    ms = round(bot.latency * 1000)
    await interaction.response.send_message(
        f"Pong — WebSocket latency ~{ms} ms (Discord gateway).", ephemeral=True
    )


@bot.tree.command(name="status", description="Hostname, OS, and Python version.")
async def slash_status(interaction: discord.Interaction) -> None:
    if not await _ensure_access(interaction):
        return
    lines = [
        f"**Hostname:** `{get_hostname()}`",
        f"**OS:** `{platform.system()} {platform.release()}`",
        f"**Python:** `{sys.version.split()[0]}`",
    ]
    await interaction.response.send_message("\n".join(lines), ephemeral=True)


@bot.tree.command(
    name="view",
    description="Upload a single screen snapshot from this PC (not full remote control).",
)
async def slash_view(interaction: discord.Interaction) -> None:
    if not await _ensure_access(interaction):
        return
    await interaction.response.defer(thinking=True)

    def grab() -> io.BytesIO:
        return _capture_screen_jpeg()

    try:
        buf = await asyncio.to_thread(grab)
    except Exception as e:  # noqa: BLE001 — surface capture errors to user
        await interaction.followup.send(f"Screen capture failed: `{e}`")
        return

    buf.seek(0, io.SEEK_END)
    size = buf.tell()
    buf.seek(0)
    if size > 8 * 1024 * 1024:
        await interaction.followup.send(
            "Snapshot is larger than 8 MiB; lower resolution or use a different tool."
        )
        return

    file = discord.File(buf, filename="screen.jpg")
    await interaction.followup.send(
        content="Screen snapshot (read-only). For real remote control, use RDP, RustDesk, or Tailscale.",
        file=file,
    )


register_extras(
    bot,
    ensure_access=_ensure_access,
    owner_id=OWNER_ID,
    connect_dir=_CONNECT_DIR,
    git_repo_root=GIT_REPO_ROOT,
)


def main() -> None:
    if not TOKEN:
        print(
            "DISCORD_TOKEN is missing or empty.\n"
            f"  Expected file: {_ENV_FILE}\n"
            "  Add a line: DISCORD_TOKEN=your_token_here\n"
            "  (no quotes; if the file is new, name it exactly .env not .env.txt)\n"
            "  See .env.example for the full list of variables.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    if not CHANNEL_ID:
        print("Set DISCORD_CHANNEL_ID in .env.", file=sys.stderr)
        raise SystemExit(1)
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
