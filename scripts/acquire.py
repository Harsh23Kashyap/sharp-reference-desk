"""Fetch only the pinned official source and small licensed data snapshot."""

import hashlib
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
REVISION = "6543226b7c4952aab61a15a977964344cabbf929"
file = DATA / "csrankings_raw.csv"
if not file.exists():
    file.write_bytes(
        urllib.request.urlopen(
            "https://zenodo.org/records/11234896/files/csrankings_raw.csv"
        ).read()
    )
assert hashlib.md5(file.read_bytes()).hexdigest() == "30396f4608afdd6f568e94d584e53308"
archive = DATA / "sharp-source.tar.gz"
archive.write_bytes(
    urllib.request.urlopen(
        f"https://api.github.com/repos/DataResponsibly/ShaRP/tarball/{REVISION}"
    ).read()
)
upstream = DATA / "upstream"
upstream.mkdir(exist_ok=True)
with tarfile.open(archive) as tar:
    # Only the official pinned source archive is extracted. No execution at acquisition.
    tar.extractall(upstream, filter="data")
path = next(
    p for p in upstream.iterdir() if p.is_dir() and p.name.endswith(REVISION[:7])
)
(ROOT / "analysis/upstream-path.txt").write_text(str(path.relative_to(ROOT)) + "\n")
print("Verified public CSRankings snapshot and pinned ShaRP source")
