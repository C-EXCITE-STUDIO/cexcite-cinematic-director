"""Check decoded presentation timestamps and flag identical adjacent thumbnails."""
import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path


def inspect(path, size, fps, frames, audio):
    def probe(*opts):
        return json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", *opts, "-of", "json", str(path)]))
    streams = probe("-show_streams")["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    actual = f"{v['width']}x{v['height']}"
    has_audio = any(s["codec_type"] == "audio" for s in streams)
    pts = probe("-select_streams", "v:0", "-show_frames",
                "-show_entries", "frame=best_effort_timestamp")["frames"]
    tick = Fraction(v["time_base"])
    delta = max(abs(int(f["best_effort_timestamp"])*tick - Fraction(i, fps))
                for i, f in enumerate(pts))
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0",
        "-vf", "scale=64:36,format=gray", "-fps_mode", "passthrough",
        "-f", "framemd5", "-"], text=True)
    hashes = [s.split(",")[-1].strip() for s in raw.splitlines() if s and not s.startswith("#")]
    repeats = [i for i, (a, b) in enumerate(zip(hashes, hashes[1:]), 2) if a == b]
    issues = []
    if size != actual:
        issues.append("size")
    if Fraction(v["avg_frame_rate"]) != fps:
        issues.append("fps")
    if len(pts) != frames or len(hashes) != frames:
        issues.append("count")
    if delta > tick/2:
        issues.append("timeline")
    if audio and not has_audio:
        issues.append("missing_audio")
    if repeats:
        issues.append("inspect_stills")
    return dict(size=actual, fps=v["avg_frame_rate"], decoded=len(hashes),
                max_error_seconds=float(delta), audio=has_audio,
                repeat_candidates=repeats, issues=issues)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("movie", type=Path)
    parser.add_argument("--size", required=True)
    parser.add_argument("--fps", type=int, required=True)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--audio", action="store_true")
    args = parser.parse_args()
    report = inspect(args.movie.resolve(), args.size, args.fps, args.frames, args.audio)
    print(json.dumps(report, indent=2))
    raise SystemExit(int(bool(report["issues"])))

