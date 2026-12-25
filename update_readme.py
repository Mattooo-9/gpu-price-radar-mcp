"""Update README.md live GPU price table and data/live_prices.json (used by GitHub Actions)."""

from __future__ import annotations

import pathlib
from gpu_radar import filter_offers, format_markdown_table, refresh_prices

ROOT = pathlib.Path(__file__).parent
README = ROOT / "README.md"
START = "<!-- LIVE_PRICES_START -->"
END = "<!-- LIVE_PRICES_END -->"


def select_featured(offers: list[dict]) -> list[dict]:
    """Pick cheapest overall offers plus key flagship GPUs (4090/5090/A100/H100) without duplicates."""
    seen: set[tuple[str, str]] = set()
    picked: list[dict] = []

    def add(item: dict) -> None:
        key = (item.get("provider", ""), item.get("gpu_id", ""))
        if key not in seen:
            seen.add(key)
            picked.append(item)

    for o in offers[:6]:
        add(o)
    for needle in ("RTX 4090", "RTX 5090", "A6000", "L40S", "A100", "H100", "B200"):
        hits = filter_offers(offers, gpu_query=needle, limit=1)
        if hits:
            add(hits[0])
    picked.sort(key=lambda r: float(r["price_per_hr"]))
    return picked


def main() -> None:
    snap = refresh_prices()
    if not snap.get("offers"):
        print(f"Skipping README update — no offers fetched. Errors: {snap.get('errors')}")
        return

    featured = select_featured(snap["offers"])
    has_vast = any(o["provider"] == "Vast.ai" for o in snap["offers"])
    has_paralon = any(o["provider"] == "ParalonCloud" for o in snap["offers"])
    providers = ["Runpod API"]
    if has_vast:
        providers.append("Vast.ai")
    if has_paralon:
        providers.append("ParalonCloud")
    attr = " Prices from ParalonCloud linked directly." if has_paralon else ""
    block = (
        f"{START}\n"
        f"_Last auto-updated: **{snap['updated_utc']}** ({snap['count']} live offers via {' + '.join(providers)}).{attr} "
        f"Raw JSON feed: [`data/live_prices.json`](https://raw.githubusercontent.com/Mattooo-9/gpu-price-radar-mcp/main/data/live_prices.json) · "
        f"[Compare LLM API prices](https://github.com/Mattooo-9/ai-model-price-radar-mcp)_\n\n"
        f"{format_markdown_table(featured)}\n"
        f"{END}"
    )

    text = README.read_text(encoding="utf-8")
    if START in text and END in text:
        pre, rest = text.split(START, 1)
        _, post = rest.split(END, 1)
        updated = pre + block + post
    else:
        updated = text.rstrip() + "\n\n## Live GPU Prices\n\n" + block + "\n"

    README.write_text(updated, encoding="utf-8")
    print(f"README_UPDATED featured={len(featured)} total={snap['count']} at={snap['updated_utc']}")


if __name__ == "__main__":
    main()
