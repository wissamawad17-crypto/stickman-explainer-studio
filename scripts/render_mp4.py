#!/usr/bin/env python3
"""Encode rendered stickman PNG frames + cleaned voiceover WAV into a 16:9 YouTube MP4."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Mux PNG frame sequence and audio into H.264/AAC MP4.")
    parser.add_argument("--frames", required=True, help="Input frame pattern, e.g. build/frames/frame_%%05d.png")
    parser.add_argument("--audio", type=Path, default=None, help="Cleaned voiceover audio file")
    parser.add_argument("--fps", type=int, default=30, help="Frame rate (default: 30)")
    parser.add_argument("--out", type=Path, default=Path("build/output.mp4"), help="Output MP4 path")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("Error: ffmpeg must be installed on PATH.")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-y", "-framerate", str(args.fps), "-i", args.frames]
    if args.audio is not None:
        if not args.audio.exists():
            sys.exit(f"Error: Audio file not found: {args.audio}")
        cmd.extend(["-i", str(args.audio), "-c:a", "aac", "-b:a", "192k", "-shortest"])

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(args.out),
        ]
    )
    subprocess.run(cmd, check=True)
    print(f"Exported MP4: {args.out}")


if __name__ == "__main__":
    main()
