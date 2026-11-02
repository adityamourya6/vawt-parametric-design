"""Download published reference CAD and retain source/license/checksum metadata."""
from pathlib import Path
import hashlib
import json
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1] / "references"
for article_id, folder in ((1062009, "UNH-RVAT"), (1373870, "RM2-1to6")):
    with urllib.request.urlopen(f"https://api.figshare.com/v2/articles/{article_id}", timeout=30) as response:
        article = json.load(response)
    destination = ROOT / folder
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "source_metadata.json").write_text(json.dumps(article, indent=2), encoding="utf-8")
    for entry in article["files"]:
        filename = Path(entry["name"]).name
        data = urllib.request.urlopen(entry["download_url"], timeout=60).read()
        actual = hashlib.md5(data).hexdigest()
        if actual != entry["computed_md5"]:
            raise RuntimeError(f"Checksum mismatch for {filename}")
        path = destination / filename
        path.write_bytes(data)
        print(f"Verified {path.relative_to(ROOT)} ({len(data)} bytes)")
        if path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
            (destination / "archive_contents.json").write_text(json.dumps(names, indent=2), encoding="utf-8")
            print("Archive CAD files:", json.dumps([n for n in names if Path(n).suffix.lower() in (".sldprt", ".sldasm", ".step", ".stp", ".igs", ".x_t")], indent=2))
