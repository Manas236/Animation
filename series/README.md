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

- Choose `ravi`, `nico` or `mum`. A pair needs two different characters. The feed and swipe shots show the selected actor on a phone. The watch and start clocks are drawn for a fifteen-second challenge. The rush clock accelerates to an hour.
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
