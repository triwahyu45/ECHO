import json
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from audio_vault import (  # noqa: E402
    append_credits,
    format_credit_line,
    is_allowed_url,
    parse_archive,
    parse_openverse,
    parse_wikimedia,
    parse_yt_lines,
)


def test_parsers() -> None:
    ov = parse_openverse(
        {
            "results": [
                {
                    "id": "abc",
                    "title": "Chill Lo-Fi",
                    "creator": "BeatMaker",
                    "duration": 125000,
                    "license": "cc0",
                    "url": "https://cdn.freesound.org/previews/1.mp3",
                    "foreign_landing_url": "https://freesound.org/s/1",
                }
            ]
        }
    )
    assert len(ov) == 1 and ov[0]["license"] == "CC0" and ov[0]["duration_s"] == 125.0

    ar = parse_archive(
        {
            "response": {
                "docs": [
                    {
                        "identifier": "demo_pd_track",
                        "title": "Public Domain Piano",
                        "creator": ["Composer A"],
                        "licenseurl": "http://creativecommons.org/publicdomain/zero/1.0/",
                    }
                ]
            }
        }
    )
    assert len(ar) == 1 and ar[0]["license"] == "CC0" and "archive.org/details/demo_pd_track" in ar[0]["url"]

    wm = parse_wikimedia({"query": {"search": [{"title": "File:Ambient_Loop.ogg"}]}})
    assert len(wm) == 1 and wm[0]["title"] == "Ambient_Loop.ogg"

    yt = parse_yt_lines(
        json.dumps({"id": "dQw4w9WgXcQ", "title": "Vlog Beat", "channel": "Audio Library", "duration": 180})
    )
    assert len(yt) == 1 and yt[0]["url"] == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


def test_allowlist_and_credits() -> None:
    assert is_allowed_url("https://api.openverse.org/v1/audio/") is True
    assert is_allowed_url("https://www.youtube.com/watch?v=abc") is True
    assert is_allowed_url("https://ia800100.us.archive.org/1/items/x/y.mp3") is True
    assert is_allowed_url("http://127.0.0.1:8080/secret") is False
    assert is_allowed_url("https://evil.example.com/payload.mp3") is False

    cc0_line = format_credit_line({"title": "Loop", "artist": "Anon", "license": "CC0", "url": "https://archive.org/details/x"})
    assert "no attribution required" in cc0_line
    by_line = format_credit_line({"title": "Synth", "artist": "Jane", "license": "CC-BY 4.0", "url": "https://freesound.org/s/2"})
    assert 'Music: "Synth" by Jane (CC-BY 4.0)' in by_line

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        cpath = append_credits(out, {"title": "Synth", "artist": "Jane", "license": "CC-BY 4.0", "url": "https://freesound.org/s/2"})
        append_credits(out, {"title": "Synth", "artist": "Jane", "license": "CC-BY 4.0", "url": "https://freesound.org/s/2"})
        lines = cpath.read_text(encoding="utf-8").splitlines()
        assert len(lines) == 1


def test_cli_sources() -> None:
    proc = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / "audio_vault.py"), "sources"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "yt-audio" in proc.stdout and "openverse" in proc.stdout


def main() -> None:
    test_parsers()
    test_allowlist_and_credits()
    test_cli_sources()
    print("ALL ECHO TESTS PASSED!")


if __name__ == "__main__":
    main()
