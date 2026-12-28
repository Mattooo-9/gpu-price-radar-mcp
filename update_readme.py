"""Update README.md live GPU price table and data/live_prices.json (used by GitHub Actions)."""

from __future__ import annotations

import html
import pathlib
from gpu_radar import filter_offers, format_markdown_table, refresh_prices

ROOT = pathlib.Path(__file__).parent
README = ROOT / "README.md"
DOCS_INDEX = ROOT / "docs" / "index.html"
SITEMAP = ROOT / "docs" / "sitemap.xml"
START = "<!-- LIVE_PRICES_START -->"
END = "<!-- LIVE_PRICES_END -->"
HTML_START = "<!-- STATIC_GPU_ROWS_START -->"
HTML_END = "<!-- STATIC_GPU_ROWS_END -->"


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

    if DOCS_INDEX.exists():
        html_text = DOCS_INDEX.read_text(encoding="utf-8")
        if HTML_START in html_text and HTML_END in html_text:
            rows_html = []
            for o in featured:
                vp = f"${o['price_per_vram_gb']:.4f}" if o.get("price_per_vram_gb") is not None else "-"
                rows_html.append(
                    "            <tr>"
                    f"<td>{html.escape(str(o.get('provider', '')))}</td>"
                    f"<td><strong>{html.escape(str(o.get('gpu_name', '')))}</strong></td>"
                    f'<td class="num">{int(o.get("vram_gb") or 0)} GB</td>'
                    f'<td class="num">${float(o["price_per_hr"]):.3f}</td>'
                    f'<td class="num">{vp}</td>'
                    f"<td>{html.escape(str(o.get('tier', '')))}</td>"
                    f'<td><a class="btn" href="{html.escape(str(o.get("deploy_url", "#")), quote=True)}" target="_blank" rel="noopener">Deploy</a></td>'
                    "</tr>"
                )
            pre_h, rest_h = html_text.split(HTML_START, 1)
            _, post_h = rest_h.split(HTML_END, 1)
            html_updated = f"{pre_h}{HTML_START}\n" + "\n".join(rows_html) + f"\n            {HTML_END}{post_h}"
            DOCS_INDEX.write_text(html_updated, encoding="utf-8")

    if SITEMAP.exists():
        iso_date = snap["updated_utc"].split(" ")[0]
        sm_text = SITEMAP.read_text(encoding="utf-8")
        if "<lastmod>" in sm_text and "</lastmod>" in sm_text:
            p1, r1 = sm_text.split("<lastmod>", 1)
            _, p2 = r1.split("</lastmod>", 1)
            SITEMAP.write_text(f"{p1}<lastmod>{iso_date}</lastmod>{p2}", encoding="utf-8")

    print(f"README_UPDATED featured={len(featured)} total={snap['count']} at={snap['updated_utc']}")


if __name__ == "__main__":
    main()
