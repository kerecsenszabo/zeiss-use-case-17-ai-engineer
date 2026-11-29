#!/usr/bin/env python3
"""Download, verify, and extract the semiconductor equipment dataset."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
ARCHIVE = RAW_DIR / "EquipmentDataFinal.zip"
MANIFEST = ROOT / "data" / "manifest.json"
DATASET_URL = (
    "https://zenodo.org/api/records/4322353/files/EquipmentDataFinal.zip/content"
)
RECORD_URL = "https://zenodo.org/records/4322353"
DOI = "10.5281/zenodo.4322353"
EXPECTED_MD5 = "e42942d4cf1771f4e53967d760679c88"
EXPECTED_SHA256 = "71ff55f96058da865f43db7d27df43e5b93d3d682ef13dbf809c034edb658091"
EXPECTED_FILES = {
    "response.csv",
    "equipment1.csv",
    "equipment2.csv",
    "DataSetDescription.txt",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def md5(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def download(force: bool = False) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if ARCHIVE.exists() and not force and md5(ARCHIVE) == EXPECTED_MD5:
        print(f"Using verified archive: {ARCHIVE}")
        return

    request = Request(DATASET_URL, headers={"User-Agent": "zeiss-data-agent/0.1"})
    print(f"Downloading {DATASET_URL}")
    with urlopen(request, timeout=120) as response, ARCHIVE.open("wb") as output:
        while block := response.read(1024 * 1024):
            output.write(block)


def verify() -> None:
    actual_md5 = md5(ARCHIVE)
    actual_sha256 = sha256(ARCHIVE)
    if actual_md5 != EXPECTED_MD5:
        raise RuntimeError(f"MD5 mismatch: expected {EXPECTED_MD5}, got {actual_md5}")
    if actual_sha256 != EXPECTED_SHA256:
        raise RuntimeError(
            f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {actual_sha256}"
        )


def extract() -> None:
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = {
            Path(name).name for name in archive.namelist() if not name.endswith("/")
        }
        missing = EXPECTED_FILES - names
        if missing:
            raise RuntimeError(f"Archive is missing expected files: {sorted(missing)}")
        for member in archive.infolist():
            if member.is_dir():
                continue
            target = RAW_DIR / Path(member.filename).name
            with archive.open(member) as source, target.open("wb") as output:
                while block := source.read(1024 * 1024):
                    output.write(block)


def write_manifest() -> None:
    manifest = {
        "name": "Equipment Sensor Data from Semiconductor Frontend Production",
        "producer": "KAI Kompetenzzentrum Automobil- und Industrieelektronik",
        "record_url": RECORD_URL,
        "dataset_url": DATASET_URL,
        "doi": DOI,
        "licence": "CC BY 4.0",
        "download_date": datetime.now(UTC).date().isoformat(),
        "archive": ARCHIVE.name,
        "checksum": {
            "md5": EXPECTED_MD5,
            "sha256": EXPECTED_SHA256,
        },
        "files": sorted(EXPECTED_FILES),
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Wrote {MANIFEST}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force", action="store_true", help="Download again if the archive exists"
    )
    args = parser.parse_args()
    download(force=args.force)
    verify()
    extract()
    write_manifest()
    print("Dataset verified and extracted.")


if __name__ == "__main__":
    main()
