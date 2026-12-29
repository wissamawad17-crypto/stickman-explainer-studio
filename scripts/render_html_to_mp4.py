#!/usr/bin/env python3
"""Render a deterministic 1920x1080 HTML/SVG explainer directly to H.264 MP4 via Playwright + FFmpeg.

Uses `image2pipe` to stream crisp lossless PNG frames straight into ffmpeg without filling disk
with thousands of temporary image files. Supports optional cleaned voiceover audio from
`scripts/trim_and_time.py`.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright


def main() -> None:
    parser = argparse.ArgumentParser(description="Export HTML/SVG stickman explainer to 1080p MP4.")
    parser.add_argument("html", type=Path, help="Path to HTML file exposing window.__renderAtTime(t)")
    parser.add_argument("--out", type=Path, default=Path("build/output.mp4"), help="Output MP4 path")
    parser.add_argument("--audio", type=Path, default=None, help="Optional cleaned voiceover WAV/MP3")
    parser.add_argument("--capture-fps", type=int, default=15, help="Unique animation frames/sec (default: 15, on-twos)")
    parser.add_argument("--output-fps", type=int, default=30, help="Encoded video frame rate (default: 30)")
    parser.add_argument("--duration", type=float, default=None, help="Override total duration in seconds")
    parser.add_argument("--crf", type=int, default=20, help="H.264 quality (lower=sharper, default: 20)")
    parser.add_argument("--width", type=int, default=1920, help="Viewport width (default: 1920)")
    parser.add_argument("--height", type=int, default=1080, help="Viewport height (default: 1080)")
    parser.add_argument("--qa-dir", type=Path, default=None, help="Optional dir to save spot-check PNGs")
    parser.add_argument("--qa-only", action="store_true", help="Only render spot-check QA PNGs and exit")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg and not args.qa_only:
        sys.exit("Error: ffmpeg must be installed on PATH.")
    if not args.html.exists():
        sys.exit(f"Error: HTML file not found: {args.html}")
    if args.audio is not None and not args.audio.exists():
        sys.exit(f"Error: Audio file not found: {args.audio}")

    url = args.html.resolve().as_uri() + "?export=1"

    with sync_playwright() as p:
        # Block external CDN requests (e.g. Tailwind) in export mode so offline renders never stall
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"],
        )
        page = browser.new_page(viewport={"width": args.width, "height": args.height})
        page.route("https://**/*", lambda route: route.abort())
        page.route("http://**/*", lambda route: route.abort())
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_function("typeof window.__renderAtTime === 'function'")

        total_dur = float(args.duration or page.evaluate("window.__TOTAL_DURATION || 10"))

        if args.qa_dir:
            args.qa_dir.mkdir(parents=True, exist_ok=True)
            sample_times = [2.0, 10.6, 19.0, 29.0, 35.2, 43.2, 51.4, 59.0, 67.2, 74.8, 83.2, 91.5]
            for st in sample_times:
                if st > total_dur:
                    continue
                page.evaluate(f"window.__renderAtTime({st:.3f})")
                out_png = args.qa_dir / f"qa_{st:05.1f}s.png"
                page.screenshot(path=str(out_png), type="png")
                print(f"QA frame saved: {out_png}")

        if args.qa_only:
            browser.close()
            return

        args.out.parent.mkdir(parents=True, exist_ok=True)
        total_frames = int(round(total_dur * args.capture_fps))
        cmd = [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-framerate",
            str(args.capture_fps),
            "-i",
            "-",
        ]
        if args.audio is not None:
            cmd.extend(["-i", str(args.audio), "-c:a", "aac", "-b:a", "192k", "-shortest"])

        cmd.extend(
            [
                "-r",
                str(args.output_fps),
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                str(args.crf),
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(args.out),
            ]
        )

        print(f"Rendering {total_frames} keyframes ({total_dur:.1f}s @ {args.capture_fps} Hz -> {args.output_fps} fps MP4)...")
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for i in range(total_frames):
                cur_t = i / args.capture_fps
                page.evaluate(f"window.__renderAtTime({cur_t:.4f})")
                png_bytes = page.screenshot(type="png")
                proc.stdin.write(png_bytes)
                if (i + 1) % 150 == 0 or i + 1 == total_frames:
                    elapsed = time.time() - t0
                    fps_actual = (i + 1) / max(0.01, elapsed)
                    print(f"  {i + 1}/{total_frames} frames ({fps_actual:.1f} frames/s, elapsed {elapsed:.1f}s)")
        finally:
            proc.stdin.close()
            ret = proc.wait()
            browser.close()

        if ret != 0:
            sys.exit(f"Error: ffmpeg exited with code {ret}")
        size_mb = args.out.stat().st_size / (1024 * 1024)
        print(f"Done! Exported {args.out} ({size_mb:.2f} MB) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
