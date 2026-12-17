import csv
import json
import subprocess
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "skills/cexcite-cinematic-director/scripts"))
from plan import generate
from qc import inspect

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    spec = json.loads((Path(sys.path[0]).parent / "references/harbor.json").read_text(encoding="utf-8-sig"))
    generate(spec, root/"take")
    with (root/"take/camera.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 144
    assert all(float(a["z"]) <= float(b["z"]) for a, b in zip(rows, rows[1:]))
    for key in spec["keys"]:
        row = rows[key["frame"]-1]
        assert [float(row[k]) for k in "xyz"] == key["eye"]
    movie = root/"test.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc2=size=320x180:rate=24:duration=1", "-c:v", "mpeg4", str(movie)], check=True)
    assert not inspect(movie, "320x180", 24, 24, False)["issues"]
    assert set(inspect(movie, "640x360", 25, 25, True)["issues"]) == {
        "size", "count", "fps", "timeline", "missing_audio"}
    print("PASS")
