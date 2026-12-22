"""Install verified Kokoro voice files outside the source tree on explicit request."""

import argparse
import hashlib
import tempfile
import urllib.request
from pathlib import Path

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODELS = {
    "kokoro-v1.0.int8.onnx": (
        92361271,
        "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    ),
    "voices-v1.0.bin": (
        28214398,
        "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
    ),
}


def verify(path, size, digest):
    if path.stat().st_size != size:
        raise ValueError(f"Unexpected size for {path.name}")
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {path.name}")


def install(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name, (size, digest) in MODELS.items():
        dest = folder / name
        if not dest.exists():
            with tempfile.TemporaryDirectory(dir=folder) as directory:
                tmp = Path(directory) / name
                with (
                    urllib.request.urlopen(BASE + name, timeout=120) as src,
                    tmp.open("wb") as f,
                ):
                    remaining = size + 1
                    while remaining and (chunk := src.read(min(remaining, 1 << 20))):
                        f.write(chunk)
                        remaining -= len(chunk)
                verify(tmp, size, digest)
                tmp.replace(dest)
        verify(dest, size, digest)
        print("Verified", dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    install(p.parse_args().directory)
