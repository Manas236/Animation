"""Static reel covers and a plain subtitle export from the documentary timeline."""

import argparse
from pathlib import Path
import skia as sk
from . import art as a
from .art import rect, pose, line, fade
from .access import AMBER, WHITE, CAPS, DURATION, MONO, photo, words

COVERS = [
    ("Mumbai-1BHK", "construction", 1, "₹1 CRORE", "FOR A 1 BHK?", False),
    ("Mumbai-Price", "city", 0, "WHY MUMBAI IS", "SO EXPENSIVE", True),
    ("Mumbai-Affordability", "finance", 0, "WHO CAN AFFORD", "MUMBAI?", True),
]


def cover(index):
    _, name, side, top, bottom, low = COVERS[index]
    surface = sk.Surface(1080, 1920)
    a.c = surface.getCanvas()
    with pose(0, 0, 3):
        photo(name, side, 2)
        if low:
            fade(0, 244, 360, 396, "00111312", "ff0a0c0e")
            fade(0, 350, 360, 236, "00111312", "d5060a0c")
        else:
            fade(0, 0, 360, 320, "c50b1012", "00050809")
        with pose(0, 370 if low else 126):
            rect(28, 0, 5, 12, AMBER)
            words("MUMBAI   /   REAL ESTATE", 42, 11, 11, WHITE, MONO)
            line(28, 23, 329, 23, "9efdf5dd", 0.8)
            words(
                top,
                24,
                81,
                57 if index == 0 else 41,
                AMBER if index == 0 else WHITE,
                "Oswald",
            )
            words(
                bottom,
                24,
                153 if index == 2 else 142,
                76 if index == 2 else 52,
                WHITE if index == 0 else AMBER,
                "Oswald",
            )
    return surface.makeImageSnapshot()


def timestamp(t):
    seconds, ms = divmod(round(t * 1000), 1000)
    return f"00:{seconds//60:02}:{seconds%60:02},{ms:03}"


def subtitles():
    cues = []
    for (start, caption), (end, _) in zip(CAPS, CAPS[1:] + [(DURATION, "")]):
        if caption:
            cues.append(
                f"{len(cues)+1}\n{timestamp(start)} --> {timestamp(end)}\n"
                + caption.replace("|", "\n")
                + "\n"
            )
    return "\n".join(cues)


def export(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for i, (name, *_) in enumerate(COVERS):
        cover(i).save(str(folder / (name + ".jpg")), sk.kJPEG, 96)
    (folder / "Mumbai-Access.srt").write_text(subtitles(), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("outputs/access"))
    export(parser.parse_args().out)
