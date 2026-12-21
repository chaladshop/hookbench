#!/usr/bin/env python3
"""Smoke test for hookbench CLI and MCP server using a synthetic FFmpeg test clip."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "hookbench.py"


def main():
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        vid = td_p / "sample.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", "color=c=blue:s=360x640:d=8:r=24",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=8",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(vid)
        ], check=True)

        # 1. analyze
        out_dir = td_p / "out"
        r1 = subprocess.run([sys.executable, str(SCRIPT), "analyze", str(vid), "-o", str(out_dir)], capture_output=True, text=True, check=True)
        d1 = json.loads(r1.stdout)
        assert d1["hook_score"] >= 70, d1
        assert (out_dir / "scorecard.json").exists()
        assert (out_dir / "scorecard.md").exists()
        assert (out_dir / "sample_hook_0_3s.jpg").exists()

        # 2. remix-plan
        r2 = subprocess.run([sys.executable, str(SCRIPT), "remix-plan", str(out_dir / "scorecard.json"), "--niche", "AI agents"], capture_output=True, text=True, check=True)
        d2 = json.loads(r2.stdout)
        assert len(d2["methods"]) == 8
        assert len(d2["recommended_3_episodes"]) == 3

        # 3. mcp stdio handshake + tools/list
        payload = (
            '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}\n'
            '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}\n'
        )
        r3 = subprocess.run([sys.executable, str(SCRIPT), "mcp"], input=payload, capture_output=True, text=True, check=True)
        lines = [json.loads(l) for l in r3.stdout.strip().splitlines() if l.strip()]
        assert lines[0]["result"]["serverInfo"]["name"] == "hookbench"
        assert {t["name"] for t in lines[1]["result"]["tools"]} == {"analyze_hook", "compare_videos", "generate_remix_plan"}
    print("hookbench smoke ok (3 tests)")


if __name__ == "__main__":
    main()
