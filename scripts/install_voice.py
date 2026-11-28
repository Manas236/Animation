"""Install optional externally licensed model in user storage, verifying exact bytes."""
import argparse
import hashlib
from pathlib import Path
import tempfile
import urllib.request

BASE='https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/en_US-ljspeech-high.onnx'
DIGESTS={'':'5d4f08ba6a2a48c44592eed3ce56bf85e9de3dd4e20df90541ae68a8310c029a','.json':'7e1f4634af596d83cca997fb7a931ba80b70f8a316a2655ee69c55365e0ace14'}
def install(dest):
    dest.mkdir(parents=True,exist_ok=True)
    for suffix,digest in DIGESTS.items():
        path=dest/('ljspeech.onnx'+suffix)
        if path.exists() and hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==digest:continue
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            partial=Path(temp)/'download'
            with urllib.request.urlopen(BASE+suffix,timeout=150) as src,partial.open('wb') as out:
                while data:=src.read(1024*1024):out.write(data)
            with partial.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=digest:raise ValueError('Voice checksum mismatch')
            partial.replace(path)
    print(dest/'ljspeech.onnx')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path)
    install(p.parse_args().directory.resolve())
