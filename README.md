# ECHO — Zero-Key Non-Copyright Music & Audio Vault

![ECHO preview](social-preview.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. One-command royalty-free music & non-copyright audio search/downloader aggregating **YouTube Audio Library** (`yt-dlp`), **Openverse** (5.2M+ CC0/CC-BY tracks), **Internet Archive** (CC0/Public Domain), and **Wikimedia Commons** — with automatic YouTube `CREDITS.txt` attribution and `ffprobe` verification. **CLI-first (0 MCP token overhead, 0 API keys).**

---

## Quick Install (Claude Code / Codex / Antigravity)

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/ECHO` |
| **Claude Code** | `~/.claude/skills/ECHO` | `.claude/skills/ECHO` |
| **OpenAI Codex** | `~/.codex/skills/ECHO` | `.agents/skills/ECHO` |

```bash
git clone https://github.com/triwahyu45/ECHO.git ~/.claude/skills/ECHO
```

---

## Requirements & Dependencies

- **Runtime**: **Python 3.10+** (pure stdlib — zero pip packages required)
- **Optional Local Tools**: `yt-dlp` (for `yt-audio` YouTube Audio Library search/download) & `ffmpeg` / `ffprobe` (for audio format conversion & verification)
- **MCP Servers**: None (CLI-first for 0 idle token cost)
- **Related Skills**: Pairs with [`SONIC`](https://github.com/triwahyu45/SONIC) (BGM ducking & `-14 LUFS` mastering) and [`STUDIO`](https://github.com/triwahyu45/STUDIO)
- **API Keys / Secrets**: None

---

## Included Files

- `SKILL.md` — CLI quick commands, 4-source matrix, license rules, & Self-Audit Gate
- `references/sources-and-licenses.md` — License compliance guide (`CC0` vs `CC-BY`), YouTube Content ID safety, & `SONIC` handoff
- `scripts/audio_vault.py` — Zero-dependency multi-source search, allowlisted downloader, `CREDITS.txt` generator, & `ffprobe` verifier
- `tests/test_echo.py` — Unit test suite (parsers, allowlist guard, credits generator, CLI smoke check)

## When to Trigger / Search Keywords

`echo`, `youtube audio library`, `no copyright music`, `non copyright song`, `royalty free music`, `lagu gratis`, `bgm gratis`, `cc0 music`, `openverse audio`, `audio vault`, `backsound`

## Optional support

ARSENAL skills are free and open source under the MIT License. If you'd like to support maintenance, use [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).
