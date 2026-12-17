"""Sample shape-preserving cubic camera curves without external packages."""
import argparse
import csv
import json
import math
from pathlib import Path


def sample(x, y):
    h = [b-a for a, b in zip(x, x[1:])]
    slopes = [(b-a)/w for a, b, w in zip(y, y[1:], h)]
    tangent = [0.]
    for i, (a, b) in enumerate(zip(slopes, slopes[1:])):
        u, v = h[i]+2*h[i+1], 2*h[i]+h[i+1]
        tangent.append((u+v)/(u/a+v/b) if a*b > 0 else 0.)
    tangent.append(0.)
    for i, width in enumerate(h):
        for j in range(width):
            t = j/width
            yield (y[i] + (y[i+1]-y[i])*t*t*(3-2*t)
                   + width*t*(1-t)*((1-t)*tangent[i]-t*tangent[i+1]))
    yield y[-1]


def generate(plan, out):
    keys, beats = plan["keys"], plan["beats"]
    fps = plan["fps"]
    if type(fps) != int or fps <= 0:
        raise ValueError("positive integer fps required")
    w, h = map(int, plan["size"].split("x"))
    if min(w, h) < 1:
        raise ValueError("invalid size")
    x = [k["frame"] for k in keys]
    starts = [b["start"] for b in beats]
    for seq in (x, starts):
        if not seq or any(type(i) != int for i in seq) or seq[0] != 1 or sorted(set(seq)) != seq:
            raise ValueError("ordered integer frames starting at 1 required")
    if len(x) < 2 or starts[-1] > x[-1]:
        raise ValueError("invalid timeline")
    values = []
    for k in keys:
        row = [*k["eye"], *k["target"], k["mm"]]
        if (len(k["eye"]) != 3 or len(k["target"]) != 3 or
                not all(math.isfinite(n) for n in row) or row[-1] <= 0):
            raise ValueError("invalid camera")
        values.append(row)
    for b, end in zip(beats, starts[1:]+[x[-1]+1]):
        if not all(b[field].strip() for field in ("event", "lock", "check", "sound")):
            raise ValueError("incomplete beat")
        b["end_inclusive"] = end-1
    rows = []
    for i, row in enumerate(zip(*(sample(x, col) for col in zip(*values))), 1):
        if math.dist(row[:3], row[3:6]) < 1e-6:
            raise ValueError(f"undefined view at frame {i}")
        rows.append([i, (i-1)/fps, *row])
    out.mkdir(parents=True, exist_ok=False)
    with (out/"camera.csv").open("x", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow("frame seconds x y z tx ty tz mm".split())
        writer.writerows(rows)
    plan.update(frames=len(rows), seconds=len(rows)/fps, camera="camera.csv")
    (out/"manifest.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf8")
    print(len(rows), "frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    generate(json.loads(args.plan.read_text(encoding="utf-8-sig")), args.out)

