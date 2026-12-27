"""Copy prototype building models into input_files/prototypes and list them in manifest.csv.

Files are copied byte for byte and keep their original names. Run it again after adding a
release to RELEASES. Usage: python tools/add_prototypes.py
"""

import csv
import hashlib
import re
import zipfile
from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / "input_files" / "prototypes"

# release folder: (folder with the source zips, zip name pattern, input file name pattern)
RELEASES = {
    "R1-2014": (
        Path(r"F:\arc\2016-12-22\ASHRAE MaxTech 1651\2015-08-10-scenario0"),
        "*.zip",
        re.compile(r"(?P<building>[A-Za-z]+)-(?P<city>\w+)-0001-BASE-orig\.idf"),
    ),
    "R3-2020": (
        Path(r"D:\energycodes-prototypes"),
        "ASHRAE901_*_STD20*.zip",
        re.compile(r"ASHRAE901_(?P<building>[A-Za-z]+)_STD(?P<edition>\d{4})_(?P<city>\w+)\.idf"),
    ),
}
VERSION = re.compile(r"^\s*version\s*,\s*([\d.]+)", re.IGNORECASE | re.MULTILINE)


def main():
    rows, seen = [], {}
    for release, (source, zips, pattern) in RELEASES.items():
        for path in sorted(source.glob(zips)):
            with zipfile.ZipFile(path) as archive:
                for name in archive.namelist():
                    match = pattern.fullmatch(name)
                    if not match:
                        continue
                    found = match.groupdict()
                    edition = found.get("edition", "2013")
                    data = archive.read(name)
                    digest = hashlib.sha256(data).hexdigest()
                    target = DEST / release / f"STD{edition}" / found["building"] / name
                    relative = target.relative_to(DEST).as_posix()
                    if relative in seen:
                        if seen[relative] != digest:
                            raise SystemExit(f"Two different versions of {relative}")
                        continue
                    seen[relative] = digest
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
                    version = VERSION.search(re.sub(r"!.*", "", data.decode("latin-1")))
                    rows.append([release, edition, found["building"], found["city"].replace("_", ""),
                                 version.group(1), relative, len(data), digest])
    with open(DEST / "manifest.csv", "w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["release", "edition", "building", "city", "energyplus", "file", "bytes", "sha256"])
        writer.writerows(sorted(rows))
    print(f"{len(rows)} files, {sum(row[6] for row in rows) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
