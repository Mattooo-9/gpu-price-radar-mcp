# GPU Price Radar MCP (`gpu-price-radar`)

[![tests](https://github.com/Mattooo-9/gpu-price-radar-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/Mattooo-9/gpu-price-radar-mcp/actions/workflows/ci.yml)
[![gpu-price-radar MCP server](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp)

Live GPU cloud pricing (`Runpod` public GraphQL API + optional `Vast.ai` REST API) exposed as:
1. A **zero-dependency Python 3 Model Context Protocol (MCP) stdio server**
2. A **self-updating public JSON feed** refreshed every 6 hours via GitHub Actions (`raw.githubusercontent.com`)
3. A **live CLI table & optional Telegram price-drop alert bot**

## Live GPU Prices

<!-- LIVE_PRICES_START -->
_Last auto-updated: **2026-12-25 22:06 UTC** (82 live offers via Runpod API + Vast.ai + ParalonCloud). Prices from ParalonCloud linked directly. Raw JSON feed: [`data/live_prices.json`](https://raw.githubusercontent.com/Mattooo-9/gpu-price-radar-mcp/main/data/live_prices.json) · [Compare LLM API prices](https://github.com/Mattooo-9/ai-model-price-radar-mcp)_

| Provider | GPU | VRAM | $/hr | $/VRAM GB | Tier | Deploy |
|---|---|---:|---:|---:|---|---|
| Vast.ai | RTX 3090 | 24 GB | $0.069 | $0.0029 | community | [Deploy](https://cloud.vast.ai/create/) |
| ParalonCloud | RTX 3060 Ti | 8 GB | $0.080 | $0.0100 | spot | [Deploy](https://paraloncloud.com/rent/browse?gpu=RTX+3060+Ti&gpus=1&kind=spot) |
| Vast.ai | RTX 4070 | 12 GB | $0.083 | $0.0069 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 5060 Ti | 16 GB | $0.096 | $0.0060 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 3080 Ti | 12 GB | $0.116 | $0.0096 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 5070 | 12 GB | $0.123 | $0.0103 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | A100 PCIE | 40 GB | $0.268 | $0.0067 | community | [Deploy](https://cloud.vast.ai/create/) |
| RunPod | RTX A6000 | 48 GB | $0.330 | $0.0069 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
| RunPod | RTX 4090 | 24 GB | $0.340 | $0.0142 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
| Vast.ai | RTX 5090 | 32 GB | $0.448 | $0.0140 | community | [Deploy](https://cloud.vast.ai/create/) |
| RunPod | L40S | 48 GB | $0.790 | $0.0165 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
| RunPod | H100 PCIe | 80 GB | $1.990 | $0.0249 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
| RunPod | B200 | 180 GB | $5.980 | $0.0332 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
<!-- LIVE_PRICES_END -->

## Glama MCP Server Listing

View this server on [Glama](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp) to:
- browse the server's tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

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

> **Affiliate disclosure:** By default, Runpod deploy links returned by this server and README table include the maintainer's referral parameter (`ref=qyhj6rft`) at zero extra cost to users. Override or disable it anytime by setting `RUNPOD_REF_CODE` in your environment.
