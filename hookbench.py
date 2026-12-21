#!/usr/bin/env python3
"""hookbench — Local-first Viral Short-Video Hook (0-3s) & Pacing Benchmarker CLI + stdio MCP server.

Runs 100% locally on Python 3.9+, FFmpeg/ffprobe, and Pillow. Zero uploads, zero API keys, zero telemetry.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

__version__ = "0.1.0"

REMIX_METHODS = [
    ("1_change_aspect", "Reframe cleanly to 9:16 portrait without cropping head or key subject."),
    ("2_swap_lead", "Replace original host/subject with your own creator, AI avatar, mascot, or product."),
    ("3_swap_setting", "Change outfit, lighting, and location while preserving camera angle and energy."),
    ("4_swap_audio", "Replace BGM and voiceover with original audio or localized narration."),
    ("5_tighten_pacing", "Trim slow intros; deliver the visual payoff or curiosity gap inside seconds 0.0-3.0."),
    ("6_add_packaging", "Add bold hook typography, 0.5s cover-first frame (via reelpack), and safe-zone captions."),
    ("7_switch_topic", "[REQUIRED OPTION A] Map the exact narrative rhythm onto your own niche/product."),
    ("8_add_pov", "[REQUIRED OPTION B] Add original commentary, teardown, or judgment so viewers get new value."),
]


def _run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def _ffprobe_meta(path: Path) -> dict[str, Any]:
    r = _run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)
    ])
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {path}: {r.stderr.strip()}")
    data = json.loads(r.stdout)
    streams = data.get("streams") or []
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), {})
    fmt = data.get("format") or {}
    dur = float(fmt.get("duration") or v.get("duration") or 0.0)
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    fps_raw = v.get("r_frame_rate") or "0/1"
    try:
        num, den = fps_raw.split("/")
        fps = round(float(num) / max(float(den), 1.0), 2)
    except Exception:
        fps = 0.0
    aspect = "portrait" if h > w * 1.15 else ("landscape" if w > h * 1.15 else "square")
    return {
        "file": str(path),
        "duration_s": round(dur, 2),
        "width": w,
        "height": h,
        "aspect": f"{aspect} {w}x{h}" if w and h else "unknown",
        "fps": fps,
        "video_codec": v.get("codec_name") or "",
        "audio_codec": a.get("codec_name") or "",
        "size_bytes": int(fmt.get("size") or path.stat().st_size),
    }


def _detect_cuts(path: Path, threshold: float = 0.35) -> list[float]:
    r = _run([
        "ffmpeg", "-v", "info", "-i", str(path),
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-"
    ], timeout=180)
    cuts = []
    for m in re.finditer(r"pts_time:([0-9.]+)", r.stderr):
        t = round(float(m.group(1)), 2)
        if t > 0.25 and (not cuts or t - cuts[-1] >= 0.35):
            cuts.append(t)
    return cuts


def _render_hook_strip(path: Path, out_jpg: Path, duration_s: float) -> str:
    hook_dur = min(max(duration_s, 0.5), 3.0)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    fps = max(1.0, round(6.0 / hook_dur, 2))
    r = _run([
        "ffmpeg", "-y", "-v", "error", "-i", str(path),
        "-t", f"{hook_dur:.2f}",
        "-vf", f"fps={fps},scale=270:480:force_original_aspect_ratio=decrease,pad=270:480:(ow-iw)/2:(oh-ih)/2,tile=6x1",
        "-frames:v", "1", "-q:v", "3", str(out_jpg)
    ])
    if r.returncode != 0 or not out_jpg.exists():
        # Fallback single frame if clip is ultra-short
        _run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-vframes", "1", "-q:v", "3", str(out_jpg)])
    return str(out_jpg)


def analyze_video(video_path: str, out_dir: str | None = None, scene_threshold: float = 0.35) -> dict[str, Any]:
    path = Path(video_path).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Video not found: {path}")
    meta = _ffprobe_meta(path)
    cuts = _detect_cuts(path, threshold=scene_threshold)
    dur = max(meta["duration_s"], 0.1)
    avg_cut = round(dur / (len(cuts) + 1), 2)
    cuts_in_hook = [c for c in cuts if c <= 3.0]

    # Heuristic pacing & retention readiness score (0-100)
    score = 50
    notes = []
    if meta["height"] > meta["width"]:
        score += 15
        notes.append("Native 9:16 vertical framing.")
    else:
        notes.append("Non-vertical framing — reframe to 9:16 before posting to Reels/TikTok/Shorts.")
    if 7.0 <= dur <= 45.0:
        score += 15
        notes.append("Optimal short-form duration (7-45s).")
    elif dur < 7.0:
        score += 5
        notes.append("Ultra-short loop (<7s); ensure instant visual payoff at 0.0s.")
    else:
        notes.append("Longer than 45s; tighten intro to protect completion rate.")
    if cuts_in_hook:
        score += 10
        notes.append(f"Visual pattern interrupt inside 0-3s hook ({cuts_in_hook}).")
    else:
        notes.append("Single-shot opening (0 cuts in 0-3s) — rely on motion, bold cover-first frame, or hook text.")
    if meta["audio_codec"]:
        score += 10
        notes.append("Audio track present (verify -16 LUFS with reelpack loudnorm).")
    else:
        notes.append("No audio track detected — add music or voiceover.")

    hook_strip_path = None
    if out_dir:
        od = Path(out_dir).expanduser().resolve()
        od.mkdir(parents=True, exist_ok=True)
        hook_strip_path = _render_hook_strip(path, od / f"{path.stem}_hook_0_3s.jpg", dur)

    result = {
        "meta": meta,
        "pacing": {
            "cut_count": len(cuts),
            "cuts_seconds": cuts,
            "cuts_in_0_3s_hook": cuts_in_hook,
            "avg_seconds_per_cut": avg_cut,
            "style": "one-take" if len(cuts) == 0 else ("fast-cut" if avg_cut <= 2.5 else "medium-cut"),
        },
        "hook_score": min(100, score),
        "notes": notes,
        "hook_strip": hook_strip_path,
        "lead_swap_gate": {
            "question": "If you replace the host, outfit, and background with your own, does this format still work for 3+ episodes?",
            "recommended_remix_methods": [m[0] for m in REMIX_METHODS[4:]],
        },
    }

    if out_dir:
        od = Path(out_dir).expanduser().resolve()
        (od / "scorecard.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        md = [
            f"# hookbench Scorecard — `{path.name}`",
            "",
            f"- **Hook Readiness Score:** `{result['hook_score']}/100`",
            f"- **Duration / Aspect:** `{meta['duration_s']}s` · `{meta['aspect']}` · `{meta['fps']} fps`",
            f"- **Pacing:** `{result['pacing']['style']}` (`{len(cuts)}` cuts, avg `{avg_cut}s`/cut, 0-3s cuts: `{cuts_in_hook}`)",
            f"- **0-3s Hook Strip:** `{hook_strip_path}`",
            "",
            "## Actionable Notes",
            *[f"- {n}" for n in notes],
            "",
            "## Next Step",
            "- Inspect the 0-3s hook strip visually, then run `hookbench remix-plan scorecard.json --niche <your-niche>`.",
            "- Package the final rendered clip with `reelpack cover-first` + `reelpack loudnorm`.",
        ]
        (od / "scorecard.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result


def generate_remix_plan(scorecard: dict[str, Any], niche: str) -> dict[str, Any]:
    pacing = scorecard.get("pacing") or {}
    meta = scorecard.get("meta") or {}
    return {
        "target_niche": niche,
        "source_duration_s": meta.get("duration_s"),
        "source_style": pacing.get("style"),
        "source_avg_cut_s": pacing.get("avg_seconds_per_cut"),
        "rule": "Combine at least 3 of the 8 remix methods, ALWAYS including 7_switch_topic or 8_add_pov. Never re-upload original footage, likeness, or branding.",
        "methods": [{"id": k, "guidance": v} for k, v in REMIX_METHODS],
        "recommended_3_episodes": [
            f"{niche} Episode 1: Borrow the {pacing.get('style', 'opening')} hook rhythm to expose the #1 mistake in {niche}.",
            f"{niche} Episode 2: Before/After transformation inside 0-3s using the same {pacing.get('avg_seconds_per_cut', 2.5)}s cut cadence.",
            f"{niche} Episode 3: Original teardown / POV reaction addressing the top viewer objection in {niche}.",
        ],
    }


def _mcp_tools() -> list[dict[str, Any]]:
    return [
        {
            "name": "analyze_hook",
            "description": "Analyze a local short video's 0-3s hook strip, specs, hard-cut pacing, and retention readiness score (0-100).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "out_dir": {"type": "string"},
                    "scene_threshold": {"type": "number"},
                },
                "required": ["path"],
            },
        },
        {
            "name": "compare_videos",
            "description": "Benchmark multiple local videos side-by-side and return sorted hook readiness scores and pacing metrics.",
            "inputSchema": {
                "type": "object",
                "properties": {"paths": {"type": "array", "items": {"type": "string"}}},
                "required": ["paths"],
            },
        },
        {
            "name": "generate_remix_plan",
            "description": "Generate an 8-method viral remix blueprint and 3 original episode ideas for a target niche from a video path.",
            "inputSchema": {
                "type": "object",
                "properties": {"path": {"type": "string"}, "niche": {"type": "string"}},
                "required": ["path", "niche"],
            },
        },
    ]


def run_mcp() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        rid = req.get("id")
        method = req.get("method")
        params = req.get("params") or {}
        if method == "initialize":
            resp = {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "hookbench", "version": __version__},
                },
            }
        elif method == "tools/list":
            resp = {"jsonrpc": "2.0", "id": rid, "result": {"tools": _mcp_tools()}}
        elif method == "tools/call":
            tname = params.get("name")
            args = params.get("arguments") or {}
            try:
                if tname == "analyze_hook":
                    out = analyze_video(args["path"], args.get("out_dir"), float(args.get("scene_threshold", 0.35)))
                elif tname == "compare_videos":
                    rows = [analyze_video(p) for p in args["paths"]]
                    rows.sort(key=lambda x: x["hook_score"], reverse=True)
                    out = {"count": len(rows), "ranked": rows}
                elif tname == "generate_remix_plan":
                    sc = analyze_video(args["path"])
                    out = generate_remix_plan(sc, args["niche"])
                else:
                    raise ValueError(f"Unknown tool: {tname}")
                resp = {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]}}
            except Exception as e:
                resp = {"jsonrpc": "2.0", "id": rid, "result": {"isError": True, "content": [{"type": "text", "text": str(e)}]}}
        elif rid is None:
            continue
        else:
            resp = {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="hookbench", description="Local-first viral short-video 0-3s hook & pacing benchmarker CLI + MCP server.")
    ap.add_argument("--version", action="version", version=f"hookbench {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_an = sub.add_parser("analyze", help="Analyze a video: specs, cut pacing, 0-3s hook strip, and score")
    p_an.add_argument("video")
    p_an.add_argument("-o", "--out-dir", default=None)
    p_an.add_argument("--threshold", type=float, default=0.35)

    p_cmp = sub.add_parser("compare", help="Compare multiple videos and optionally write comparison.csv")
    p_cmp.add_argument("videos", nargs="+")
    p_cmp.add_argument("--csv", default=None)

    p_rm = sub.add_parser("remix-plan", help="Generate an 8-method original remix blueprint for your niche")
    p_rm.add_argument("scorecard_or_video")
    p_rm.add_argument("--niche", required=True)

    sub.add_parser("mcp", help="Run stdio MCP server (analyze_hook, compare_videos, generate_remix_plan)")

    ns = ap.parse_args(argv)
    if ns.cmd == "analyze":
        res = analyze_video(ns.video, ns.out_dir, ns.threshold)
        print(json.dumps(res, indent=2))
        return 0
    if ns.cmd == "compare":
        rows = [analyze_video(v) for v in ns.videos]
        rows.sort(key=lambda x: x["hook_score"], reverse=True)
        if ns.csv:
            with open(ns.csv, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["file", "hook_score", "duration_s", "aspect", "style", "cut_count", "avg_cut_s"])
                for r in rows:
                    w.writerow([r["meta"]["file"], r["hook_score"], r["meta"]["duration_s"], r["meta"]["aspect"], r["pacing"]["style"], r["pacing"]["cut_count"], r["pacing"]["avg_seconds_per_cut"]])
        print(json.dumps({"count": len(rows), "ranked": rows}, indent=2))
        return 0
    if ns.cmd == "remix-plan":
        p = Path(ns.scorecard_or_video)
        sc = json.loads(p.read_text(encoding="utf-8")) if p.suffix.lower() == ".json" else analyze_video(str(p))
        print(json.dumps(generate_remix_plan(sc, ns.niche), indent=2))
        return 0
    if ns.cmd == "mcp":
        return run_mcp()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
