from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the 205-second Scene 6 Manim MP4.")
    parser.add_argument("video", type=Path)
    video = parser.parse_args().video.resolve()
    if not video.is_file():
        raise SystemExit(f"MP4 not found: {video}")
    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        raise SystemExit("ffprobe not found.")
    raw = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-count_frames",
            "-show_entries",
            "stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(video),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    payload = json.loads(raw.stdout)
    stream = payload["streams"][0]
    actual = {
        "codec": stream.get("codec_name"),
        "width": stream.get("width"),
        "height": stream.get("height"),
        "pixel_format": stream.get("pix_fmt"),
        "fps": Fraction(stream.get("r_frame_rate")),
        "frames": int(stream.get("nb_read_frames", -1)),
        "duration": float(payload["format"]["duration"]),
    }
    expected = {
        "codec": "h264",
        "width": 1920,
        "height": 1080,
        "pixel_format": "yuv420p",
        "fps": Fraction(60, 1),
        "frames": 12300,
        "duration": 205.0,
    }
    errors = {
        key: [str(actual[key]), str(value)]
        for key, value in expected.items()
        if (abs(actual[key] - value) > 1e-6 if key == "duration" else actual[key] != value)
    }
    print(
        json.dumps(
            {
                "video": str(video),
                "actual": {k: str(v) for k, v in actual.items()},
                "errors": errors,
            },
            indent=2,
        )
    )
    if errors:
        print("SC06 MANIM ACCEPTANCE: FAILED", file=sys.stderr)
        return 1
    print("SC06 MANIM ACCEPTANCE: PASSED — 12,300 frames / 205.000000 seconds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
