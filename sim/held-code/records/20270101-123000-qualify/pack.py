"""Pack this record's evidence archive from the directories the requests ran in.

    python3 pack.py BUILD evidence.tar.xz

BUILD holds qualify/, qualify-retimed/, bank/{cal,known,grid-*}/ and probe/.
Of each request it keeps the JSON beside it (request, plan, KLT reports), its
decks, and each named unit's deck copy, unit.json and two streams.
"""
import json
import sys
import tarfile
from pathlib import Path


def members(build):
    requests = [build / "qualify", build / "qualify-retimed",
                *sorted(p for p in (build / "bank").iterdir() if p.is_dir())]
    for work in requests:
        yield from sorted(work.glob("*.json"))
        yield from sorted(work.glob("*.spice"))
        for entry in json.loads((work / "request.json").read_text())["decks"]:
            unit = work / "out" / entry["id"]
            if (unit / "unit.json").exists():
                yield from (unit / name for name in (entry["id"] + ".spice", "unit.json", "stdout.bin", "stderr.bin"))
    yield from sorted((build / "probe").glob("*.spice"))
    yield from sorted((build / "probe").glob("*.log"))


def normal(info):
    info.uid = info.gid = info.mtime = 0
    info.uname = info.gname = ""
    info.mode = 0o644
    return info


if __name__ == "__main__":
    build, out = Path(sys.argv[1]), Path(sys.argv[2])
    with tarfile.open(out, "w:xz", preset=9) as archive:
        for path in members(build):
            archive.add(path, str(path.relative_to(build)), filter=normal)
