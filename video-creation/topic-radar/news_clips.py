"""news_clips.py: decides which of a news outlet's uploads are crypto clips inside the window."""
import re
from collections.abc import Callable

from radar_types import Clip

# re.ASCII keeps \b and \w ASCII-only and the case-insensitive match ASCII-only, as in JavaScript.
CRYPTO_RE = re.compile(r"\b(crypto|cryptocurrenc\w*|bitcoin|btc|ethereum|ether|eth|stablecoin\w*|" r"blockchain|coinbase|binance|kraken|xrp|ripple|solana|kaspa|dogecoin|" r"altcoin\w*|digital assets?|tether|usdc|usdt|saylor|microstrategy|satoshi|" r"web3|tokeniz\w*|genius act|defi|memecoin\w*|meme coin\w*)\b", re.IGNORECASE | re.ASCII)


def listed_upload(line: str, outlet: str) -> Clip:
    """One line of yt-dlp's uploads list: the id, the date and the title, a tab between them."""
    parts = line.split("\t")
    return {"videoId": parts[0], "date": parts[1] if len(parts) > 1 else None,
            "title": "\t".join(parts[2:]), "outlet": outlet}


def crypto_only(uploads: list[Clip]) -> list[Clip]:
    return [v for v in uploads if CRYPTO_RE.search(v["title"])]


def clips_in_window(matches: list[Clip], cutoff_day: str, upload_date: Callable[[str], str]) -> list[Clip]:
    """The matches from the cutoff day on, newest first as they come. upload_date looks one video's day up."""
    # YouTube intermittently omits the relative-date text, leaving upload_date NA for a whole page.
    # Resolve missing dates per video (matches only, so a handful of requests). The uploads tab is
    # chronological, so once matches fall past the cutoff twice in a row, everything after is older:
    # stop.
    clips: list[Clip] = []
    older = 0
    for v in matches:
        if not v["date"] or v["date"] == "NA":
            v["date"] = upload_date(v["videoId"])
        if v["date"] and v["date"] != "NA" and v["date"] >= cutoff_day:
            clips.append(v)
            older = 0
        else:
            older += 1
            if older >= 2:
                break
    return clips
