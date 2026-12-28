#!/usr/bin/env python3
"""Cut dead air / silences from a voiceover and emit a clean audio track + timing JSON.

Zero paid APIs required: uses local FFmpeg (`silencedetect` + `atrim`/`concat`) by default,
and optionally enriches segment output with word-level timestamps if `faster-whisper` is installed.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)")


def require_ffmpeg() -> tuple[str, str]:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        sys.exit("Error: ffmpeg and ffprobe must be installed on PATH.")
    return ffmpeg, ffprobe


def probe_duration(ffprobe: str, audio_path: Path) -> float:
    res = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def detect_silences(
    ffmpeg: str, audio_path: Path, noise_db: float, min_silence: float
) -> list[tuple[float, float]]:
    res = subprocess.run(
        [
            ffmpeg,
            "-i",
            str(audio_path),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_silence}",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    silences: list[tuple[float, float]] = []
    current_start: float | None = None
    for line in res.stderr.splitlines():
        m_start = SILENCE_START_RE.search(line)
        if m_start:
            current_start = float(m_start.group(1))
            continue
        m_end = SILENCE_END_RE.search(line)
        if m_end:
            end = float(m_end.group(1))
            start = current_start if current_start is not None else max(0.0, end - float(m_end.group(2)))
            silences.append((start, end))
            current_start = None
    if current_start is not None:
        silences.append((current_start, probe_duration(shutil.which("ffprobe") or "ffprobe", audio_path)))
    return silences


def build_speech_ranges(
    duration: float,
    silences: list[tuple[float, float]],
    pad_before: float,
    pad_after: float,
    min_keep: float = 0.08,
) -> list[tuple[float, float]]:
    raw: list[tuple[float, float]] = []
    cursor = 0.0
    for s_start, s_end in sorted(silences):
        if s_start > cursor:
            raw.append((cursor, s_start))
        cursor = max(cursor, s_end)
    if cursor < duration:
        raw.append((cursor, duration))

    padded: list[tuple[float, float]] = []
    for start, end in raw:
        if end - start < min_keep:
            continue
        p_start = max(0.0, start - pad_before)
        p_end = min(duration, end + pad_after)
        if padded and p_start <= padded[-1][1]:
            padded[-1] = (padded[-1][0], max(padded[-1][1], p_end))
        else:
            padded.append((p_start, p_end))
    return padded


def render_clean_audio(
    ffmpeg: str,
    input_path: Path,
    output_path: Path,
    ranges: list[tuple[float, float]],
    normalize: bool,
) -> None:
    if not ranges:
        sys.exit("Error: No speech segments detected. Try lowering --noise-db (e.g. -45).")

    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    for i, (start, end) in enumerate(ranges):
        filter_parts.append(
            f"[0:a]atrim=start={start:.4f}:end={end:.4f},asetpts=PTS-STARTPTS[a{i}]"
        )
        concat_inputs.append(f"[a{i}]")

    concat_str = "".join(concat_inputs) + f"concat=n={len(ranges)}:v=0:a=1[out]"
    if normalize:
        filter_parts.append(concat_str.replace("[out]", "[pre]"))
        filter_parts.append("[pre]loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    else:
        filter_parts.append(concat_str)

    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(input_path),
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[out]",
        str(output_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def maybe_transcribe_words(audio_path: Path, model_size: str) -> list[dict] | None:
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError:
        return None

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(audio_path), word_timestamps=True, language="en")
    out: list[dict] = []
    for seg in segments:
        words = [
            {
                "word": w.word.strip(),
                "start": round(w.start, 3),
                "end": round(w.end, 3),
            }
            for w in (seg.words or [])
        ]
        out.append(
            {
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text.strip(),
                "words": words,
            }
        )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Cut dead air and emit clean voiceover timing JSON.")
    parser.add_argument("input", type=Path, help="Path to raw voiceover file (.wav, .mp3, .m4a, etc.)")
    parser.add_argument("-o", "--out-dir", type=Path, default=Path("build"), help="Output directory")
    parser.add_argument("--noise-db", type=float, default=-35.0, help="Silence threshold in dB (default: -35)")
    parser.add_argument("--min-silence", type=float, default=0.35, help="Min silence length to cut in seconds")
    parser.add_argument("--pad-before", type=float, default=0.08, help="Lead-in breath padding in seconds")
    parser.add_argument("--pad-after", type=float, default=0.12, help="Tail breath padding in seconds")
    parser.add_argument("--no-normalize", action="store_true", help="Disable -16 LUFS loudness normalization")
    parser.add_argument("--whisper", action="store_true", help="Run optional free local faster-whisper alignment")
    parser.add_argument("--whisper-model", default="base.en", help="faster-whisper model name (default: base.en)")
    args = parser.parse_args()

    ffmpeg, ffprobe = require_ffmpeg()
    if not args.input.exists():
        sys.exit(f"Error: Input file not found: {args.input}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    stem = args.input.stem
    clean_audio = args.out_dir / f"{stem}_clean.wav"
    timeline_json = args.out_dir / f"{stem}_timeline.json"

    original_dur = probe_duration(ffprobe, args.input)
    silences = detect_silences(ffmpeg, args.input, args.noise_db, args.min_silence)
    ranges = build_speech_ranges(original_dur, silences, args.pad_before, args.pad_after)

    render_clean_audio(ffmpeg, args.input, clean_audio, ranges, normalize=not args.no_normalize)
    clean_dur = probe_duration(ffprobe, clean_audio)

    cursor = 0.0
    timeline_segments: list[dict] = []
    for idx, (orig_start, orig_end) in enumerate(ranges, start=1):
        seg_dur = round(orig_end - orig_start, 3)
        timeline_segments.append(
            {
                "index": idx,
                "origStart": round(orig_start, 3),
                "origEnd": round(orig_end, 3),
                "cleanStart": round(cursor, 3),
                "cleanEnd": round(cursor + seg_dur, 3),
                "duration": seg_dur,
            }
        )
        cursor += seg_dur

    transcript = maybe_transcribe_words(clean_audio, args.whisper_model) if args.whisper else None
    if args.whisper and transcript is None:
        print("Note: faster-whisper not installed; emitted FFmpeg speech-segment timings only.", file=sys.stderr)

    saved = max(0.0, original_dur - clean_dur)
    report = {
        "inputFile": str(args.input),
        "cleanAudio": str(clean_audio),
        "settings": {
            "noiseDb": args.noise_db,
            "minSilenceSec": args.min_silence,
            "padBeforeSec": args.pad_before,
            "padAfterSec": args.pad_after,
            "normalizedLufs": None if args.no_normalize else -16,
        },
        "stats": {
            "originalDurationSec": round(original_dur, 3),
            "cleanDurationSec": round(clean_dur, 3),
            "deadAirRemovedSec": round(saved, 3),
            "reductionPercent": round((saved / original_dur) * 100, 1) if original_dur > 0 else 0.0,
            "speechSegments": len(timeline_segments),
        },
        "segments": timeline_segments,
        "transcript": transcript,
    }
    timeline_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved clean audio: {clean_audio}")
    print(f"Saved timeline:    {timeline_json}")
    print(
        f"Duration: {original_dur:.2f}s -> {clean_dur:.2f}s "
        f"(removed {saved:.2f}s dead air, {report['stats']['reductionPercent']}% tighter)"
    )


if __name__ == "__main__":
    main()
