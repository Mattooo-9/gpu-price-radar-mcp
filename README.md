# GPU Price Radar MCP (`gpu-price-radar`)

Live GPU cloud pricing (`RunPod` public GraphQL API + optional `Vast.ai` REST API) exposed as a **zero-dependency Python 3 Model Context Protocol (MCP) stdio server** — plus a live CLI table and optional Telegram price-drop alert bot.

## Tools
- **`get_cheapest_gpu`** — returns live hourly pricing, VRAM, `$/VRAM GB`, tier, and direct deploy links sorted cheapest-first.
- **`get_recommended_template`** — recommends ready-to-deploy stacks (`wan-video`, `flux`, `vllm-qwen`) with minimum VRAM and GPU guidance.

## Quick Setup (Claude Desktop / Cursor / Antigravity)
```json
{
  "mcpServers": {
    "gpu-price-radar": {
      "command": "python",
      "args": ["/path/to/gpu-affiliate-engine/mcp_server.py"]
    }
  }
}
```

## Local Test
```bash
python gpu_radar.py --live --limit 10
python -m unittest discover -s tests -v
```

> **Affiliate disclosure:** Deploy links returned by this server may include the maintainer's referral parameter (`RUNPOD_REF_CODE` / `VAST_REF_URL`) at zero extra cost to users.
