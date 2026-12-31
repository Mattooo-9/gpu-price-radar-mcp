# GPU Price Radar MCP (`gpu-price-radar`)

[![tests](https://github.com/Mattooo-9/gpu-price-radar-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/Mattooo-9/gpu-price-radar-mcp/actions/workflows/ci.yml)
[![gpu-price-radar MCP server](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp)
[![Official MCP Registry](https://img.shields.io/badge/MCP_Registry-v1.0.1-blue)](https://registry.modelcontextprotocol.io/v0/servers?search=Mattooo-9)

Live GPU cloud pricing (**RunPod**, **Vast.ai**, and **ParalonCloud** — zero keys required) exposed automatically:
1. **Zero-click live comparison page & break-even calculator:** [mattooo-9.github.io/gpu-price-radar-mcp](https://mattooo-9.github.io/gpu-price-radar-mcp/)
2. **Official MCP Registry server** (`io.github.Mattooo-9/gpu-price-radar-mcp`) — zero-clone Docker image for Claude Desktop, Cursor & AI agents
3. **Self-updating public JSON feed** refreshed every 6 hours via GitHub Actions (`raw.githubusercontent.com`)

## Live GPU Prices

<!-- LIVE_PRICES_START -->
_Last auto-updated: **2026-12-31 12:35 UTC** (84 live offers via Runpod API + Vast.ai + ParalonCloud). Prices from ParalonCloud linked directly. Raw JSON feed: [`data/live_prices.json`](https://raw.githubusercontent.com/Mattooo-9/gpu-price-radar-mcp/main/data/live_prices.json) · [Compare LLM API prices](https://github.com/Mattooo-9/ai-model-price-radar-mcp)_

| Provider | GPU | VRAM | $/hr | $/VRAM GB | Tier | Deploy |
|---|---|---:|---:|---:|---|---|
| Vast.ai | RTX 3090 | 24 GB | $0.069 | $0.0029 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 4060 Ti | 16 GB | $0.069 | $0.0043 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 4070S | 12 GB | $0.096 | $0.0080 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 5060 Ti | 16 GB | $0.096 | $0.0060 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 5070 | 12 GB | $0.109 | $0.0091 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 3080 Ti | 12 GB | $0.109 | $0.0091 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | RTX 4090 | 24 GB | $0.298 | $0.0124 | community | [Deploy](https://cloud.vast.ai/create/) |
| RunPod | RTX A6000 | 48 GB | $0.330 | $0.0069 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
| Vast.ai | RTX 5090 | 32 GB | $0.402 | $0.0126 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | L40S | 45 GB | $0.521 | $0.0116 | community | [Deploy](https://cloud.vast.ai/create/) |
| Vast.ai | A100 PCIE | 40 GB | $0.602 | $0.0150 | community | [Deploy](https://cloud.vast.ai/create/) |
| RunPod | H100 PCIe | 80 GB | $1.990 | $0.0249 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
| RunPod | B200 | 180 GB | $5.980 | $0.0332 | community | [Deploy](https://runpod.io?ref=qyhj6rft) |
<!-- LIVE_PRICES_END -->

## Glama MCP Server Listing

View this server on [Glama](https://glama.ai/mcp/servers/Mattooo-9/gpu-price-radar-mcp) to:
- browse the server's tools and check its quality score
- test the server online using [MCP Inspector](https://glama.ai/mcp/inspector)

## Tools
- **`get_cheapest_gpu`** — returns live hourly pricing from RunPod, Vast.ai, and ParalonCloud (`VRAM`, `$/VRAM GB`, tier, direct deploy links) sorted cheapest-first.
- **`get_recommended_template`** — recommends ready-to-deploy stacks (`ltx-video`, `wan-video`, `flux`, `vllm-qwen`) with minimum VRAM and GPU guidance.

## Zero-Clone Setup (Recommended — Official MCP Registry / GHCR)
```json
{
  "mcpServers": {
    "gpu-price-radar": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "ghcr.io/mattooo-9/gpu-price-radar-mcp:1.0.1"]
    }
  }
}
```

Or run from local Python without Docker:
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
