# Stickman Explainer Studio

Setup & production repository for **16:9 English stickman explainer videos** (clean white background, thick black outlines, flat-colored shirt torso, expressive comic faces — **no mascot**).

## Locked-In Specs
- **Aspect ratio:** `16:9` (`1920x1080`, `30 fps`, animated on twos `15 Hz`)
- **Language:** English
- **Audio:** User-provided voiceover (automated dead-air/silence cutting + loudness normalization + timing JSON)
- **Deliverables:** Interactive HTML/SVG preview first → MP4 export once approved
- **Stack:** 100% free & open-source ([`FREE_STACK.md`](FREE_STACK.md))

## Episode #1 — Every Weird New Year Tradition Explained (94s)
- [`docs/STYLE_AND_MOTION_STUDY.md`](docs/STYLE_AND_MOTION_STUDY.md) — Pre-production study of Bendia & explainer-niche frame architecture and stickman rigging/motion rules
- [`data/new_year_traditions_script.json`](data/new_year_traditions_script.json) — Researched 12-scene script covering 10 global traditions + bonus recap, with full voiceover script lines & beat timing
- [`preview/new_year_traditions.html`](preview/new_year_traditions.html) — Self-contained interactive 16:9 studio preview (also exposes deterministic `window.__renderAtTime(t)` for export)

## Repo Layout & Pipeline
- [`config/style-tokens.json`](config/style-tokens.json) — Approved character, palette, stroke, typography, and silence-cut defaults
- [`scripts/trim_and_time.py`](scripts/trim_and_time.py) — Cuts dead air with local `ffmpeg` and emits clean audio + timing JSON (optional `faster-whisper` word alignment)
- [`scripts/render_html_to_mp4.py`](scripts/render_html_to_mp4.py) — Streams crisp `1920x1080` PNG keyframes from headless Chrome (Playwright) straight into `ffmpeg` H.264/AAC MP4
- [`scripts/render_mp4.py`](scripts/render_mp4.py) — Muxes an existing PNG frame sequence + cleaned voiceover into MP4
- [`FREE_STACK.md`](FREE_STACK.md) — Verified free open-source GitHub tools (no paid APIs)

## Adding Your Voiceover to Episode #1
```bash
# 1. Cut dead air & normalize to -16 LUFS
python3 scripts/trim_and_time.py your_voiceover.wav --out-dir build

# 2. Re-export 1080p MP4 synced with cleaned audio
python3 scripts/render_html_to_mp4.py preview/new_year_traditions.html \
  --audio build/your_voiceover_clean.wav \
  --out build/new_year_traditions_final.mp4
```
