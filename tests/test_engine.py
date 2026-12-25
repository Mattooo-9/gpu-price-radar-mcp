"""Unit tests for gpu-affiliate-engine (radar parsers, MCP JSON-RPC, alert deals)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from alert_bot import find_deals, format_alert_message  # noqa: E402
from gpu_radar import (  # noqa: E402
    build_runpod_url,
    filter_offers,
    parse_paralon_response,
    parse_runpod_response,
    parse_vast_response,
)
from mcp_server import handle_rpc  # noqa: E402


class TestGpuAffiliateEngine(unittest.TestCase):
    def test_runpod_and_vast_parsers(self) -> None:
        rp_fixture = {
            "data": {
                "gpuTypes": [
                    {
                        "id": "NVIDIA GeForce RTX 4090",
                        "displayName": "RTX 4090",
                        "memoryInGb": 24,
                        "securePrice": 0.69,
                        "communityPrice": 0.34,
                        "lowestPrice": 0.34,
                    },
                    {
                        "id": "NVIDIA H100 80GB HBM3",
                        "displayName": "H100 SXM",
                        "memoryInGb": 80,
                        "securePrice": 2.99,
                        "communityPrice": 1.99,
                        "lowestPrice": {"minimumBidPrice": 1.85, "uninterruptablePrice": 1.99},
                    },
                ]
            }
        }
        rows = parse_runpod_response(rp_fixture, ref_code="myref123")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["gpu_name"], "RTX 4090")
        self.assertEqual(rows[0]["price_per_hr"], 0.34)
        self.assertIn("ref=myref123", rows[0]["deploy_url"])
        self.assertEqual(rows[1]["price_per_hr"], 1.85)

        vast_fixture = {
            "offers": [
                {"id": 101, "gpu_name": "RTX_4090", "num_gpus": 1, "dph_total": 0.39, "gpu_ram": 24576, "rentable": True, "verified": True, "reliability": 0.99},
                {"id": 102, "gpu_name": "RTX_4090", "num_gpus": 1, "dph_total": 0.29, "gpu_ram": 24576, "rentable": True, "verified": False, "reliability": 0.97},
                {"id": 103, "gpu_name": "A100_SXM4", "num_gpus": 2, "dph_total": 2.20, "gpu_ram": 81920, "rentable": True, "verified": True, "reliability": 0.99},
            ]
        }
        vrows = parse_vast_response(vast_fixture, ref_url="https://cloud.vast.ai/?ref_id=999")
        self.assertEqual(len(vrows), 2)
        self.assertEqual(vrows[0]["price_per_hr"], 0.29)
        self.assertEqual(vrows[0]["deploy_url"], "https://cloud.vast.ai/?ref_id=999")
        self.assertEqual(vrows[1]["price_per_hr"], 1.1)

        paralon_fixture = {
            "offers": [
                {"gpu": "RTX 4090", "gpus": 1, "vram_gb": 24, "price_per_gpu_hour_usd": 0.45, "in_stock": True, "spot": False, "url": "https://paraloncloud.com/rent/browse?gpu=RTX+4090&gpus=1&kind=ondemand"},
                {"gpu": "RTX 4090", "gpus": 1, "vram_gb": 24, "price_per_gpu_hour_usd": 0.405, "in_stock": True, "spot": True, "url": "https://paraloncloud.com/rent/browse?gpu=RTX+4090&gpus=1&kind=spot"},
                {"gpu": "RTX 5090", "gpus": 2, "vram_gb": 32, "price_per_gpu_hour_usd": 0.5, "in_stock": True, "spot": False, "url": "https://paraloncloud.com/rent/browse?gpu=RTX+5090&gpus=2"},
                {"gpu": "RTX A6000", "gpus": 1, "vram_gb": 48, "price_per_gpu_hour_usd": 0.47, "in_stock": False, "spot": False, "url": "https://paraloncloud.com/pricing/rtx-a6000"},
            ]
        }
        prows = parse_paralon_response(paralon_fixture)
        self.assertEqual(len(prows), 1)
        self.assertEqual(prows[0]["provider"], "ParalonCloud")
        self.assertEqual(prows[0]["price_per_hr"], 0.405)
        self.assertEqual(prows[0]["tier"], "spot")
        self.assertIn("paraloncloud.com/rent/browse", prows[0]["deploy_url"])

    def test_mcp_protocol_and_template_url(self) -> None:
        init = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "gpu-price-radar")

        tools = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools["result"]["tools"]]
        self.assertIn("get_cheapest_gpu", names)
        self.assertIn("get_recommended_template", names)

        tpl = handle_rpc(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "get_recommended_template", "arguments": {"workload": "wan-video"}},
            }
        )
        self.assertFalse(tpl["result"]["isError"])
        self.assertIn("Wan", tpl["result"]["content"][0]["text"])
        self.assertIn("Affiliate disclosure", tpl["result"]["content"][0]["text"])

        ltx = handle_rpc(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "get_recommended_template", "arguments": {"workload": "ltx-video"}},
            }
        )
        self.assertFalse(ltx["result"]["isError"])
        self.assertIn("LTX-2.5", ltx["result"]["content"][0]["text"])

        self.assertEqual(
            build_runpod_url("abc", "tpl42"),
            "https://console.runpod.io/deploy?template=tpl42&ref=abc",
        )

    def test_alerts_and_filters(self) -> None:
        offers = [
            {"provider": "RunPod", "gpu_id": "4090", "gpu_name": "RTX 4090", "vram_gb": 24, "price_per_hr": 0.34, "tier": "community", "deploy_url": "https://runpod.io?ref=x"},
            {"provider": "RunPod", "gpu_id": "h100", "gpu_name": "H100 SXM", "vram_gb": 80, "price_per_hr": 2.99, "tier": "secure", "deploy_url": "https://runpod.io?ref=x"},
        ]
        self.assertEqual(len(filter_offers(offers, min_vram_gb=80)), 1)
        deals = find_deals(offers, {"RTX 4090": 0.40, "H100": 2.40})
        self.assertEqual(len(deals), 1)
        msg = format_alert_message(deals, "2026-12-24 00:00 UTC")
        self.assertIn("RTX 4090", msg)
        self.assertIn("https://runpod.io?ref=x", msg)


if __name__ == "__main__":
    unittest.main(verbosity=2)
