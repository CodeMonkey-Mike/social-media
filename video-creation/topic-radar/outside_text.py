"""outside_text.py: gets one text from outside this machine, a web address's answer or what yt-dlp prints.

The only two functions of the dashboard build that reach outside. Neither looks at what it got.
"""
import subprocess
import urllib.error
import urllib.request


def http_text(url: str, headers: dict[str, str] | None = None) -> str:
    """GET a URL as UTF-8 text. A non-2xx answer raises "HTTP <status>", as the JS builder reported it."""
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            raw = res.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP " + str(e.code)) from None
    text = raw.decode("utf-8", errors="replace")
    return text[1:] if text.startswith("﻿") else text


def ytdlp(args: list[str]) -> str:
    r = subprocess.run(["yt-dlp", *args], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = r.stdout.decode("utf-8", errors="replace")
    # yt-dlp exits non-zero on partial failures (e.g. one hidden video); keep whatever it printed as
    # long as we got output.
    if r.returncode != 0 and not out:
        raise RuntimeError("Command failed: yt-dlp " + " ".join(args) + "\n"
                           + r.stderr.decode("utf-8", errors="replace"))
    return out
