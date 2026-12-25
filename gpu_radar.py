"""Live GPU cloud price fetcher & affiliate link injector (zero dependencies).

Queries:
  - RunPod public GraphQL API (https://api.runpod.io/graphql — no key required)
  - Vast.ai REST API (https://cloud.vast.ai/api/v0/bundles/ — works without key; VAST_API_KEY optional)
  - ParalonCloud public JSON API (https://paraloncloud.com/pricing-api/offers — no key required)

Run:
    python gpu_radar.py --live
"""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).parent
CACHE_FILE = BASE_DIR / "data" / "live_prices.json"
RUNPOD_GQL_URL = "https://api.runpod.io/graphql"
VAST_BUNDLES_URL = "https://cloud.vast.ai/api/v0/bundles/"
PARALON_OFFERS_URL = "https://paraloncloud.com/pricing-api/offers"
DEFAULT_RUNPOD_REF_CODE = "qyhj6rft"

RUNPOD_QUERY = (
    "{ gpuTypes { id displayName memoryInGb securePrice communityPrice "
    "lowestPrice(input: { gpuCount: 1 }) { minimumBidPrice uninterruptablePrice } } }"
)


def load_dotenv(env_path: Path | None = None) -> None:
    p = env_path or (BASE_DIR / ".env")
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def build_runpod_url(ref_code: str = "", template_id: str = "") -> str:
    ref_code = (ref_code or "").strip()
    template_id = (template_id or "").strip()
    if template_id:
        params: dict[str, str] = {"template": template_id}
        if ref_code:
            params["ref"] = ref_code
        return "https://console.runpod.io/deploy?" + urllib.parse.urlencode(params)
    if ref_code:
        return "https://runpod.io?" + urllib.parse.urlencode({"ref": ref_code})
    return "https://console.runpod.io/gpu-cloud"


def build_vast_url(ref_url: str = "") -> str:
    u = (ref_url or "").strip()
    return u if u.startswith(("http://", "https://")) else "https://cloud.vast.ai/create/"


def parse_runpod_response(payload: dict[str, Any], ref_code: str = "") -> list[dict[str, Any]]:
    gpu_types = (payload.get("data") or {}).get("gpuTypes") or []
    rows: list[dict[str, Any]] = []
    for g in gpu_types:
        vram = int(g.get("memoryInGb") or 0)
        candidates = [
            ("community", g.get("communityPrice")),
            ("secure", g.get("securePrice")),
        ]
        # Handle lowestPrice whether scalar or nested dict across schema versions.
        lp = g.get("lowestPrice")
        if isinstance(lp, (int, float)) and lp > 0:
            candidates.append(("lowest", lp))
        elif isinstance(lp, dict):
            for k in ("minimumBidPrice", "uninterruptablePrice"):
                val = lp.get(k)
                if isinstance(val, (int, float)) and val > 0:
                    candidates.append((k, val))

        valid = [(tier, float(p)) for tier, p in candidates if isinstance(p, (int, float)) and float(p) > 0]
        if not valid:
            continue
        best_tier, best_price = min(valid, key=lambda x: x[1])
        rows.append(
            {
                "provider": "RunPod",
                "gpu_id": str(g.get("id") or ""),
                "gpu_name": str(g.get("displayName") or g.get("id") or ""),
                "vram_gb": vram,
                "price_per_hr": round(best_price, 4),
                "price_per_vram_gb": round(best_price / vram, 5) if vram else None,
                "tier": best_tier,
                "secure_price": g.get("securePrice"),
                "community_price": g.get("communityPrice"),
                "verified": best_tier == "secure",
                "deploy_url": build_runpod_url(ref_code=ref_code),
            }
        )
    rows.sort(key=lambda r: r["price_per_hr"])
    return rows


def parse_vast_response(payload: dict[str, Any], ref_url: str = "") -> list[dict[str, Any]]:
    offers = payload.get("offers") or []
    best_by_gpu: dict[str, dict[str, Any]] = {}
    for o in offers:
        if not o.get("rentable", True):
            continue
        dph = o.get("dph_total")
        num_gpus = max(1, int(o.get("num_gpus") or 1))
        if not isinstance(dph, (int, float)) or dph <= 0:
            continue
        per_gpu_price = float(dph) / num_gpus
        vram_mb = float(o.get("gpu_ram") or o.get("vram") or 0)
        vram_gb = round(vram_mb / 1024) if vram_mb > 512 else round(vram_mb)
        name = str(o.get("gpu_name") or "Unknown")
        rec = {
            "provider": "Vast.ai",
            "gpu_id": str(o.get("id") or ""),
            "gpu_name": name,
            "vram_gb": vram_gb,
            "price_per_hr": round(per_gpu_price, 4),
            "price_per_vram_gb": round(per_gpu_price / vram_gb, 5) if vram_gb else None,
            "tier": "verified" if o.get("verified") else "community",
            "reliability": o.get("reliability"),
            "verified": bool(o.get("verified")),
            "deploy_url": build_vast_url(ref_url),
        }
        prev = best_by_gpu.get(name)
        if prev is None or rec["price_per_hr"] < prev["price_per_hr"]:
            best_by_gpu[name] = rec
    rows = list(best_by_gpu.values())
    rows.sort(key=lambda r: r["price_per_hr"])
    return rows


def parse_paralon_response(payload: dict[str, Any]) -> list[dict[str, Any]]:
    offers = payload.get("offers") or []
    best_by_gpu: dict[str, dict[str, Any]] = {}
    for o in offers:
        if not o.get("in_stock", False):
            continue
        if int(o.get("gpus") or 0) != 1:
            continue
        price = o.get("price_per_gpu_hour_usd")
        if not isinstance(price, (int, float)) or float(price) <= 0:
            continue
        price_hr = float(price)
        vram_gb = int(o.get("vram_gb") or 0)
        gpu_name = str(o.get("gpu") or o.get("name") or "Unknown").strip()
        offer_url = str(o.get("url") or "https://paraloncloud.com/pricing").strip()
        if not offer_url.startswith(("http://", "https://")):
            offer_url = "https://paraloncloud.com/pricing"
        is_spot = bool(o.get("spot", False))
        rec = {
            "provider": "ParalonCloud",
            "gpu_id": gpu_name,
            "gpu_name": gpu_name,
            "vram_gb": vram_gb,
            "price_per_hr": round(price_hr, 4),
            "price_per_vram_gb": round(price_hr / vram_gb, 5) if vram_gb else None,
            "tier": "spot" if is_spot else "ondemand",
            "verified": False,
            "deploy_url": offer_url,
        }
        prev = best_by_gpu.get(gpu_name)
        if prev is None or rec["price_per_hr"] < prev["price_per_hr"]:
            best_by_gpu[gpu_name] = rec
    rows = list(best_by_gpu.values())
    rows.sort(key=lambda r: r["price_per_hr"])
    return rows


def fetch_paralon_live(timeout: int = 12) -> list[dict[str, Any]]:
    req = urllib.request.Request(
        PARALON_OFFERS_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": "GPUAffiliateRadar/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return parse_paralon_response(data)


def fetch_runpod_live(ref_code: str = "", timeout: int = 12) -> list[dict[str, Any]]:
    body = json.dumps({"query": RUNPOD_QUERY}).encode("utf-8")
    req = urllib.request.Request(
        RUNPOD_GQL_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "GPUAffiliateRadar/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return parse_runpod_response(data, ref_code=ref_code)


def fetch_vast_live(api_key: str = "", ref_url: str = "", timeout: int = 12) -> list[dict[str, Any]]:
    q = json.dumps({"rentable": {"eq": True}, "num_gpus": {"eq": 1}, "reliability": {"gte": 0.95}})
    url = VAST_BUNDLES_URL + "?" + urllib.parse.urlencode({"q": q})
    headers = {
        "Accept": "application/json",
        "User-Agent": "GPUAffiliateRadar/1.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return parse_vast_response(data, ref_url=ref_url)


def refresh_prices(cache_path: Path = CACHE_FILE) -> dict[str, Any]:
    load_dotenv()
    runpod_ref = os.environ.get("RUNPOD_REF_CODE", "").strip() or DEFAULT_RUNPOD_REF_CODE
    vast_key = os.environ.get("VAST_API_KEY", "").strip()
    vast_ref = os.environ.get("VAST_REF_URL", "").strip()

    errors: list[str] = []
    offers: list[dict[str, Any]] = []
    try:
        offers.extend(fetch_runpod_live(ref_code=runpod_ref))
    except Exception as exc:
        errors.append(f"RunPod: {exc}")

    try:
        offers.extend(fetch_vast_live(api_key=vast_key, ref_url=vast_ref))
    except Exception as exc:
        errors.append(f"Vast.ai: {exc}")

    try:
        offers.extend(fetch_paralon_live())
    except Exception as exc:
        errors.append(f"ParalonCloud: {exc}")

    offers.sort(key=lambda r: r["price_per_hr"])
    snapshot = {
        "updated_at": int(time.time()),
        "updated_utc": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
        "count": len(offers),
        "errors": errors,
        "offers": offers,
    }
    if offers:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    return snapshot


def load_cached_or_refresh(max_age_sec: int = 900, cache_path: Path = CACHE_FILE) -> dict[str, Any]:
    if cache_path.exists():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if int(time.time()) - int(data.get("updated_at", 0)) <= max_age_sec and data.get("offers"):
                return data
        except Exception:
            pass
    return refresh_prices(cache_path=cache_path)


def filter_offers(
    offers: list[dict[str, Any]],
    gpu_query: str = "",
    min_vram_gb: int = 0,
    max_price_per_hr: float | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    q = (gpu_query or "").strip().lower()
    out: list[dict[str, Any]] = []
    for o in offers:
        if q and q not in o["gpu_name"].lower() and q not in o["gpu_id"].lower():
            continue
        if int(o.get("vram_gb") or 0) < int(min_vram_gb or 0):
            continue
        if max_price_per_hr is not None and float(o["price_per_hr"]) > float(max_price_per_hr):
            continue
        out.append(o)
        if len(out) >= max(1, min(int(limit), 50)):
            break
    return out


def format_markdown_table(offers: list[dict[str, Any]]) -> str:
    if not offers:
        return "No matching live GPU offers found."
    lines = [
        "| Provider | GPU | VRAM | $/hr | $/VRAM GB | Tier | Deploy |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for o in offers:
        vram_p = f"${o['price_per_vram_gb']:.4f}" if o.get("price_per_vram_gb") is not None else "-"
        lines.append(
            f"| {o['provider']} | {o['gpu_name']} | {o['vram_gb']} GB | "
            f"${o['price_per_hr']:.3f} | {vram_p} | {o['tier']} | [Deploy]({o['deploy_url']}) |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Live RunPod, Vast.ai & ParalonCloud GPU price radar")
    parser.add_argument("--live", action="store_true", help="Force live API fetch now")
    parser.add_argument("--query", default="", help="Filter GPU name (e.g., H100, 4090, A100)")
    parser.add_argument("--min-vram", type=int, default=0)
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    snap = refresh_prices() if args.live else load_cached_or_refresh()
    filtered = filter_offers(snap["offers"], gpu_query=args.query, min_vram_gb=args.min_vram, limit=args.limit)
    print(f"Updated: {snap['updated_utc']} | Total offers: {snap['count']} | Errors: {snap['errors']}")
    print()
    print(format_markdown_table(filtered))


if __name__ == "__main__":
    main()
