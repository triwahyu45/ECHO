#!/usr/bin/env python3
"""
audio_vault.py — Zero-key Royalty-Free Music & Non-Copyright Audio Vault CLI for ECHO.

Zero external Python dependencies (Python 3.10+ stdlib).
Sources:
  - yt-audio  : YouTube Audio Library & No-Copyright channels (via local yt-dlp)
  - openverse : Openverse Audio API (5.2M+ CC0/PDM/CC-BY tracks)
  - archive   : Internet Archive Audio (CC0 / Public Domain)
  - wikimedia : Wikimedia Commons Audio (CC0 / PD / CC-BY)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "ECHO-AudioVault/1.0 (+https://github.com/triwahyu45/ECHO)"

ALLOWED_DOWNLOAD_HOSTS = {
    "api.openverse.org",
    "archive.org",
    "commons.wikimedia.org",
    "upload.wikimedia.org",
    "youtube.com",
    "www.youtube.com",
    "youtu.be",
    "music.youtube.com",
    "cdn.freesound.org",
    "freesound.org",
    "mp3l.jamendo.com",
    "prod-1.storage.jamendo.com",
    "storage.jamendo.com",
    "freepd.com",
}

ALLOWED_HOST_SUFFIXES = (
    ".archive.org",
    ".wikimedia.org",
    ".jamendo.com",
    ".freesound.org",
    ".openverse.org",
)


def is_allowed_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    if not host:
        return False
    if host in ALLOWED_DOWNLOAD_HOSTS:
        return True
    return any(host.endswith(sfx) for sfx in ALLOWED_HOST_SUFFIXES)


def _http_get_json(url: str, timeout: int = 15) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _fmt_duration(seconds: Any) -> str:
    try:
        sec = int(float(seconds))
    except (TypeError, ValueError):
        return "-"
    if sec <= 0:
        return "-"
    m, s = divmod(sec, 60)
    return f"{m}:{s:02d}"


def _slugify(name: str, max_len: int = 60) -> str:
    clean = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_")
    return (clean or "track")[:max_len]


def parse_openverse(data: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for row in data.get("results") or []:
        dur_ms = row.get("duration")
        dur_s = (dur_ms / 1000.0) if isinstance(dur_ms, (int, float)) and dur_ms > 1000 else dur_ms
        lic = str(row.get("license") or "").upper()
        ver = str(row.get("license_version") or "")
        lic_str = f"CC-{lic} {ver}".strip() if lic and lic not in {"CC0", "PDM"} else (lic or "CC")
        items.append(
            {
                "source": "openverse",
                "id": str(row.get("id") or ""),
                "title": str(row.get("title") or "Untitled"),
                "artist": str(row.get("creator") or "Unknown"),
                "duration_s": dur_s,
                "license": lic_str,
                "url": str(row.get("url") or row.get("foreign_landing_url") or ""),
                "landing_url": str(row.get("foreign_landing_url") or ""),
            }
        )
    return items


def search_openverse(query: str, license_mode: str = "commercial", limit: int = 5) -> list[dict[str, Any]]:
    params: dict[str, str] = {"q": query, "page_size": str(limit)}
    if license_mode == "cc0":
        params["license"] = "cc0,pdm"
    elif license_mode == "commercial":
        params["license_type"] = "commercial"
    url = "https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(params)
    return parse_openverse(_http_get_json(url))


def parse_archive(data: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for doc in (data.get("response") or {}).get("docs") or []:
        ident = str(doc.get("identifier") or "")
        if not ident:
            continue
        creator = doc.get("creator") or "Unknown"
        if isinstance(creator, list):
            creator = ", ".join(str(x) for x in creator[:2])
        lic_url = str(doc.get("licenseurl") or "")
        lic = "CC0" if "zero" in lic_url else ("PD" if "publicdomain" in lic_url else "CC")
        items.append(
            {
                "source": "archive",
                "id": ident,
                "title": str(doc.get("title") or ident),
                "artist": str(creator),
                "duration_s": None,
                "license": lic,
                "url": f"https://archive.org/details/{ident}",
                "landing_url": f"https://archive.org/details/{ident}",
            }
        )
    return items


def search_archive(query: str, license_mode: str = "commercial", limit: int = 5) -> list[dict[str, Any]]:
    lic_q = "(licenseurl:*publicdomain* OR licenseurl:*zero*)"
    if license_mode == "all":
        lic_q = "(licenseurl:*creativecommons* OR licenseurl:*publicdomain*)"
    q = f"mediatype:audio AND {lic_q} AND ({query})"
    url = (
        "https://archive.org/advancedsearch.php?"
        + urllib.parse.urlencode(
            [
                ("q", q),
                ("fl[]", "identifier"),
                ("fl[]", "title"),
                ("fl[]", "creator"),
                ("fl[]", "licenseurl"),
                ("rows", str(limit)),
                ("output", "json"),
            ]
        )
    )
    return parse_archive(_http_get_json(url))


def parse_wikimedia(data: dict[str, Any]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for hit in (data.get("query") or {}).get("search") or []:
        title = str(hit.get("title") or "")
        if not title:
            continue
        clean_title = title.removeprefix("File:")
        encoded = urllib.parse.quote(title.replace(" ", "_"))
        items.append(
            {
                "source": "wikimedia",
                "id": title,
                "title": clean_title,
                "artist": "Wikimedia Commons",
                "duration_s": None,
                "license": "CC/PD",
                "url": f"https://commons.wikimedia.org/wiki/{encoded}",
                "landing_url": f"https://commons.wikimedia.org/wiki/{encoded}",
            }
        )
    return items


def search_wikimedia(query: str, limit: int = 5) -> list[dict[str, Any]]:
    params = {
        "action": "query",
        "list": "search",
        "srsearch": f"filetype:audio {query}",
        "srnamespace": "6",
        "srlimit": str(limit),
        "format": "json",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    return parse_wikimedia(_http_get_json(url))


def parse_yt_lines(raw_stdout: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for ln in raw_stdout.splitlines():
        ln = ln.strip().lstrip("\ufeff")
        if not ln:
            continue
        try:
            row = json.loads(ln)
        except json.JSONDecodeError:
            continue
        vid = str(row.get("id") or "")
        url = str(row.get("url") or (f"https://www.youtube.com/watch?v={vid}" if vid else ""))
        if url and not url.startswith("http"):
            url = f"https://www.youtube.com/watch?v={url}"
        items.append(
            {
                "source": "yt-audio",
                "id": vid,
                "title": str(row.get("title") or "Untitled"),
                "artist": str(row.get("channel") or row.get("uploader") or "YouTube Audio Library"),
                "duration_s": row.get("duration"),
                "license": "YT-AudioLib/NCS",
                "url": url,
                "landing_url": url,
            }
        )
    return items


def search_yt_audio(query: str, limit: int = 5) -> list[dict[str, Any]]:
    yt_exe = shutil.which("yt-dlp")
    if not yt_exe:
        return []
    search_spec = f"ytsearch{limit}:YouTube Audio Library {query} no copyright music"
    proc = subprocess.run(
        [yt_exe, "--flat-playlist", "--dump-json", search_spec],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if proc.returncode != 0:
        return []
    return parse_yt_lines(proc.stdout)


def format_credit_line(track: dict[str, Any]) -> str:
    title = track.get("title") or "Untitled"
    artist = track.get("artist") or "Unknown"
    lic = str(track.get("license") or "Unknown")
    url = track.get("landing_url") or track.get("url") or ""
    if lic.upper() in {"CC0", "PD", "PDM"}:
        return f'"{title}" by {artist} ({lic} — no attribution required) | {url}'
    return f'Music: "{title}" by {artist} ({lic}) | Source: {url}'


def append_credits(out_dir: Path, track: dict[str, Any]) -> Path:
    credits_path = out_dir / "CREDITS.txt"
    line = format_credit_line(track)
    existing = credits_path.read_text(encoding="utf-8") if credits_path.is_file() else ""
    if line not in existing:
        with credits_path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
    return credits_path


def probe_audio(file_path: Path) -> dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe or not file_path.is_file():
        return {"verified": False, "size_bytes": file_path.stat().st_size if file_path.is_file() else 0}
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=codec_name,sample_rate,channels:format=duration",
            "-of",
            "json",
            str(file_path),
        ],
        capture_output=True,
        text=True,
        timeout=15,
    )
    if proc.returncode != 0:
        return {"verified": False, "size_bytes": file_path.stat().st_size}
    info = json.loads(proc.stdout or "{}")
    stream = (info.get("streams") or [{}])[0]
    fmt = info.get("format") or {}
    return {
        "verified": bool(stream.get("codec_name")),
        "codec": stream.get("codec_name"),
        "sample_rate": stream.get("sample_rate"),
        "channels": stream.get("channels"),
        "duration_s": fmt.get("duration"),
        "size_bytes": file_path.stat().st_size,
    }


def _resolve_archive_audio_url(details_url: str) -> str:
    ident = details_url.rstrip("/").split("/")[-1]
    meta = _http_get_json(f"https://archive.org/metadata/{ident}")
    for f in meta.get("files") or []:
        name = str(f.get("name") or "")
        if name.lower().endswith((".mp3", ".ogg", ".flac", ".wav")):
            return f"https://archive.org/download/{ident}/{urllib.parse.quote(name)}"
    raise ValueError(f"No downloadable audio file found in Internet Archive item: {ident}")


def download_track(
    url: str,
    out_dir: Path,
    audio_format: str = "wav",
    title: str = "",
    artist: str = "Unknown",
    license_name: str = "Unknown",
    write_credits: bool = True,
) -> dict[str, Any]:
    if not is_allowed_url(url):
        raise ValueError(f"Blocked URL (not in HTTPS allowlist): {url}")

    out_dir.mkdir(parents=True, exist_ok=True)
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    downloaded_path: Path | None = None

    if "youtube.com" in host or host == "youtu.be":
        yt_exe = shutil.which("yt-dlp")
        if not yt_exe:
            raise RuntimeError("yt-dlp is required to download YouTube Audio Library tracks.")
        tpl = str(out_dir / "%(title).60s.%(ext)s")
        proc = subprocess.run(
            [
                yt_exe,
                "-x",
                "--audio-format",
                audio_format,
                "--no-playlist",
                "-o",
                tpl,
                "--print",
                "after_move:filepath",
                url,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"yt-dlp failed: {(proc.stderr or proc.stdout).strip()[:300]}")
        out_lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
        if out_lines:
            downloaded_path = Path(out_lines[-1])
    else:
        target_url = _resolve_archive_audio_url(url) if "archive.org/details/" in url else url
        if not is_allowed_url(target_url):
            raise ValueError(f"Blocked resolved URL: {target_url}")
        ext = Path(urllib.parse.urlparse(target_url).path).suffix or ".mp3"
        fname = _slugify(title or Path(urllib.parse.urlparse(target_url).path).stem) + ext
        downloaded_path = out_dir / fname
        req = urllib.request.Request(target_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as resp, downloaded_path.open("wb") as fh:
            shutil.copyfileobj(resp, fh)

    if not downloaded_path or not downloaded_path.is_file():
        raise RuntimeError("Download completed but output file was not found.")

    probe = probe_audio(downloaded_path)
    credits_file = None
    if write_credits:
        credits_file = str(
            append_credits(
                out_dir,
                {
                    "title": title or downloaded_path.stem,
                    "artist": artist,
                    "license": license_name,
                    "url": url,
                    "landing_url": url,
                },
            )
        )
    return {"file": str(downloaded_path), "probe": probe, "credits": credits_file}


def run_search(query: str, source: str, license_mode: str, limit: int) -> list[dict[str, Any]]:
    tasks: dict[str, Any] = {}
    selected = ["yt-audio", "openverse", "archive", "wikimedia"] if source == "all" else [source]

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for src in selected:
            if src == "openverse":
                tasks[src] = ex.submit(search_openverse, query, license_mode, limit)
            elif src == "archive":
                tasks[src] = ex.submit(search_archive, query, license_mode, limit)
            elif src == "wikimedia":
                tasks[src] = ex.submit(search_wikimedia, query, limit)
            elif src == "yt-audio":
                tasks[src] = ex.submit(search_yt_audio, query, limit)

        results: list[dict[str, Any]] = []
        for src in selected:
            try:
                results.extend(tasks[src].result(timeout=35))
            except Exception as exc:
                print(f"[warn] {src} search skipped: {exc}", file=sys.stderr)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ECHO — Zero-key non-copyright music & audio vault CLI."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sources", help="List supported zero-key audio sources.")

    p_search = sub.add_parser("search", help="Search non-copyright audio tracks.")
    p_search.add_argument("query", help="Mood, genre, or keyword (e.g. 'lofi chill').")
    p_search.add_argument(
        "--source",
        choices=["all", "yt-audio", "openverse", "archive", "wikimedia"],
        default="all",
    )
    p_search.add_argument(
        "--license",
        choices=["cc0", "commercial", "all"],
        default="commercial",
    )
    p_search.add_argument("--limit", type=int, default=4)
    p_search.add_argument("--json", action="store_true", dest="as_json")

    p_dl = sub.add_parser("download", help="Download a track and optionally log CREDITS.txt.")
    p_dl.add_argument("url", help="HTTPS track URL from search results.")
    p_dl.add_argument("--out", default="./bgm", help="Output directory.")
    p_dl.add_argument("--format", choices=["wav", "mp3"], default="wav")
    p_dl.add_argument("--title", default="")
    p_dl.add_argument("--artist", default="Unknown")
    p_dl.add_argument("--license", default="CC/AudioLibrary")
    p_dl.add_argument("--credits", action="store_true", help="Append attribution to CREDITS.txt.")

    args = parser.parse_args()

    if args.cmd == "sources":
        print("yt-audio  | YouTube Audio Library & NCS channels (requires local yt-dlp)")
        print("openverse | Openverse Audio API (5.2M+ CC0/PDM/CC-BY, direct HTTPS)")
        print("archive   | Internet Archive Audio (CC0 / Public Domain, direct HTTPS)")
        print("wikimedia | Wikimedia Commons Audio (CC0 / PD / CC-BY, direct HTTPS)")
        return 0

    if args.cmd == "search":
        rows = run_search(args.query, args.source, args.license, args.limit)
        if args.as_json:
            print(json.dumps(rows, indent=2))
        else:
            if not rows:
                print("No tracks found.")
                return 0
            for idx, r in enumerate(rows, 1):
                dur = _fmt_duration(r.get("duration_s"))
                print(
                    f"{idx:2d}. [{r['source']:9s}] {r['title'][:48]:48s} | "
                    f"{r['artist'][:20]:20s} | {dur:5s} | {r['license']:14s} | {r['url']}"
                )
        return 0

    if args.cmd == "download":
        res = download_track(
            url=args.url,
            out_dir=Path(args.out),
            audio_format=args.format,
            title=args.title,
            artist=args.artist,
            license_name=args.license,
            write_credits=args.credits,
        )
        print(json.dumps(res, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
