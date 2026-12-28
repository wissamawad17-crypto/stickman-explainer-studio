# Stickman Explainer Studio

Setup repository for **16:9 English stickman explainer videos** (clean white background, thick black outlines, flat-colored shirt torso, expressive comic faces — **no mascot**).

## Locked-In Specs
- **Aspect ratio:** `16:9` (`1920x1080`, `30 fps`)
- **Language:** English
- **Audio:** User-provided voiceover (automated dead-air/silence cutting + loudness normalization + timing JSON)
- **Deliverables:** Interactive HTML/SVG preview first → MP4 export once approved
- **Stack:** 100% free & open-source ([`FREE_STACK.md`](FREE_STACK.md))

## Repo Layout
- [`config/style-tokens.json`](config/style-tokens.json) — Approved character, palette, stroke, typography, and silence-cut defaults
- [`scripts/trim_and_time.py`](scripts/trim_and_time.py) — Cuts dead air with local `ffmpeg` and emits clean audio + timing JSON (optional `faster-whisper` word alignment)
- [`scripts/render_mp4.py`](scripts/render_mp4.py) — Muxes rendered PNG frames + cleaned voiceover into a YouTube-ready H.264/AAC MP4
- [`FREE_STACK.md`](FREE_STACK.md) — Verified free open-source GitHub tools (no paid APIs)

## Status
**Setup complete.** Waiting for the first topic/script and voiceover file before creating any video scenes or previews.
