---
name: echo
description: Zero-key Royalty-Free Music & Non-Copyright Audio Vault CLI sourcing YouTube Audio Library, Openverse, Internet Archive, and Wikimedia with license filtering, CREDITS.txt generation, and ffprobe QA. Use when finding or auditing royalty-free background music. Do NOT use for TTS voiceovers or SFX mixing (use sonic).
license: MIT
compatibility: Python 3.10+, FFmpeg/ffprobe (zero API keys)
---

# Echo — Zero-Key Non-Copyright Music & Audio Vault

CLI-first royalty-free music & background audio finder/downloader (**0 MCP token overhead**, **0 API keys**, **Python 3.10+ stdlib**). Pairs with **`SONIC`** for `-14 LUFS` mastering & BGM ducking.
- **Golden Starter**: [`templates/audio_vault_query.json`](templates/audio_vault_query.json) (multi-source CC0/CC-BY query, BPM/mood filter, loudness target & `CREDITS.txt` schema).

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

## Quick Workflow

1. Copy [`templates/audio_vault_query.json`](templates/audio_vault_query.json) and set mood, BPM range, and license allowlist (`cc0` / `pdm` / `cc-by`).
2. Search with `python -B scripts/audio_vault.py search "<mood>" --source all --license cc0 --limit 5`.
3. Download the chosen track with `--credits` to emit `CREDITS.txt` alongside the audio file.
4. Probe the file with `ffprobe`, then hand off to `SONIC` for narration ducking and `-14 LUFS` mastering.

## Top Pitfalls

- Pulling `NC` (Non-Commercial) or `ND` (No-Derivatives) tracks for monetized YouTube/client videos.
- Skipping `--credits` on `CC-BY` tracks and losing required artist/license attribution text.
- Dropping raw downloaded BGM at full volume under speech instead of ducking via `SONIC`.
- Treating a search result title as proof of license without checking the actual source metadata.

## Example Prompt → Output

- **Prompt:** "Find a calm CC0 ambient loop for a 90s coding demo and save credits."
- **Output:** `python -B scripts/audio_vault.py search "calm ambient" --source openverse --license cc0 --limit 5` → downloaded `assets/bgm/<track>.wav` + `assets/bgm/CREDITS.txt` + `ffprobe` duration/stream check.

## Mandatory Self-Audit & Revise-Before-Delivery Gate

Before delivering any downloaded BGM track or editing `audio_vault.py`:
1. Run `ffprobe` on every downloaded file to verify a valid audio stream, non-zero duration, and target sample rate/format (`wav`/`mp3`).
2. Confirm `CREDITS.txt` matches the exact license of every `CC-BY` track used; run `python -B tests/test_echo.py` after any script change.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. mood/genre, license filter (`CC0 / CC-BY`), and target duration) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: ECHO` (or `Skill: ECHO (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary-safe `.gitignore` (downloaded `.wav`/`.mp3`/`.flac`, caches, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified script or `CREDITS.txt`/manifest iteration.

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill ECHO --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).