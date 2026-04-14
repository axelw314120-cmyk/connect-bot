"""
Extra slash commands (fun + owner update helpers).
Registered from discord_bot.register_extras().
"""

from __future__ import annotations

import asyncio
import random
import shutil
import subprocess
import textwrap
from datetime import UTC, datetime
from pathlib import Path
from typing import Awaitable, Callable

import discord
from discord import app_commands
from discord.ext import commands

EnsureAccess = Callable[[discord.Interaction], Awaitable[bool]]

FUN_COMMAND_HELP: tuple[tuple[str, str], ...] = (
    ("/coinflip", "Heads or tails."),
    ("/roll_dice", "Roll a d6 (or another die size)."),
    ("/roll_d20", "Roll a d20 for tabletop chaos."),
    ("/eight_ball", "Ask a yes/no question (for entertainment)."),
    ("/choose", "Pick between two options you type."),
    ("/reverse_text", "Reverse your text."),
    ("/shrug", "Classic shrug ASCII."),
    ("/tableflip", "(╯°□°)╯︵ ┻━┻"),
    ("/lenny", "( ͡° ͜ʖ ͡°)"),
    ("/coffee", "Bot offers a virtual coffee."),
    ("/compliment", "Random mild compliment."),
    ("/boop", "Boop."),
    ("/bot_roast", "The bot roasts itself, not you."),
    ("/vibe_check", "Random vibe verdict."),
    ("/chaos", "Summon mild chaos."),
    ("/skill_issue", "Meme line (joking)."),
    ("/touch_grass", "Friendly reminder to go outside."),
    ("/wisdom", "Fake profound quote."),
    ("/useless_fact", "Useless fact."),
    ("/dad_joke", "A dad joke."),
    ("/wyr", "Random would-you-rather."),
    ("/rate_me", "Rates you 0–10 (nonsense)."),
    ("/roll_percent", "Roll 0–100%."),
    ("/random_color", "Random hex color swatch."),
    ("/utc_time", "Current time in UTC."),
    ("/bot_uptime", "How long the bot process has been up."),
    ("/bot_version", "Bot software version string."),
    ("/cookie", "Virtual cookie."),
    ("/pat_bot", "Pat the bot."),
    ("/fortune_cookie", "Fortune cookie line."),
    ("/rps", "Rock paper scissors vs the bot."),
    ("/goofy_number", "A goofy number appears."),
    ("/pull_update", "Owner: run `git pull` in the repo (needs Git + .git)."),
    ("/update_status", "Owner: version, git info, and update hints."),
)


def _find_git_root(start: Path) -> Path | None:
    for p in [start, *start.parents]:
        if (p / ".git").is_dir() or (p / ".git").is_file():
            return p
    return None


def register_extras(
    bot: commands.Bot,
    *,
    ensure_access: EnsureAccess,
    owner_id: int | None,
    connect_dir: Path,
    git_repo_root: Path | None,
) -> None:
    tree = bot.tree

    async def _owner_only(interaction: discord.Interaction) -> bool:
        if owner_id is None:
            await interaction.response.send_message(
                "Set **DISCORD_OWNER_ID** in `.env` to use owner commands like this one.",
                ephemeral=True,
            )
            return False
        if interaction.user.id != owner_id:
            await interaction.response.send_message("Owner only.", ephemeral=True)
            return False
        return True

    # --- tiny fun commands ---

    @tree.command(name="coinflip", description="Heads or tails.")
    async def coinflip(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message(
            random.choice(["Heads.", "Tails.", "…it landed on edge. (not really)"]),
            ephemeral=True,
        )

    @tree.command(name="roll_dice", description="Roll an N-sided die (default 6).")
    @app_commands.describe(sides="Number of sides (2–100).")
    async def roll_dice(interaction: discord.Interaction, sides: int = 6) -> None:
        if not await ensure_access(interaction):
            return
        sides = max(2, min(100, sides))
        n = random.randint(1, sides)
        await interaction.response.send_message(f"You rolled **{n}** (d{sides}).", ephemeral=True)

    @tree.command(name="roll_d20", description="Roll a d20.")
    async def roll_d20(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        n = random.randint(1, 20)
        flair = " Nat 20!" if n == 20 else " Critical fail vibes." if n == 1 else ""
        await interaction.response.send_message(f"d20 → **{n}**{flair}", ephemeral=True)

    @tree.command(name="eight_ball", description="Magic 8-ball (for fun, not life advice).")
    @app_commands.describe(question="Optional question.")
    async def eight_ball(interaction: discord.Interaction, question: str | None = None) -> None:
        if not await ensure_access(interaction):
            return
        answers = (
            "Yes.",
            "No.",
            "Ask again later.",
            "Definitely maybe.",
            "Sources say… probably?",
            "Outlook hazy — try coffee.",
            "Signs point to snacks.",
            "Very doubtful (but cute).",
        )
        q = f"*“{question}”*\n\n" if question else ""
        await interaction.response.send_message(q + random.choice(answers), ephemeral=True)

    @tree.command(name="choose", description="Pick one of two options.")
    @app_commands.describe(a="First option", b="Second option")
    async def choose(interaction: discord.Interaction, a: str, b: str) -> None:
        if not await ensure_access(interaction):
            return
        pick = random.choice([a.strip() or "A", b.strip() or "B"])
        await interaction.response.send_message(f"I choose: **{pick}**", ephemeral=True)

    @tree.command(name="reverse_text", description="Reverse your text.")
    @app_commands.describe(text="Up to 200 chars.")
    async def reverse_text(interaction: discord.Interaction, text: str) -> None:
        if not await ensure_access(interaction):
            return
        t = text[:200]
        await interaction.response.send_message(f"`{t[::-1]}`", ephemeral=True)

    @tree.command(name="shrug", description="¯\\_(ツ)_/¯")
    async def shrug(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message(r"¯\_(ツ)_/¯", ephemeral=True)

    @tree.command(name="tableflip", description="(╯°□°)╯︵ ┻━┻")
    async def tableflip(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message("(╯°□°)╯︵ ┻━┻", ephemeral=True)

    @tree.command(name="lenny", description="( ͡° ͜ʖ ͡°)")
    async def lenny(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message("( ͡° ͜ʖ ͡°)", ephemeral=True)

    @tree.command(name="coffee", description="Virtual caffeine.")
    async def coffee(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message("☕ Here's a hot pretend coffee. Don't spill it on the router.", ephemeral=True)

    @tree.command(name="compliment", description="Mild compliment.")
    async def compliment(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        lines = (
            "Your timing for clicking buttons is *chef's kiss*.",
            "You seem like someone who remembers to save their work.",
            "Strong password energy (hopefully).",
            "You deserve a stable internet connection today.",
            "Legendary hydration potential.",
        )
        await interaction.response.send_message(random.choice(lines), ephemeral=True)

    @tree.command(name="boop", description="Boop.")
    async def boop(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message("*boop*", ephemeral=True)

    @tree.command(name="bot_roast", description="The bot roasts itself.")
    async def bot_roast(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        lines = (
            "I'm basically a toaster with opinions.",
            "I run on electricity and poor sleep schedules.",
            "My code has more branches than a family reunion.",
            "I'm the side quest of productivity.",
        )
        await interaction.response.send_message(random.choice(lines), ephemeral=True)

    @tree.command(name="vibe_check", description="Random vibe verdict.")
    async def vibe_check(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        score = random.randint(1, 100)
        await interaction.response.send_message(f"Vibe check: **{score}/100**", ephemeral=True)

    @tree.command(name="chaos", description="Mild chaos.")
    async def chaos(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message(
            random.choice(
                [
                    "Chaos deployed: your desktop icons are *emotionally* rearranged (they aren't).",
                    "A raccoon in a lab coat approves this message.",
                    "Entropy +1. Nothing broke. Probably.",
                ]
            ),
            ephemeral=True,
        )

    @tree.command(name="skill_issue", description="Joking meme line.")
    async def skill_issue(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message(
            "That's a skill issue — the tutorial NPC said so. (Joking.)", ephemeral=True
        )

    @tree.command(name="touch_grass", description="Friendly outdoor reminder.")
    async def touch_grass(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message(
            "Reminder: sunlight is a free DLC for humans. (Grass optional.)", ephemeral=True
        )

    @tree.command(name="wisdom", description="Fake profound quote.")
    async def wisdom(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        quotes = (
            "If you listen closely, the Wi‑Fi is just screaming in binary.",
            "A journey of a thousand commits begins with `print('test')`.",
            "The cloud is someone else's computer — with better marketing.",
        )
        await interaction.response.send_message(random.choice(quotes), ephemeral=True)

    @tree.command(name="useless_fact", description="Useless fact.")
    async def useless_fact(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        facts = (
            "Octopuses have three hearts. Your bot has zero hearts but tries its best.",
            "Bananas are berries. This fact won't fix your code.",
            "Hot water freezes faster than cold under some conditions (Mpemba). Weird flex.",
        )
        await interaction.response.send_message(random.choice(facts), ephemeral=True)

    @tree.command(name="dad_joke", description="A dad joke.")
    async def dad_joke(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        jokes = (
            "I only know 25 letters of the alphabet — I don't know y.",
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "I told my computer I needed a break. It said: `Ctrl` won't help you here.",
        )
        await interaction.response.send_message(random.choice(jokes), ephemeral=True)

    @tree.command(name="wyr", description="Random would-you-rather.")
    async def wyr(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        pairs = (
            ("Unlimited snacks", "Unlimited Wi‑Fi"),
            ("Keyboard that clicks loudly", "Mouse that squeaks"),
            ("Tabs: 3", "Tabs: 300"),
            ("Always dark mode", "Always light mode"),
        )
        a, b = random.choice(pairs)
        await interaction.response.send_message(f"Would you rather **{a}** or **{b}**?", ephemeral=True)

    @tree.command(name="rate_me", description="Nonsense 0–10 rating.")
    async def rate_me(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        n = random.randint(0, 10)
        await interaction.response.send_message(f"I rate you **{n}/10** (scientifically dubious).", ephemeral=True)

    @tree.command(name="roll_percent", description="Roll 0–100%.")
    async def roll_percent(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        n = random.randint(0, 100)
        await interaction.response.send_message(f"Rolled **{n}%**", ephemeral=True)

    @tree.command(name="random_color", description="Random hex color.")
    async def random_color(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        hx = f"#{random.randint(0, 0xFFFFFF):06x}"
        await interaction.response.send_message(f"Your color: **{hx}**", ephemeral=True)

    @tree.command(name="utc_time", description="Current UTC time (ISO).")
    async def utc_time(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        await interaction.response.send_message(f"UTC now: `{now}`", ephemeral=True)

    @tree.command(name="bot_uptime", description="Bot process uptime.")
    async def bot_uptime(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        started = getattr(bot, "started_at", None)
        if started is None:
            await interaction.response.send_message("Uptime not ready yet — try again in a second.", ephemeral=True)
            return
        delta = discord.utils.utcnow() - started
        secs = int(delta.total_seconds())
        h, r = divmod(secs, 3600)
        m, s = divmod(r, 60)
        await interaction.response.send_message(f"Bot up for **{h}h {m}m {s}s** (since last connect).", ephemeral=True)

    @tree.command(name="bot_version", description="Bot version from version.py.")
    async def bot_version(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        from version import BOT_VERSION

        await interaction.response.send_message(f"**{BOT_VERSION}**", ephemeral=True)

    @tree.command(name="cookie", description="Virtual cookie.")
    async def cookie(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message("🍪 Cookie acquired. (0 calories, 100% vibes.)", ephemeral=True)

    @tree.command(name="pat_bot", description="Pat pat.")
    async def pat_bot(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        await interaction.response.send_message("*happy bot noises* ✨", ephemeral=True)

    @tree.command(name="fortune_cookie", description="Fortune cookie line.")
    async def fortune_cookie(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        fortunes = (
            "You will soon discover a feature you didn't know you needed.",
            "A reboot fixes more than you'd like to admit.",
            "Your next bug is already proud of itself.",
            "Good news travels at LAN speed; bad news travels at `git blame` speed.",
        )
        await interaction.response.send_message(f"🥠 {random.choice(fortunes)}", ephemeral=True)

    @tree.command(name="rps", description="Rock paper scissors vs the bot.")
    @app_commands.describe(move="Your move")
    @app_commands.choices(
        move=[
            app_commands.Choice(name="Rock", value="rock"),
            app_commands.Choice(name="Paper", value="paper"),
            app_commands.Choice(name="Scissors", value="scissors"),
        ]
    )
    async def rps(interaction: discord.Interaction, move: app_commands.Choice[str]) -> None:
        if not await ensure_access(interaction):
            return
        you = move.value
        bot_move = random.choice(["rock", "paper", "scissors"])
        win = (
            (you == "rock" and bot_move == "scissors")
            or (you == "paper" and bot_move == "rock")
            or (you == "scissors" and bot_move == "paper")
        )
        tie = you == bot_move
        if tie:
            msg = f"Tie — we both chose **{you}**."
        elif win:
            msg = f"You chose **{you}**, I chose **{bot_move}**. You win."
        else:
            msg = f"You chose **{you}**, I chose **{bot_move}**. I win (rng moment)."
        await interaction.response.send_message(msg, ephemeral=True)

    @tree.command(name="goofy_number", description="A goofy number.")
    async def goofy_number(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        n = random.randint(-999, 9999)
        await interaction.response.send_message(f"Today's goofy number: **{n}**", ephemeral=True)

    # --- update / git ---

    def _repo() -> Path | None:
        if git_repo_root is not None:
            marker = git_repo_root / ".git"
            if marker.is_dir() or marker.is_file():
                return git_repo_root
        return _find_git_root(connect_dir)

    @tree.command(name="pull_update", description="Owner: git pull in the detected repo folder.")
    async def pull_update(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        if not await _owner_only(interaction):
            return
        repo = _repo()
        if repo is None:
            await interaction.response.send_message(
                "No git repo found. Put your project in a folder with `.git`, or set **GIT_REPO_ROOT** in `.env` "
                "to that folder. You still need **Git** installed and a **remote** configured (`git remote -v`).",
                ephemeral=True,
            )
            return
        if shutil.which("git") is None:
            await interaction.response.send_message("`git` not found in PATH. Install Git for Windows.", ephemeral=True)
            return
        await interaction.response.defer(thinking=True, ephemeral=True)

        def run_pull() -> tuple[int, str, str]:
            proc = subprocess.run(
                ["git", "-C", str(repo), "pull", "--ff-only"],
                capture_output=True,
                text=True,
                timeout=120,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
            out = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
            return proc.returncode, out.strip() or "(no output)", str(repo)

        try:
            code, output, rpath = await asyncio.to_thread(run_pull)
        except subprocess.TimeoutExpired:
            await interaction.followup.send("`git pull` timed out after 120s.", ephemeral=True)
            return
        except OSError as e:
            await interaction.followup.send(f"Could not run git: `{e}`", ephemeral=True)
            return

        body = textwrap.shorten(output, width=1800, placeholder="…")
        if code == 0:
            await interaction.followup.send(
                f"**OK** — pulled in `{rpath}`.\n```{body}```\nRestart the bot process to load new code.",
                ephemeral=True,
            )
        else:
            await interaction.followup.send(
                f"**git pull failed** (exit {code}) in `{rpath}`.\n```{body}```",
                ephemeral=True,
            )

    @tree.command(name="update_status", description="Owner: version + git remote hints.")
    async def update_status(interaction: discord.Interaction) -> None:
        if not await ensure_access(interaction):
            return
        if not await _owner_only(interaction):
            return
        from version import BOT_VERSION

        repo = _repo()
        git_ok = shutil.which("git") is not None
        lines = [
            f"**BOT_VERSION:** `{BOT_VERSION}`",
            f"**Git in PATH:** `{git_ok}`",
            f"**Repo detected:** `{repo}`" if repo else "**Repo detected:** none",
            "",
            "**How updates work:** push from your laptop to any Git host (GitHub, GitLab, etc.), "
            "then on the PC run **`/pull_update`** (or `git pull` manually) and restart the bot.",
            "**GitHub is optional** — you only need *a* `git remote` both machines can reach.",
        ]
        await interaction.response.send_message("\n".join(lines), ephemeral=True)
