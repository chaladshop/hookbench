# hookbench


## 30-Second Live Demo

[![hookbench 30s Demo](https://www.chaladshop.store/demos/media/demo-storefront-hero.gif)](https://www.chaladshop.store/demos/media/demo-storefront-hero.mp4)

- **Watch HD MP4 (1280x720):** https://www.chaladshop.store/demos/media/demo-storefront-hero.mp4
- **Live Endpoint / Catalog:** https://www.chaladshop.store/mcp/hookbench
- **Optional Pro Pack ($39 Bundle, use `LAUNCH20` for 20% off):** https://buy.stripe.com/4gM7sK0QJ4XKbiG2q4cjS02
- **US Sales & Technical Concierge (SMS/Call):** `+1 (915) 335-7114` (Text `DEMO` or `LAUNCH20`)

**Local-first Viral Short-Video 0–3s Hook & Pacing Benchmarker CLI, Agent Skill & stdio MCP Server.**

Dissect *why* Reels, TikToks, and YouTube Shorts stop the scroll — 100% locally on Python 3.9+ and FFmpeg. Zero uploads, zero API keys, zero per-analysis credits.

![hookbench 0-3s visual hook strip](assets/hook_0_3s_demo.jpg)

<!-- LIVE-MCP-START -->
## Try Live MCP (Zero Install)

Test the hosted Chaladshop MCP server directly in Claude Code, Cursor, or any Streamable HTTP MCP client — **no local install required** (listed in the [Official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=chaladshop) as `store.chaladshop.www/ai-tools`):

```bash
claude mcp add --transport http chaladshop https://www.chaladshop.store/mcp
```

Or add to your Cursor / MCP client config (`https://www.chaladshop.store/mcp`, Streamable HTTP):

```json
{
  "mcpServers": {
    "chaladshop": {
      "type": "http",
      "url": "https://www.chaladshop.store/mcp"
    }
  }
}
```

Hosted tools: `estimate_context_tokens`, `audit_skill_markdown`, `calculate_storefront_fees`, `list_chaladshop_mit_tools`.
<!-- LIVE-MCP-END -->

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

<!-- CHALADSHOP-10-SUITE -->
---

## Part of the Chaladshop 11-Tool Local-First AI Agent Suite

Explore all **11 MIT open-core CLI tools & stdio MCP servers** plus our hosted Streamable HTTP MCP endpoint (`https://www.chaladshop.store/mcp`, Official MCP Registry: `store.chaladshop.www/ai-tools`):
- **GitHub Studio & All 11 Repos:** [github.com/chaladshop](https://github.com/chaladshop)
- **Full Directory & Live CLI Specimen:** [www.chaladshop.store](https://www.chaladshop.store)
- **All-Access Pro Suite Bundle ($39 one-time — use `LAUNCH20` for 20% off → $31.20):** [Unlock All-Access Suite](https://buy.stripe.com/4gM7sK0QJ4XKbiG2q4cjS02)
- **Free AI Agent Cheat Sheet:** [Get Free Kit](https://www.chaladshop.store/#free-kit)

If this saves you time or fees, a star helps other developers find it.
