# Royalty-Free Audio Sources, Licenses & YouTube Safety

Reference sub-module for `ECHO` covering license compliance, YouTube Content ID safety, and mixing handoff to `SONIC`.

---

## 1. License Tiers (Monetization Safety)

| License | Commercial / YouTube Monetization | Attribution Required? | Recommendation |
| :--- | :--- | :--- | :--- |
| **`CC0` / `PDM` (Public Domain)** | Allowed | **No** | Best default for fast reels, Shorts, and client work |
| **`CC-BY` (Attribution)** | Allowed | **Yes** (paste `CREDITS.txt` in description) | Safe when attribution block is included verbatim |
| **`CC-BY-SA` (ShareAlike)** | Allowed (derivative shares license) | **Yes** | Use cautiously for commercial client work |
| **`CC-BY-NC` / `ND`** | **Blocked for monetized/commercial use** | Yes | Filtered out by `--license cc0` and `--license commercial` |

---

## 2. YouTube Audio Library Tips (`--source yt-audio`)

- `yt-audio` queries official YouTube Audio Library releases and verified no-copyright music channels via `yt-dlp` without needing a YouTube Data API key.
- Always check the track description for whether it is **YouTube Audio Library (no attribution required)** or **Creative Commons Attribution (copy the `Music promoted by...` credit block into your video description)**.
- Avoid random "no copyright" re-upload channels that lack clear CC/Audio Library licensing to prevent Content ID claims.

---

## 3. Recommended Production Pipeline (`ECHO` -> `SONIC` -> `STUDIO`)

1. **Discover (`ECHO`)**: `python -B scripts/audio_vault.py search "cyberpunk synth" --source all --license commercial --limit 6`
2. **Download + Credits (`ECHO`)**: `python -B scripts/audio_vault.py download "<URL>" --out ./bgm --format wav --credits`
3. **Duck & Master (`SONIC`)**: Duck BGM `-12` to `-18 dB` under voiceover using FFmpeg `sidechaincompress` or `amix`, then normalize final mix to `-14 LUFS ±1`, true peak `<= -1.0 dBTP`.
