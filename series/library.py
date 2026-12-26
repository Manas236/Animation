"""Choose music for a channel without repeating the recent picks.

beds   original loops from beats.py. Safe on every platform.
songs  real tracks listed in library/songs.csv. No audio is stored here. They are
       attached through Instagram's Audio API (see library/README.md).
"""

import csv
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPH = "https://graph.facebook.com/v22.0/ig_audio"


def channel(name):
    if not re.fullmatch("[a-z]+", name):
        raise ValueError("Unknown channel")
    return json.loads((ROOT / "channels" / name / "channel.json").read_text("utf8"))


def songs():
    with (ROOT / "library" / "songs.csv").open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def rotate(options, recent, cooldown):
    """First option not used in the last few reels, else the least recently used."""
    last = {name: i for i, name in enumerate(recent)}
    fresh = [o for o in options if o not in recent[-cooldown:]] if cooldown else options
    pool = fresh or options
    return min(pool, key=lambda o: last.get(o, -1)) if pool else None


def pick_bed(name, mood=None, recent=()):
    from .beats import STYLES

    setup = channel(name)
    options = [b for b in setup["beds"] if mood is None or mood in STYLES[b][4].split()]
    return rotate(options, list(recent), min(setup["bed_cooldown"], len(options) - 1))


def pick_song(name, mood=None, language=None, recent=()):
    """Return a song row, or None. A wrong mood is worse than no song."""
    setup = channel(name)
    rows = [
        r
        for r in songs()
        if name in r["channels"].split()
        and r["mood"] != "untagged"
        and (mood is None or mood in r["mood"].split())
        and (language is None or language == r["language"])
        and (setup["allow_explicit"] or r["lyrics"] != "explicit")
    ]
    title = rotate([r["title"] for r in rows], list(recent), setup["song_cooldown"])
    return next((r for r in rows if r["title"] == title), None)


def plain(text):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", "", text.lower())).strip()


def match(row, results):
    """The first result that is really this song, not a cover or a namesake."""
    want = plain(row["title"])
    artist = set(plain(row["artist"].split(",")[0]).split())
    for r in results:
        got = plain(r.get("title", ""))
        if got == want and artist & set(plain(r.get("display_artist", "")).split()):
            return r
    return None


def find_on_instagram(row, user_id, token):
    """Look a song up in the tracks Meta allows apps to attach."""
    query = urllib.parse.urlencode(
        dict(
            audio_type="music",
            user_id=user_id,
            search_query=f"{row['title']} {row['artist'].split(',')[0]}",
        )
    )
    request = urllib.request.Request(
        f"{GRAPH}?{query}", headers={"Authorization": f"Bearer {token}"}
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        return match(row, json.load(reply).get("data", []))


def main():
    """Check which listed songs this account may attach. Writes outputs/songs-found.json."""
    user, token = os.environ.get("IG_USER_ID"), os.environ.get("IG_ACCESS_TOKEN")
    if not user or not token:
        raise SystemExit("Set IG_USER_ID and IG_ACCESS_TOKEN (Facebook Login) first.")
    found = {}
    rows = songs()
    for row in rows:
        try:
            hit = find_on_instagram(row, user, token)
        except OSError as e:
            raise SystemExit(f"Instagram search failed at {row['title']}: {e}") from None
        if hit:
            found[row["title"]] = dict(audio_id=hit["audio_id"], artist=row["artist"])
        print("yes" if hit else " no", row["title"], "-", row["artist"], flush=True)
    dest = ROOT / "outputs" / "songs-found.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(found, indent=2, ensure_ascii=False), encoding="utf8")
    print(f"{len(found)} of {len(rows)} songs can be attached")


if __name__ == "__main__":
    main()
