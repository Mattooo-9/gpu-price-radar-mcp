"""Update README.md, live JSON snapshot, docs/index.html, SEO landing pages & sitemap.xml."""

from __future__ import annotations

import html
import json
import pathlib
import urllib.request
from gpu_radar import filter_offers, format_markdown_table, refresh_prices

ROOT = pathlib.Path(__file__).parent
README = ROOT / "README.md"
DOCS_DIR = ROOT / "docs"
DOCS_INDEX = DOCS_DIR / "index.html"
SITEMAP = DOCS_DIR / "sitemap.xml"
BASE_URL = "https://mattooo-9.github.io/gpu-price-radar-mcp"
MODEL_FEED_URL = "https://raw.githubusercontent.com/Mattooo-9/ai-model-price-radar-mcp/main/data/live_models.json"
RUNPOD_REF_URL = "https://runpod.io?ref=qyhj6rft"

START = "<!-- LIVE_PRICES_START -->"
END = "<!-- LIVE_PRICES_END -->"
HTML_START = "<!-- STATIC_GPU_ROWS_START -->"
HTML_END = "<!-- STATIC_GPU_ROWS_END -->"

SEO_GPU_PAGES = [
    ("rtx-4090.html", "4090", "Cheapest RTX 4090 Cloud Price (24 GB VRAM)", "Live RTX 4090 hourly rental prices across RunPod, Vast.ai, and ParalonCloud for FLUX, ComfyUI, Wan 2.2, and LTX-2.5."),
    ("rtx-5090.html", "5090", "Cheapest RTX 5090 Cloud Price (32 GB VRAM)", "Live RTX 5090 hourly cloud pricing across RunPod, Vast.ai, and ParalonCloud for video AI, LTX-2.5, and local LLM inference."),
    ("a100.html", "A100", "Cheapest A100 Cloud Price (40/80 GB VRAM)", "Live NVIDIA A100 PCIe/SXM hourly cloud prices across RunPod, Vast.ai, and ParalonCloud for training and vLLM serving."),
    ("h100.html", "H100", "Cheapest H100 Cloud Price (80 GB VRAM)", "Live NVIDIA H100 hourly rental pricing across RunPod, Vast.ai, and ParalonCloud for large LLM inference and fine-tuning."),
    ("h200.html", "H200", "Cheapest H200 Cloud Price (141 GB VRAM)", "Live NVIDIA H200 NVL/SXM cloud hourly prices across RunPod, Vast.ai, and ParalonCloud for high-context open-weight models."),
]

PAGE_STYLE = """
:root{--bg:#0b0e14;--surface:#121722;--surface-2:#182030;--border:#253047;--text:#e8edf5;--muted:#93a1b8;--accent:#5eead4;--accent-2:#60a5fa}
*{box-sizing:border-box}body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:radial-gradient(circle at top right,#162238,var(--bg) 55%);color:var(--text);line-height:1.5}
a{color:var(--accent-2);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1040px;margin:0 auto;padding:28px 18px 56px}
.nav{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 20px}
.pill{display:inline-block;padding:5px 10px;border-radius:999px;background:var(--surface-2);border:1px solid var(--border);font-size:.82rem;color:var(--muted)}
.card{background:rgba(18,23,34,.92);border:1px solid var(--border);border-radius:14px;padding:18px;margin-bottom:18px}
.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.9rem}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid rgba(37,48,71,.7);white-space:nowrap}
th{color:var(--muted);font-size:.8rem;text-transform:uppercase}.num{text-align:right;font-variant-numeric:tabular-nums}
.btn{background:linear-gradient(135deg,#0d9488,#2563eb);color:#fff;font-weight:600;padding:6px 12px;border-radius:7px;font-size:.84rem;display:inline-block}
.sub{color:var(--muted);font-size:.9rem}h1{margin:0 0 6px;font-size:clamp(1.45rem,3vw,2rem)}
"""


def _nav_html(active: str) -> str:
    items = [
        ("./", "All GPUs"),
        ("rtx-4090.html", "RTX 4090"),
        ("rtx-5090.html", "RTX 5090"),
        ("a100.html", "A100"),
        ("h100.html", "H100"),
        ("h200.html", "H200"),
        ("comfyui-ltx-cloud.html", "ComfyUI / LTX-2.5"),
        ("self-host-vs-api.html", "Self-Host vs API"),
        ("free-llm-api.html", "Free LLM API ($0)"),
    ]
    links = []
    for href, label in items:
        style = ' style="color:#5eead4;font-weight:600"' if href == active else ""
        links.append(f'<a class="pill" href="{href}"{style}>{label}</a>')
    return '<nav class="nav" aria-label="Price radar pages">' + "".join(links) + "</nav>"


def _gpu_rows_html(offers: list[dict]) -> str:
    rows = []
    for o in offers:
        vp = f"${o['price_per_vram_gb']:.4f}" if o.get("price_per_vram_gb") is not None else "-"
        rows.append(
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
    return "\n".join(rows) if rows else '            <tr><td colspan="7">No matching live offers right now.</td></tr>'


def _page_shell(slug: str, title: str, desc: str, body: str, updated_utc: str) -> str:
    canon = f"{BASE_URL}/{slug}" if slug else f"{BASE_URL}/"
    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title,
        "description": desc,
        "url": canon,
        "dateModified": updated_utc,
    })
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)} — Live Cloud GPU & AI Price Radar</title>
  <meta name="description" content="{html.escape(desc, quote=True)}" />
  <link rel="canonical" href="{canon}" />
  <meta property="og:title" content="{html.escape(title, quote=True)}" />
  <meta property="og:description" content="{html.escape(desc, quote=True)}" />
  <meta property="og:url" content="{canon}" />
  <script type="application/ld+json">{ld}</script>
  <style>{PAGE_STYLE}</style>
</head>
<body>
  <div class="wrap">
    <h1>{html.escape(title)}</h1>
    <p class="sub">{html.escape(desc)} · Updated <strong>{html.escape(updated_utc)}</strong></p>
    {_nav_html(slug)}
    {body}
    <p class="sub" style="font-size:.8rem">
      Auto-updated every 6 hours via GitHub Actions. Prices from <a href="https://paraloncloud.com/pricing" target="_blank" rel="noopener">ParalonCloud</a> link directly to each offer.
      Affiliate disclosure: RunPod links include referral code <code>qyhj6rft</code> at zero extra cost.
      · <a href="https://github.com/Mattooo-9/gpu-price-radar-mcp">GitHub</a> · <a href="https://registry.modelcontextprotocol.io/v0/servers?search=Mattooo-9">Official MCP Registry</a>
    </p>
  </div>
</body>
</html>
"""


def _fetch_models_safe() -> dict | None:
    try:
        req = urllib.request.Request(MODEL_FEED_URL, headers={"User-Agent": "GPUAffiliateRadar/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"Skipping free-llm-api page refresh (model feed unavailable): {exc}")
        return None


def _write_seo_pages(snap: dict) -> list[str]:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    generated = [f"{BASE_URL}/"]
    updated_utc = snap["updated_utc"]

    for slug, needle, title, desc in SEO_GPU_PAGES:
        matches = filter_offers(snap["offers"], gpu_query=needle, limit=25)
        low_note = ""
        if matches:
            cheapest = matches[0]
            low_note = (
                f'<p class="sub">Lowest live hourly rate: <strong>${float(cheapest["price_per_hr"]):.3f}/hr</strong> '
                f'({html.escape(cheapest["provider"])} {html.escape(cheapest["gpu_name"])}, {int(cheapest.get("vram_gb") or 0)} GB VRAM). '
                f'Monthly 24/7 estimate: ~${float(cheapest["price_per_hr"]) * 730:,.0f}/mo.</p>'
            )
        body = (
            f'<section class="card">{low_note}'
            '<div class="table-wrap"><table><thead><tr>'
            '<th>Provider</th><th>GPU</th><th class="num">VRAM</th><th class="num">$/hr</th>'
            '<th class="num">$/VRAM GB</th><th>Tier</th><th>Deploy</th>'
            f'</tr></thead><tbody>\n{_gpu_rows_html(matches)}\n</tbody></table></div>'
            f'<p class="sub" style="margin-top:12px">Use inside Claude/Cursor via Official MCP Registry: '
            f'<code>docker run -i --rm ghcr.io/mattooo-9/gpu-price-radar-mcp:1.0.1</code></p>'
            '</section>'
        )
        (DOCS_DIR / slug).write_text(_page_shell(slug, title, desc, body, updated_utc), encoding="utf-8")
        generated.append(f"{BASE_URL}/{slug}")

    # Workflow-intent landing page: ComfyUI / LTX-2.5 / Wan 2.2 / FLUX.1 (>= 24 GB VRAM)
    v24 = filter_offers(snap["offers"], min_vram_gb=24, limit=20)
    comfy_body = (
        '<section class="card">'
        '<h2>VRAM Guide (Dec 2026 Open-Weights Video & Image)</h2>'
        '<ul class="sub">'
        '<li><strong>24 GB (RTX 4090 / RTX 3090):</strong> FLUX.1 fp8, Wan 2.2 fp8, LTX-2.5 quantized.</li>'
        '<li><strong>32 GB (RTX 5090):</strong> Faster Blackwell inference for LTX-2.5 & high-res FLUX workflows.</li>'
        '<li><strong>48–80+ GB (A6000 / L40S / A100 / H100):</strong> Native full-precision video batches & fast multi-LoRA pipelines.</li>'
        '</ul>'
        '<p class="sub">Pre-built RunPod container image (auto-built via GitHub Actions, persistent <code>/workspace</code>, official <code>Comfy-Org/ComfyUI-Manager</code>): '
        '<code>ghcr.io/mattooo-9/comfyui-fastboot:latest</code></p>'
        '<div class="table-wrap"><table><thead><tr>'
        '<th>Provider</th><th>GPU</th><th class="num">VRAM</th><th class="num">$/hr</th>'
        '<th class="num">$/VRAM GB</th><th>Tier</th><th>Deploy</th>'
        f'</tr></thead><tbody>\n{_gpu_rows_html(v24)}\n</tbody></table></div>'
        '</section>'
    )
    (DOCS_DIR / "comfyui-ltx-cloud.html").write_text(
        _page_shell(
            "comfyui-ltx-cloud.html",
            "Best Cloud GPUs for ComfyUI, LTX-2.5, Wan 2.2 & FLUX.1",
            "Live 24+ GB VRAM cloud GPU prices (RTX 4090, RTX 5090, A6000, L40S, A100, H100) for ComfyUI video and image generation.",
            comfy_body,
            updated_utc,
        ),
        encoding="utf-8",
    )
    generated.append(f"{BASE_URL}/comfyui-ltx-cloud.html")

    model_snap = _fetch_models_safe()
    if model_snap and model_snap.get("models"):
        free_rows = sorted(
            [m for m in model_snap["models"] if m.get("is_free")],
            key=lambda r: (-(r.get("context_length") or 0), r.get("id", "")),
        )
        cheap_ow = [
            m for m in model_snap["models"]
            if not m.get("is_free") and m.get("is_open_weight") and (m.get("context_length") or 0) >= 32000
            and not str(m.get("id", "")).endswith((":batch", ":tee"))
        ][:20]

        # Break-even table vs cheapest live RunPod 24 GB GPU
        rp24 = [o for o in snap["offers"] if o.get("provider") == "RunPod" and int(o.get("vram_gb") or 0) >= 24]
        ref_gpu = min(rp24, key=lambda x: float(x["price_per_hr"])) if rp24 else (v24[0] if v24 else None)
        gpu_hr = float(ref_gpu["price_per_hr"]) if ref_gpu else 0.34
        gpu_label = f"{ref_gpu['provider']} {ref_gpu['gpu_name']} (${gpu_hr:.3f}/hr)" if ref_gpu else f"24 GB GPU (${gpu_hr:.2f}/hr)"
        gpu_monthly = gpu_hr * 730

        flagships = [
            m for m in model_snap["models"]
            if not m.get("is_free") and m.get("is_open_weight")
            and not str(m.get("id", "")).endswith((":batch", ":tee"))
            and float(m.get("blended_per_1m_usd") or 0) > 0
        ]
        # Pick representative mix: top 10 most popular/higher-cost open-weight + 10 mid-tier
        flagships.sort(key=lambda x: -float(x["blended_per_1m_usd"]))
        be_models = flagships[:18]
        be_html = "\n".join(
            f'<tr><td><code>{html.escape(str(m["id"]))}</code></td>'
            f'<td class="num">${float(m["blended_per_1m_usd"]):.4f}</td>'
            f'<td class="num">${gpu_monthly:,.0f}/mo</td>'
            f'<td class="num"><strong>{gpu_monthly / float(m["blended_per_1m_usd"]):,.0f}M</strong> tok/mo</td></tr>'
            for m in be_models
        )
        be_body = (
            f'<section class="card">'
            f'<p class="sub">Reference dedicated 24/7 GPU: <strong>{html.escape(gpu_label)}</strong> &rarr; ~<strong>${gpu_monthly:,.0f}/mo</strong> (730 hrs). '
            f'Above the break-even volume below, dedicated GPU hosting costs less than pay-per-token API (assuming hardware fits the model weights/quant).</p>'
            '<div class="table-wrap"><table><thead><tr>'
            '<th>Open-Weight Model</th><th class="num">Blended $/1M</th><th class="num">24/7 GPU Est.</th><th class="num">Break-Even Volume</th>'
            f'</tr></thead><tbody>\n{be_html}\n</tbody></table></div>'
            f'<p class="sub" style="margin-top:12px">Note: large 500B+ MoE models require multi-GPU / 80–141 GB VRAM nodes (<a href="h100.html">H100</a> / <a href="h200.html">H200</a>), not a single 24 GB card. '
            f'<a class="btn" href="{RUNPOD_REF_URL}" target="_blank" rel="noopener">Launch GPU on RunPod</a></p>'
            '</section>'
        )
        (DOCS_DIR / "self-host-vs-api.html").write_text(
            _page_shell(
                "self-host-vs-api.html",
                "Self-Host Open-Weight LLMs vs OpenRouter API Break-Even",
                "Live token-volume break-even calculator table comparing OpenRouter blended API costs against 24/7 dedicated cloud GPU rental.",
                be_body,
                str(model_snap.get("updated_utc") or updated_utc),
            ),
            encoding="utf-8",
        )
        generated.append(f"{BASE_URL}/self-host-vs-api.html")

        free_html = "\n".join(
            f'<tr><td><code>{html.escape(str(m["id"]))}</code></td>'
            f'<td class="num">{int(m.get("context_length") or 0):,}</td>'
            f'<td>{"Yes" if m.get("is_open_weight") else "No"}</td></tr>'
            for m in free_rows
        )
        paid_html = "\n".join(
            f'<tr><td><code>{html.escape(str(m["id"]))}</code></td>'
            f'<td class="num">{int(m.get("context_length") or 0):,}</td>'
            f'<td class="num">${float(m["input_per_1m_usd"]):.4f}</td>'
            f'<td class="num">${float(m["output_per_1m_usd"]):.4f}</td></tr>'
            for m in cheap_ow
        )
        body = (
            f'<section class="card"><h2>Free OpenRouter Models ({len(free_rows)} live at $0 / 1M tokens)</h2>'
            '<div class="table-wrap"><table><thead><tr><th>Model ID</th><th class="num">Context</th><th>Open-Weight</th></tr></thead>'
            f'<tbody>\n{free_html}\n</tbody></table></div></section>'
            '<section class="card"><h2>Cheapest Open-Weight Paid API Models (&ge; 32k context)</h2>'
            '<div class="table-wrap"><table><thead><tr><th>Model ID</th><th class="num">Context</th><th class="num">Input $/1M</th><th class="num">Output $/1M</th></tr></thead>'
            f'<tbody>\n{paid_html}\n</tbody></table></div>'
            f'<p class="sub" style="margin-top:12px">High token volume? Compare self-hosting on a dedicated GPU: '
            f'<a class="btn" href="{RUNPOD_REF_URL}" target="_blank" rel="noopener">Launch on RunPod</a> '
            f'· <a href="rtx-4090.html">RTX 4090 prices</a></p></section>'
        )
        (DOCS_DIR / "free-llm-api.html").write_text(
            _page_shell(
                "free-llm-api.html",
                "Free LLM API Models ($0 / 1M Tokens) — OpenRouter Live List",
                "Auto-updated list of currently free $0 OpenRouter LLM API models and cheapest open-weight paid models for developers.",
                body,
                str(model_snap.get("updated_utc") or updated_utc),
            ),
            encoding="utf-8",
        )
        generated.append(f"{BASE_URL}/free-llm-api.html")
    elif (DOCS_DIR / "free-llm-api.html").exists():
        generated.append(f"{BASE_URL}/free-llm-api.html")
        if (DOCS_DIR / "self-host-vs-api.html").exists():
            generated.append(f"{BASE_URL}/self-host-vs-api.html")

    return generated


def select_featured(offers: list[dict]) -> list[dict]:
    """Pick cheapest overall offers plus key flagship GPUs (4090/5090/A100/H100/B200) without duplicates."""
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
            pre_h, rest_h = html_text.split(HTML_START, 1)
            _, post_h = rest_h.split(HTML_END, 1)
            html_updated = f"{pre_h}{HTML_START}\n{_gpu_rows_html(featured)}\n            {HTML_END}{post_h}"
            import re
            html_updated = re.sub(
                r'(<strong id="gpu-count">)[^<]*(</strong>)',
                rf'\g<1>{snap["count"]}\g<2>',
                html_updated,
            )
            html_updated = re.sub(
                r'(<strong id="updated-at">)[^<]*(</strong>)',
                rf'\g<1>{html.escape(snap["updated_utc"])}\g<2>',
                html_updated,
            )
            DOCS_INDEX.write_text(html_updated, encoding="utf-8")

    # Write llms.txt for AI search crawlers (ChatGPT / Perplexity / Claude)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    top_lines = [
        f"- {o['provider']} {o['gpu_name']} ({o.get('vram_gb', 0)} GB VRAM): ${float(o['price_per_hr']):.3f}/hr ({o['tier']}) -> {o['deploy_url']}"
        for o in featured[:10]
    ]
    (DOCS_DIR / "llms.txt").write_text(
        "# Live Cloud GPU & AI Model Price Radar\n\n"
        f"> Auto-updated live hourly cloud GPU prices (RunPod, Vast.ai, ParalonCloud) and OpenRouter LLM API pricing.\n"
        f"> Last updated: {snap['updated_utc']} ({snap['count']} live offers)\n\n"
        "## Live Lowest GPU Offers\n" + "\n".join(top_lines) + "\n\n"
        "## Pages\n"
        f"- All GPUs & Break-Even Calculator: {BASE_URL}/\n"
        f"- RTX 4090: {BASE_URL}/rtx-4090.html\n"
        f"- RTX 5090: {BASE_URL}/rtx-5090.html\n"
        f"- A100: {BASE_URL}/a100.html\n"
        f"- H100: {BASE_URL}/h100.html\n"
        f"- H200: {BASE_URL}/h200.html\n"
        f"- ComfyUI / LTX-2.5 / Wan 2.2 / FLUX.1: {BASE_URL}/comfyui-ltx-cloud.html\n"
        f"- Self-Host vs API Break-Even: {BASE_URL}/self-host-vs-api.html\n"
        f"- Free OpenRouter LLM API ($0): {BASE_URL}/free-llm-api.html\n\n"
        "## Machine-Readable Feeds & MCP\n"
        "- GPU JSON feed: https://raw.githubusercontent.com/Mattooo-9/gpu-price-radar-mcp/main/data/live_prices.json\n"
        "- AI Models JSON feed: https://raw.githubusercontent.com/Mattooo-9/ai-model-price-radar-mcp/main/data/live_models.json\n"
        "- Official MCP Registry: https://registry.modelcontextprotocol.io/v0/servers?search=Mattooo-9\n",
        encoding="utf-8",
    )

    urls = _write_seo_pages(snap)
    iso_date = snap["updated_utc"].split(" ")[0]
    url_entries = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{iso_date}</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>{'1.0' if u.endswith('/') else '0.8'}</priority>\n  </url>"
        for u in urls
    )
    SITEMAP.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{url_entries}\n"
        "</urlset>\n",
        encoding="utf-8",
    )

    print(f"README_UPDATED featured={len(featured)} total={snap['count']} pages={len(urls)} at={snap['updated_utc']}")


if __name__ == "__main__":
    main()
