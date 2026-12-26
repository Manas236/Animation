# Music library

Two sources, chosen per episode.

## 1. Original beds (`series/beats.py`)

Fourteen styles written by code: phonk, uk_drill, uk_grime, trap, boombap, lofi, hindi_lofi, sad_hindi, bhangra, bollywood_anthem, cinematic, uplift, comedy, investigate. The episode title picks the tune, so every reel gets a different one and a re-render stays the same. No samples, so nothing to license. Set it in the episode:

    "music": "uk_drill"

Play all fourteen with `python -m scripts.showcase outputs/showcase`.

## 2. Real songs (`songs.csv`)

A list only. No audio is stored in this repository. Render the reel with `"music": "none"` (voice and effects only), then attach the song when posting.

Meta's Audio API (June 2026) attaches a track from Instagram's own catalogue: search `GET /ig_audio`, then pass `audio_configuration` with `audio_id`, `audio_volume` and `video_volume` to `POST /{ig-user-id}/media`. Docs: https://developers.facebook.com/documentation/instagram-platform/content-publishing/audio-api

- Needs a Business or Creator account linked to a Facebook Page, connected with **Facebook Login**.
- Only songs cleared for third-party apps are returned, so some rows will not be found.
- The docs list no start-time option, so the drop cannot be chosen.
- Reels on Instagram only. Facebook and YouTube posts should use a bed from section 1.
- Instagram describes its licensed catalogue as being for personal, non-commercial use. Switch a channel to beds before monetising it.

Check the whole list against a real account (not yet run, it needs your token):

    IG_USER_ID=... IG_ACCESS_TOKEN=... python -m series.library

### Columns

- `mood`: space separated. `untagged` means nobody has listened to it for this project yet, and the picker skips it.
- `lyrics`: `explicit` (known strong language), `none` (instrumental) or `check`. Set `allow_explicit` in a channel file to false to skip explicit songs.
- `seen`: where the song was found. "Claude pick" rows are well-known songs that did not come from a chart.

Kevin MacLeod tracks are CC BY 4.0. Credit in the caption: `Title Kevin MacLeod (incompetech.com), CC BY 4.0`.

## Rotation

`channels/<name>/channel.json` lists each channel's styles and cooldowns. `pick_bed` and `pick_song` in `series/library.py` skip recent picks and return nothing rather than a wrong mood.
