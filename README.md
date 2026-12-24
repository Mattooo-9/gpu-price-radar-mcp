# GPU Price Radar MCP (`gpu-price-radar`)

Live GPU cloud pricing (`Runpod` public GraphQL API + optional `Vast.ai` REST API) exposed as a **zero-dependency Python 3 Model Context Protocol (MCP) stdio server** — plus a live CLI table and optional Telegram price-drop alert bot.

## Glama MCP Server Listing

View this server on [Glama](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp) to:
- browse the server's tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

[![gpu-price-radar MCP server](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp)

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

Or deploy directly on Runpod: [Create / launch on Runpod](https://runpod.io?ref=qyhj6rft) *(referral link)*.

## Local Test
```bash
python gpu_radar.py --live --limit 10
python -m unittest discover -s tests -v
```

> **Affiliate disclosure:** By default, Runpod deploy links returned by this server include the maintainer's referral parameter (`ref=qyhj6rft`) at zero extra cost to users. Override or disable it anytime by setting `RUNPOD_REF_CODE` in your environment.
