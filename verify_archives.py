"""Read archived files in memory and verify the included SHA-256 manifests."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def check_zip(source, label):
    manifests = records = 0
    with ZipFile(source) as archive:
        problem = archive.testzip()
        if problem is not None:
            raise ValueError(f"{label}/{problem} failed CRC verification")
        names = set(archive.namelist())
        if len(names) != len(archive.infolist()):
            raise ValueError(f"Duplicate archive member in {label}")
        for name in sorted(names):
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unexpected path in {label}")
            if name.endswith(".zip"):
                inner = BytesIO(archive.read(name))
                m, r = check_zip(inner, f"{label}/{name}")
                manifests += m
                records += r
            if path.name not in {
                "SHA256SUMS", "SHA256-STAGE.txt", "FIXED_SHA256SUMS", "PRIMARY_SHA256SUMS"
            }:
                continue
            manifests += 1
            for line in archive.read(name).decode().splitlines():
                if not line.strip():
                    continue
                expected, filename = line.split(maxsplit=1)
                filename = filename.removeprefix("*")
                relative = str(path.parent / filename)
                member = relative if relative in names else filename
                if sha256(archive.read(member)).hexdigest() != expected:
                    raise ValueError(f"Checksum mismatch in {label}/{member}")
                records += 1
    return manifests, records


if __name__ == "__main__":
    directory = Path(__file__).resolve().parent / "history"
    packages = sorted(directory.glob("*.zip"))
    counts = [check_zip(p, p.name) for p in packages]
    totals = (len(packages), sum(m for m, _ in counts), sum(r for _, r in counts))
    if totals != (38, 57, 4902):
        raise ValueError(f"Unexpected archive inventory {totals}")
    print("38 packages, 57 manifests and 4902 checksum records verified.")
