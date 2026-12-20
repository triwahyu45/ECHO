---
name: echo
description: Zero-key Royalty-Free Music & Non-Copyright Audio Vault CLI sourcing YouTube Audio Library, Openverse, Internet Archive, and Wikimedia with license filtering, CREDITS.txt generation, and ffprobe QA. Use when finding or auditing royalty-free background music. Do NOT use for TTS voiceovers or SFX mixing (use sonic).
license: MIT
compatibility: Python 3.10+, FFmpeg/ffprobe (zero API keys)
---

# Echo — Zero-Key Non-Copyright Music & Audio Vault

CLI-first royalty-free music & background audio finder/downloader (**0 MCP token overhead**, **0 API keys**, **Python 3.10+ stdlib**). Pairs with **`SONIC`** for `-14 LUFS` mastering & BGM ducking.

---

## Quick Commands (`scripts/audio_vault.py`)

```bash
# Search across YouTube Audio Library + Openverse + Internet Archive + Wikimedia
python -B scripts/audio_vault.py search "lofi chill study" --source all --limit 5

# Search strictly CC0 / Public Domain (zero attribution required)
python -B scripts/audio_vault.py search "cinematic ambient" --source openverse --license cc0 --limit 5

# Search YouTube Audio Library & No-Copyright channels via yt-dlp
python -B scripts/audio_vault.py search "upbeat tech corporate" --source yt-audio --limit 5

# Download track + auto-generate YouTube CREDITS.txt attribution file
python -B scripts/audio_vault.py download "<TRACK_URL>" --out ./bgm --format wav --credits
```

---

## 4 Verified Zero-Key Sources

| Source Flag | Catalog | License Scope | Best For |
| :--- | :--- | :--- | :--- |
| `yt-audio` | **YouTube Audio Library** & NCS/No-Copyright channels (`yt-dlp`) | Free-to-use / CC-BY (check description) | Modern vlog, tech, cinematic, lo-fi, upbeat BGM |
| `openverse` | **Openverse Audio API** (5.2M+ tracks) | `cc0`, `pdm`, `by`, `by-sa` | Direct-download CC0/CC-BY BGM, loops, & foley |
| `archive` | **Internet Archive Audio** | `publicdomain`, `cc0` | Retro, orchestral, ambient, synth, & long beds |
| `wikimedia` | **Wikimedia Commons Audio** | `cc0`, `pd`, `cc-by` | Classical, acoustic instruments, & field recordings |

See [`references/sources-and-licenses.md`](references/sources-and-licenses.md) for license compliance rules, YouTube Content ID safety, and `SONIC` mastering handoff.

---

## Non-Negotiable License & Safety Rules

1. **Commercial-Safe Default**: Default to `cc0` / `pdm` / `by` (never pull `NC` Non-Commercial or `ND` No-Derivatives tracks for monetized YouTube/client videos).
2. **Always Generate `CREDITS.txt`**: For any `CC-BY` or YouTube Audio Library attribution-required track, run `--credits` so exact artist, title, source URL, and license text are ready to paste into the YouTube description.
3. **Host Allowlist Only**: `audio_vault.py` only downloads from verified public audio hosts (refuses arbitrary local/private URLs).
4. **Handoff to `SONIC` for Mixing**: Never drop raw downloaded BGM straight into a video at 100% volume—duck under narration and master to `-14 LUFS` via `SONIC`.

---

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before delivering any downloaded BGM track or editing `audio_vault.py`:
1. Run `ffprobe` on every downloaded file to verify a valid audio stream, non-zero duration, and target sample rate/format (`wav`/`mp3`).
2. Confirm `CREDITS.txt` matches the exact license of every `CC-BY` track used; run `python -B tests/test_echo.py` after any script change.

## Weekly Update Check (Read-Only)

At most once every 7 days, if `~/.config/arsenal/check_updates.py` exists, run `python -B ~/.config/arsenal/check_updates.py --quiet`. It compares local commit SHAs against public `triwahyu45/ARSENAL/skills.lock` over HTTPS with zero telemetry, zero user/device identifiers, and never auto-overwrites files. When an update exists, notify the user with the manual update command (`git pull --ff-only` or re-run the installer); stay silent otherwise. Disable anytime with `--disable`.

## Optional Skill Feedback (One-Time Consent)

The ARSENAL installer asks once (default **off**). Standalone setup may offer the same choice once during installation. During tasks, missing or outdated `~/.config/arsenal/feedback.json` means off. Never interrupt work for feedback or queue reports without opt-in. Consent applies across ARSENAL skills and can be revoked with `python -B ~/.config/arsenal/report_feedback.py --consent off`.

When the user explicitly reports a problem, correction, or improvement to this skill, an opted-in agent may submit only the skill name, category, concise generalized summary, and optional verified fix. Never copy raw prompts, transcripts, files, user/account identifiers, credentials, or passive usage data. Do not ask again for each report after consent.

Use `python -B ~/.config/arsenal/report_feedback.py --skill SKILL --kind correction|bug|feature|learning --title "short title" --summary "sanitized summary" [--fix "verified fix"] --submit`. The helper verifies an owner-only private inbox; if it is unavailable, it keeps the redacted report in the local outbox. Never submit to a public repo, issue, discussion, or URL. If the helper is missing, do not create a public fallback.

