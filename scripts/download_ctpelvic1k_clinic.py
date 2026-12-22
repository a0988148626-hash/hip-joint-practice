#!/usr/bin/env python3
"""Download the license-clean CLINIC + CLINIC-metal subset of CTPelvic1K.

Source: https://huggingface.co/datasets/MedOtter/CTPelvic1K (mirror of
Zenodo 10.5281/zenodo.4588403). Only this subset (dataset6 CLINIC, 103
cases; dataset7 CLINIC-metal, 14 cases) is covered end-to-end -- images
and masks -- by the Zenodo record's own CC BY 4.0 grant. The other five
CTPelvic1K sub-datasets (1-5) only have their *mask* annotations under
that grant; their source CT images carry their own, sometimes more
restrictive, upstream licenses (e.g. KiTS19 is CC-BY-NC-SA). This
script deliberately does not touch those.

Verified against the live Zenodo and Hugging Face pages on 2026-12-22.
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

REPO = "MedOtter/CTPelvic1K"
BASE_URL = f"https://huggingface.co/datasets/{REPO}/resolve/main"
MANIFEST_PATH = Path(__file__).parent / "ctpelvic1k_clinic_manifest.json"
DATA_ROOT = Path(__file__).parent.parent / "data" / "raw"

RETRIES = 4
RETRY_SLEEP_S = 5


def load_manifest():
    with open(MANIFEST_PATH) as f:
        return json.load(f)


def download_one(remote_path: str, local_path: Path, expected_size: int) -> bool:
    if local_path.exists() and local_path.stat().st_size == expected_size:
        return True  # already downloaded, resumable
    local_path.parent.mkdir(parents=True, exist_ok=True)
    url = f"{BASE_URL}/{remote_path}"
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "hip-joint-practice/0.1"})
            with urllib.request.urlopen(req, timeout=120) as resp, open(local_path, "wb") as out:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    out.write(chunk)
            got = local_path.stat().st_size
            if got != expected_size:
                raise IOError(f"size mismatch: got {got}, expected {expected_size}")
            return True
        except Exception as e:
            print(f"  attempt {attempt}/{RETRIES} failed for {remote_path}: {e}", file=sys.stderr)
            if local_path.exists():
                local_path.unlink()
            if attempt < RETRIES:
                time.sleep(RETRY_SLEEP_S)
    return False


def main():
    manifest = load_manifest()
    total = len(manifest["images"]) + len(manifest["masks"])
    done = 0
    failed = []

    for case in manifest["images"]:
        local = DATA_ROOT / case["subset"] / "images" / Path(case["remote_path"]).name
        ok = download_one(case["remote_path"], local, case["size"])
        done += 1
        print(f"[{done}/{total}] {'OK' if ok else 'FAILED'} image  {local.name}")
        if not ok:
            failed.append(case["remote_path"])

    for case in manifest["masks"]:
        local = DATA_ROOT / case["subset"] / "masks" / Path(case["remote_path"]).name
        ok = download_one(case["remote_path"], local, case["size"])
        done += 1
        print(f"[{done}/{total}] {'OK' if ok else 'FAILED'} mask   {local.name}")
        if not ok:
            failed.append(case["remote_path"])

    print(f"\nDone: {total - len(failed)}/{total} files OK.")
    if failed:
        print(f"Failed ({len(failed)}):")
        for f in failed:
            print(f"  {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
