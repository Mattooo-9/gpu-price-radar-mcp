"""Telegram alert pusher for live GPU spot-price drops with affiliate links.

Run dry test:
    python alert_bot.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from pathlib import Path
from typing import Any

from gpu_radar import filter_offers, load_dotenv, refresh_prices

BASE_DIR = Path(__file__).parent
DEFAULT_THRESHOLDS = {
    "RTX 4090": 0.45,
    "RTX 5090": 0.85,
    "A100": 1.35,
    "H100": 2.40,
}


def find_deals(offers: list[dict[str, Any]], thresholds: dict[str, float]) -> list[dict[str, Any]]:
    deals: list[dict[str, Any]] = []
    for needle, max_price in thresholds.items():
        hits = filter_offers(offers, gpu_query=needle, max_price_per_hr=max_price, limit=1)
        if hits:
            deals.append({"target": needle, "threshold": max_price, "offer": hits[0]})
    return deals


def format_alert_message(deals: list[dict[str, Any]], updated_utc: str) -> str:
    lines = [f"🔥 GPU Price Drop Alert ({updated_utc})", ""]
    for d in deals:
        o = d["offer"]
        lines.append(
            f"• {o['gpu_name']} ({o['vram_gb']} GB) — ${o['price_per_hr']:.3f}/hr "
            f"(порог ≤ ${d['threshold']:.2f}) | {o['provider']} [{o['tier']}]\n  {o['deploy_url']}"
        )
    lines.append("\n(Ref links help keep this radar free.)")
    return "\n".join(lines)


def send_telegram_channel(bot_token: str, channel_id: str, text: str) -> None:
    payload = json.dumps(
        {
            "chat_id": channel_id,
            "text": text[:4000],
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        resp.read()


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    snap = refresh_prices()
    deals = find_deals(snap["offers"], DEFAULT_THRESHOLDS)
    if not deals:
        print(f"No offers below threshold (checked {snap['count']} live offers at {snap['updated_utc']}).")
        return

    msg = format_alert_message(deals, snap["updated_utc"])
    if args.dry_run:
        print(msg)
        return

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    channel = os.environ.get("TELEGRAM_CHANNEL_ID", "").strip()
    if not token or not channel:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID in .env (or pass --dry-run).")
    send_telegram_channel(token, channel, msg)
    print(f"Alert sent ({len(deals)} deals).")


if __name__ == "__main__":
    main()
