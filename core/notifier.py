"""Telegram notifier — sends signal alerts."""
import os
import asyncio
import requests
import logging
from agents.base_agent import Signal

log = logging.getLogger("zetaperps.notifier")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "")

DIR_EMOJI = {"long": "🟢", "short": "🔴", "neutral": "⚪"}


def _fmt_signal(s: Signal) -> str:
    e = DIR_EMOJI.get(s.direction, "⚪")
    return (
        f"{e} *{s.symbol}* [{s.agent.upper()}]\n"
        f"Direction: `{s.direction}` | Strength: `{s.strength:.0%}`\n"
        f"_{s.reason}_"
    )


def _send(text: str) -> None:
    if not BOT_TOKEN or not CHAT_ID:
        log.warning("Telegram not configured — skipping notification")
        return
    try:
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"},
            timeout=10,
        )
    except Exception as e:
        log.error("Telegram send error: %s", e)


async def notify_signals(signals: list[Signal]) -> None:
    top = [s for s in signals if s.strength >= 0.5][:5]
    if not top:
        return

    header = f"🤖 *Zetaperps Agent Report* — {len(top)} signal(s)\n{'─'*28}\n\n"
    body   = "\n\n".join(_fmt_signal(s) for s in top)
    await asyncio.to_thread(_send, header + body)
