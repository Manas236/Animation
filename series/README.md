# Write a motivational Short

Start with [Keep the Next Fifteen](../episodes/next-fifteen.json) in the Cartoon series panel. Save a copy before you switch examples. The [setup instructions](../README.md#cartoon-series-and-motivational-shorts) cover the local voice model, fonts and encoder.

For direct motivation, pick one thing the viewer can do immediately. Say the objection out loud, give it a different meaning, then show the first physical step. Keep the narrator off screen. In the gym example a fifteen-second clock measures both scrolling and the opportunity to start. The silence before “Steal that trick” gives the switch room to land.

This is a complete two-shot episode. Try replacing the lines and keeping the actions.

```json
{
  "title": "Start Smaller",
  "cast": {"narrator": ["am_michael", 1.06]},
  "scenes": [
    {"place":"gym", "shot":"shoe", "line":"Too tired|for an hour?", "sound":"plant", "pause":0.2},
    {"place":"gym", "shot":"lift", "actor":"ravi", "mood":"brave", "line":"Give me|*one rep.*", "move":"out", "sound":"steel", "pause":0.55}
  ]
}
```

## Direct each shot

| Place | No actor fields | Supply actor | Supply left and right |
| --- | --- | --- | --- |
| gym | watch, rush, shoe, start | feed, swipe, focus, power, rack, rope, lift, sprint, press | — |
| market | bell | solo, run, cart | pair |
| home | window, bell, serve, split | solo | table |

| street, office, school, bedroom, train, terrace | wide | stand, walk, run, sit, close (bedroom also has sleep) | pair |

The six places in the last row are mix-and-match. They also accept:

- `act` (and `act2` for the right character in a pair): idle, wave, point, phone, call, read, umbrella, coffee, eat, think, cheer, facepalm, shrug, clap, namaste, bag, box, torch, stretch, dance, type, write, trophy.
- `light`: day, sunset or night. `pet`: cat or dog. `weather`: rain or wind, on the street and terrace only.
- An episode-level `music` style from the [music library](../library/README.md), or `none`.

See [Pick the Next Light](../episodes/next-light.json) and [The Urgent Meeting](../episodes/urgent-meeting.json).

- Choose `ravi`, `nico`, `mum`, `asha`, `dada` or `boss`. A pair needs two different characters. The feed and swipe shots show the selected actor on a phone. The watch and start clocks are drawn for a fifteen-second challenge. The rush clock accelerates to an hour.
- A spoken `line` uses the narrator unless you set `speaker` to a character in that shot. Put every speaking role in `cast` with an installed English voice and a speed from 0.75 to 1.4. See [The Little Brass Bell](../episodes/brass-bell.json) for four voices.
- Use `|` to split captions and asterisks to highlight a phrase in gold. Each phrase can have up to 24 visible characters. These marks are silent. The words set the length of the shot. Caption timing is estimated within the recorded line.
- Add `pause` in seconds after a line, from 0 to 6, default 0.12. For a shot without speech, omit the line and set a pause from 0.25 to 6. Leave time for the last sound to decay.
- Set `move` to `in`, `out`, `punch` or `still`. Set `mood` for the actor or left character and `other` for the right character. Expressions include happy, tired, worry, angry, smug, shock, relief, gentle, curious, sad and brave. Some actions have their own poses.
- Optional `prop` values depend on the shot. Solo accepts jar, crumbs, coin or bread. Pair accepts jar, cookies or coin. Table accepts share, touch or halves. Run accepts crate.

## Sound and pacing

Use one optional `sound` per shot. For a gym montage, try tap, tick, wind, stop, slam, metal, plant, skip, steel, steps, swish or go. The gym beat follows the first slam. Stop drops the beat and go softens it. Other effects include chime, ding, double, drop, rain, plate, resonate, tear, slide, last, resolve, coin and wheels. The score is synthesized locally.

## Check and export

Save UTF-8 JSON up to 64 KiB with a title of 1–90 characters, 1–48 shots and up to 200 characters per line. After recording, the whole cut must fit in three minutes. Check validates the structure without loading a voice model. Preview also tests the voices and actual duration.

```bash
python -m engine episode --check episodes/next-fifteen.json
python -m engine episode --preview episodes/next-fifteen.json
python -m engine episode episodes/next-fifteen.json episodes/quiet-bet.json
```

Listen to the preview on a phone. Check the first phrase, the quietest line and the last frame. For more actions, add a drawing routine in gym.py or stage.py, register its fields in story.py and add a moving-frame example in tests/test_series.py.

## Original pilot

The Crate Race has bespoke blocking and captions. Its market.json file belongs to the pilot renderer. Run the following from the repo root after setup in a Bash shell.

```bash
python -m series.voice series/market.json outputs/crates "$KOKORO_DIR"
python -m series.market outputs/crates
python -m series.score outputs/crates
```

## Mumbai housing documentary

This 28.8-second vertical short uses the series vector art helpers, encoder,
audio mux and quality checks. It runs from the CLI, independently of the
cartoon dashboard. The two-speaker Hinglish edit, instrumental score and
effects were made with Sound. Audio recordings are kept outside the repository.

Use Python 3.12, FFmpeg with libx264 and ffprobe. Install Pillow, NumPy and
skia-python 144.1. Install the bold faces of Oswald and DM Sans for the
original typography. DejaVu Sans Bold is the fallback.

Run these commands from the repository root. The first command reuses the
soundtrack from the delivered reel. You can also pass a 28.8-second mixed WAV.
The output folder should be new or disposable.

```sh
python -m series.mumbai --audio Mumbai-Mein-Ghar.mp4 --out outputs/mumbai
python -m unittest discover -s tests -p 'test_mumbai.py'
```

Add `--preview` for 360×640. The full render produces 864 frames at 30 fps
in `video.mp4` (1080×1920), plus a contact sheet and JSON quality reports.
Edit the timed captions and shots in [mumbai.py](mumbai.py).
[mumbai_mix.py](mumbai_mix.py) records the original edit decisions for
two 28.8-second takes, a 28.8-second music bed and a 5.8-second effects track.
It expects stereo 48 kHz PCM16 WAVs in that order, then the output WAV path.
The cut points only fit the original recordings.

### Figures and scope

- [Knight Frank India, H1 2026, Mumbai residential market, pp. 66–67](https://www.knightfrank.co.in/site-assets/research/india-real-estate--office-and-residential-market-report-h1-2026.pdf#page=66) reports a market average of ₹14,948 per sq ft. Individual neighbourhoods vary. The doormat is a visual analogy for the area equivalent of ₹50,000, about 3.34 sq ft.
- At that average, 1,000 sq ft works out to ₹1,49,48,000. Dividing by ₹50,000 per month gives 298.96 months, about 24.91 years. The thought experiment holds salary and price constant, saves every rupee and ignores fees, borrowing costs and investment returns. Each lit window stands for one rounded monthly salary.
- The [World Bank discussion of Mumbai's topography](https://openknowledge.worldbank.org/bitstreams/cdf2f770-2dc2-5fb4-a2c8-c19c29d4258b/download#page=59) gives context for the land constraint. The map and floor plan are illustrative.
- [MMRDA](https://mmrda.maharashtra.gov.in/en/projects/transport/metro-line-1/overview) reports a reduction in journey time from 71 to 21 minutes between Versova and Ghatkopar.
- [Suri and Cropper, 2026](https://doi.org/10.1016/j.regsciurbeco.2026.104262) used assessed property values from 2011–18. Their estimated 6–8% relative increase compares areas within 1 km of Line 1 with those 1–3 km away after opening. This is specific to that study.

### Photographic documentary cut

Run this version with the soundtrack from the documentary MP4 or a matching
28.8-second WAV. The original cartoon command above remains available.
Install Inter Bold, DM Mono Regular and Bodoni Moda Italic for the original
type treatment. Use the same Python and FFmpeg dependencies as above.

```sh
python -m series.documentary --audio Mumbai-Documentary.mp4 --out outputs/documentary
```

The opening question and salary comparison lead into the second voice at
“Itna mehenga kyun?” The gap after “pachchees saal” is intentional.
[documentary.py](documentary.py) contains the caption timing, shot order,
animated measurements, projected apartment and schematic city geometry.
Each of the 25 columns of the savings graphic represents one year of 12 salaries.
299 monthly payments are highlighted after rounding to the nearest month.

The three paired plates in [plates](plates/) are AI-generated illustrations,
not photographs taken on location. The pictures depict the setting, while
the figures follow the sources above. The score and new Hinglish recording
were created with Sound. The effects are from the earlier cut.
[documentary_mix.py](documentary_mix.py) preserves the mixing instructions
for the private narration, score and effects WAVs, in that order, followed
by an output WAV path. To reproduce the video without the stems, use the
delivered MP4 as the audio input as shown above.

### Why is Mumbai so expensive? • 108-second cut

The long version follows two equal-sized homes through a location and commute
comparison. It keeps the previous shorts intact. For an offline render, place
the delivered MP4 outside the output directory. This command extracts only its
audio. All 3,240 frames are drawn again from code and the included plates.

```sh
python -m series.access --audio Mumbai-Access.mp4 --out outputs/access
python -m series.access_titles --out outputs/access
python -m unittest discover -s tests
```

Use the documentary dependencies above plus Oswald Bold for the covers.
Add `--preview` to the first command for a 360×640 review copy. Full resolution
is 1080×1920. Use a fresh output directory. The second command writes three
cover JPGs and an SRT derived from the burned-in Hinglish caption timeline.
The subtitle export includes a few on-screen explanatory cues during pauses.

[access.py](access.py) holds the timings, scene functions and calculations.
The map is a schematic. The two imagined BKC commutes take 20 and 90 minutes
one way. Two trips save 140 minutes a day. These times and the supply graphic
are examples, not survey data. The newspaper graphics are original summaries.
The photographic illustrations are AI-generated, with camera moves and
overlaid motion graphics. They do not identify actual properties or owners.

Sound supplied the new chapter performances and original instrumental score.
The effects come from the short version. [access_mix.py](access_mix.py)
preserves mix levels and edit points for the six private chapter WAVs,
followed by the score WAV, effects WAV and destination WAV. These edits depend
on those takes. For a fresh voice recording, retime the captions as well.

| Time | Figure | Source or calculation |
| --- | --- | --- |
| 00:23 | 1,000+ Mumbai redevelopment projects launched since 2020 | [JLL and NAREDCO, reported by Economic Times, September 2026](https://economictimes.indiatimes.com/industry/services/property-/-cstruction/mumbai-sees-redevelopment-boom-as-1000-plus-projects-reshape-housing-market/articleshow/134231805.cms) |
| 00:33 | ₹14,948 per sq ft | [Knight Frank, H1 2026, Mumbai market average, p. 66](https://www.knightfrank.co.in/site-assets/research/india-real-estate--office-and-residential-market-report-h1-2026.pdf#page=66) |
| 00:43 | ₹74.74 lakh | 500 × ₹14,948. The spoken figure rounds to about ₹75 lakh. Neighbourhood prices vary. Duties, fees and interiors are outside this example. |
| 00:51 | 97,188 homes sold during 2025 | Same Knight Frank table, full-year sales column |
| 01:11 | 69% EMI-to-income ratio | [Knight Frank Affordability Index, MMR, reported by Times of India, 3 July 2026](https://timesofindia.indiatimes.com/city/mumbai/mumbai-remains-indias-least-affordable-housing-market-despite-lower-home-loan-rates/amp_articleshow/132159743.cms) |
| 01:22 | ₹69,000 EMI and ₹31,000 remaining | Applying the index ratio to an illustrative ₹1 lakh monthly income. This example is independent of the earlier flat price. |
