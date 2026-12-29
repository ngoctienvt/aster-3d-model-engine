"""Capture trusted delivered models in an isolated project. See --help."""

import argparse
import csv
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageOps


def layout(table, selected, lod):
    with table.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["id"] in selected]
    missing = set(selected).difference(row["id"] for row in rows)
    if missing:
        raise ValueError(f"Unknown IDs: {sorted(missing)}")
    rows.sort(key=lambda row: row["group"])
    width = math.ceil(math.sqrt(len(rows)))
    height = math.ceil(len(rows) / width)
    for index, row in enumerate(rows):
        line, column = divmod(index, width)
        path = Path(row["deliver"])
        if not path.suffix:
            path /= lod + ".scn"
        if path.anchor or ".." in path.parts:
            raise ValueError(f"Invalid delivery: {path}")
        yield dict(file=path.as_posix(), group=row["group"],
                   x=3 * column - 1.5 * (width - 1),
                   z=3 * line - 1.5 * (height - 1))


def plates(folder, report, reference):
    for name in report["frames"]:
        with Image.open(folder / f"{name}.png") as frame:
            small = frame.resize((480, 270), Image.Resampling.LANCZOS)
            small.save(folder / f"{name}-25.png")
            ImageOps.grayscale(small).save(folder / f"{name}-25-gray.png")
            ImageOps.grayscale(frame).save(folder / f"{name}-gray.png")
    with Image.open(folder / "12-045.png") as shot, Image.open(reference) as art:
        pair = Image.new("RGB", (3840, 1080), "#202625")
        pair.paste(shot, (0, 0))
        pair.paste(ImageOps.pad(art.convert("RGB"), shot.size, color="#202625"), (1920, 0))
        pair.save(folder / "reference.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("godot", "plan", "root", "out", "reference"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--only", required=True, help="Comma-separated CSV model IDs")
    parser.add_argument("--lod", choices=("near", "far"), default="near")
    args = parser.parse_args()
    entries = list(layout(args.plan / "asset-list.csv", args.only.split(","), args.lod))
    folder = args.out.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    if not args.root.is_dir() or folder.is_relative_to(args.root.resolve()):
        parser.error("Expected a delivery directory separate from output")
    with tempfile.TemporaryDirectory(dir=folder) as project:
        work = Path(project)
        shutil.copytree(args.root, work / "assets/cultivation-together",
                        ignore=shutil.ignore_patterns("*.import", ".godot"))
        (work / "project.godot").write_text('config_version=5\n[display]\nwindow/size/viewport_width=1920\nwindow/size/viewport_height=1080\n', encoding="utf-8")
        shutil.copyfile(Path(__file__).with_suffix(".gd"), work / "showcase.gd")
        request = work / "entries.json"
        request.write_text(json.dumps(entries), encoding="utf-8")
        command = [sys.executable, args.plan / "build-slot.py", "--", args.godot,
                   "--path", work, "--audio-driver", "Dummy", "--resolution", "1920x1080",
                   "--fixed-fps", "60", "--script", "res://showcase.gd", "--", request, folder]
        with (folder / "debug.log").open("wb") as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    result.check_returncode()
    report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
    if report["issues"] or len(report["frames"]) != 48 or len(report["assets"]) != len(entries):
        raise RuntimeError("Incomplete capture; inspect report.json")
    plates(folder, report, args.reference)


if __name__ == "__main__":
    main()
