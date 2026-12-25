"""Zero-dependency MCP stdio server exposing live GPU pricing & RunPod templates.

Lets AI coding agents (Claude Desktop, Cursor, Antigravity, etc.) query live GPU
prices and get ready affiliate deploy URLs with zero website clicks needed.

MCP config snippet:
{
  "mcpServers": {
    "gpu-price-radar": {
      "command": "python",
      "args": ["C:/.../gpu-affiliate-engine/mcp_server.py"]
    }
  }
}
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

from gpu_radar import (
    DEFAULT_RUNPOD_REF_CODE,
    build_runpod_url,
    filter_offers,
    format_markdown_table,
    load_cached_or_refresh,
    load_dotenv,
)

SERVER_INFO = {"name": "gpu-price-radar", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"

TEMPLATES = {
    "ltx-video": {
        "title": "ComfyUI + LTX-2.5 Video/Audio Stack",
        "min_vram_gb": 24,
        "recommended_gpus": "RTX 4090 / RTX 5090 / A6000 (quantized) or L40S / A100 / H100",
        "env_var": "RUNPOD_TEMPLATE_WAN",
        "notes": "Pre-wired ComfyUI + uv fast boot + persistent /workspace volume for LTX-2.5 audio-video workflows.",
    },
    "wan-video": {
        "title": "ComfyUI + Wan 2.2/2.6 Video Stack",
        "min_vram_gb": 24,
        "recommended_gpus": "RTX 4090 / RTX 5090 / A6000 (fp8) or H100/A100 80GB (native)",
        "env_var": "RUNPOD_TEMPLATE_WAN",
        "notes": "Pre-wired ComfyUI + uv fast boot + persistent /workspace volume + optional HF model pull.",
    },
    "flux": {
        "title": "ComfyUI + FLUX.1 (Dev / Schnell / Kontext)",
        "min_vram_gb": 24,
        "recommended_gpus": "RTX 4090 / RTX 5090 / L40S / A6000",
        "env_var": "RUNPOD_TEMPLATE_FLUX",
        "notes": "Optimized ComfyUI startup with uv, persistent network volume, zero bloat image.",
    },
    "vllm-qwen": {
        "title": "vLLM + Qwen OpenAI-Compatible API",
        "min_vram_gb": 24,
        "recommended_gpus": "RTX 4090 / L40S / A100 80GB / H100",
        "env_var": "RUNPOD_TEMPLATE_VLLM",
        "notes": "High-throughput PagedAttention inference with OpenAI-compatible /v1 endpoint.",
    },
}

TOOLS = [
    {
        "name": "get_cheapest_gpu",
        "description": "Return live RunPod, Vast.ai, and ParalonCloud GPU hourly prices sorted cheapest-first with direct deploy links.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "gpu_query": {"type": "string", "description": "Optional GPU filter (e.g., 'H100', '4090', 'A100', 'L40S')."},
                "min_vram_gb": {"type": "integer", "description": "Minimum VRAM in GB (e.g., 24, 48, 80)."},
                "max_price_per_hr": {"type": "number", "description": "Maximum hourly USD price."},
                "limit": {"type": "integer", "description": "Maximum rows to return (default 8)."},
            },
        },
    },
    {
        "name": "get_recommended_template",
        "description": "Return a ready-to-deploy December 2026 RunPod template recommendation for ComfyUI LTX-2.5/Wan video, FLUX.1, or vLLM Qwen.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "workload": {
                    "type": "string",
                    "enum": ["ltx-video", "wan-video", "flux", "vllm-qwen"],
                    "description": "Target AI workload.",
                }
            },
            "required": ["workload"],
        },
    },
]


def handle_tool_call(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    load_dotenv()
    args = arguments or {}
    if name == "get_cheapest_gpu":
        snap = load_cached_or_refresh()
        rows = filter_offers(
            snap["offers"],
            gpu_query=str(args.get("gpu_query", "")),
            min_vram_gb=int(args.get("min_vram_gb") or 0),
            max_price_per_hr=float(args["max_price_per_hr"]) if args.get("max_price_per_hr") is not None else None,
            limit=int(args.get("limit") or 8),
        )
        has_paralon = any(o.get("provider") == "ParalonCloud" for o in rows)
        text = (
            f"Live GPU pricing (updated {snap['updated_utc']}):\n\n"
            + format_markdown_table(rows)
            + ("\n\nPrices from ParalonCloud (linked directly to each offer URL)." if has_paralon else "")
            + ("\n\nNotes: " + "; ".join(snap["errors"]) if snap.get("errors") else "")
            + "\n\n_(Affiliate disclosure: deploy links may include a referral parameter supporting this feed.)_"
        )
        return {"content": [{"type": "text", "text": text}], "isError": False}

    if name == "get_recommended_template":
        key = str(args.get("workload", "")).strip()
        tpl = TEMPLATES.get(key)
        if not tpl:
            return {"content": [{"type": "text", "text": f"Unknown workload: {key}"}], "isError": True}
        ref = os.environ.get("RUNPOD_REF_CODE", "").strip() or DEFAULT_RUNPOD_REF_CODE
        tpl_id = os.environ.get(tpl["env_var"], "").strip()
        url = build_runpod_url(ref_code=ref, template_id=tpl_id)
        text = (
            f"### {tpl['title']}\n"
            f"- **Min VRAM:** {tpl['min_vram_gb']} GB\n"
            f"- **Recommended GPUs:** {tpl['recommended_gpus']}\n"
            f"- **Stack:** {tpl['notes']}\n"
            f"- **Deploy:** {url}\n\n"
            "_(Affiliate disclosure: deploy link may include a referral parameter.)_"
        )
        return {"content": [{"type": "text", "text": text}], "isError": False}

    return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True}


def handle_rpc(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        res = handle_tool_call(str(params.get("name", "")), params.get("arguments"))
        return {"jsonrpc": "2.0", "id": msg_id, "result": res}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if msg_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_rpc(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
