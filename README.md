# hookbench

**Local-first Viral Short-Video 0–3s Hook & Pacing Benchmarker CLI, Agent Skill & stdio MCP Server.**

Dissect *why* Reels, TikToks, and YouTube Shorts stop the scroll — 100% locally on Python 3.9+ and FFmpeg. Zero uploads, zero API keys, zero per-analysis credits.

![hookbench 0-3s visual hook strip](assets/hook_0_3s_demo.jpg)

## What it does

| Command | Output |
|---|---|
| `hookbench analyze clip.mp4 -o bench/` | `scorecard.json`, `scorecard.md`, 6-frame `0–3s` hook strip, cut cadence, and 0–100 retention score |
| `hookbench compare a.mp4 b.mp4 --csv out.csv` | Ranked benchmark table across multiple reference clips |
| `hookbench remix-plan bench/scorecard.json --niche "AI tools"` | Structured 8-method original remix blueprint + Lead-Swap Test + 3 episode ideas |
| `hookbench mcp` | Stdio MCP server exposing `analyze_hook`, `compare_videos`, `generate_remix_plan` |

## Install

```bash
npx skills add chaladshop/hookbench
# or CLI directly:
pip install git+https://github.com/chaladshop/hookbench.git
```

Works across Claude Code, Cursor, Hermes, OpenClaw (`clawhub`), Grok Build, and Gemini CLI from one repo.

## Landing Page & Pricing

- Live docs & checkout: **https://chaladshop.github.io/hookbench/**
- **Free Self-Hosted CLI + Skill + MCP:** `$0` forever (MIT)
- **Viral Hook & Benchmark Pack ($19 one-time):** [Buy via Stripe](https://buy.stripe.com/7sYaEW56ZeykeuS4yccjS04)
- **All-Access Chaladshop AI Agent Suite Bundle ($39 one-time):** [Get All 3 Pro Packs via Stripe](https://buy.stripe.com/4gM7sK0QJ4XKbiG2q4cjS02) — includes `hookbench` + [`reelpack`](https://github.com/chaladshop/reelpack) + [`llm-budget-guard`](https://github.com/chaladshop/llm-budget-guard) + lifetime updates.

## License

[MIT](LICENSE)
