"""Optional public model setup. No inference requests or project data sent."""
import argparse
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from tempfile import NamedTemporaryFile
import json


def install(group):
    folder=Path("models")
    folder.mkdir(exist_ok=True)
    for name,info in json.loads(Path("local/manifest.json").read_text()).items():
        if info["group"]!=group:
            continue
        dest=folder/name
        if dest.exists():
            with dest.open("rb") as f:
                digest=sha256()
                for block in iter(lambda:f.read(1024*1024),b""):
                    digest.update(block)
            if digest.hexdigest()!=info["sha256"]:
                raise ValueError(f"Existing {dest} differs. Move it before installing.")
            continue
        digest=sha256()
        with NamedTemporaryFile(dir=folder,delete=False) as tmp:
            path=Path(tmp.name)
        try:
            print("Downloading",name,flush=True)
            with urlopen(info["url"],timeout=120) as source,path.open("wb") as f:
                for block in iter(lambda:source.read(1024*1024),b""):
                    digest.update(block)
                    f.write(block)
            if digest.hexdigest()!=info["sha256"]:
                raise ValueError("Model version changed. Review the upstream file before use.")
            path.rename(dest)
        finally:
            path.unlink(missing_ok=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("group",choices=("llm","search"))
    install(parser.parse_args().group)
