# Free Open-Source Stack (Zero Paid APIs)

All recommended tools below are free, open-source GitHub repositories verified via `gh`. We do **not** rely on paid TTS, paid video APIs, or proprietary editors.

| Tool / Repo | License | Purpose in This Studio | Install / Usage |
|---|---|---|---|
| **[FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg)** | LGPL / GPL (custom repo header) | Silence detection, dead-air trimming, `-16 LUFS` loudness normalization, and `1080p` H.264/AAC MP4 export | **Installed locally** (`ffmpeg 6.1.1`) |
| **[WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor)** | The Unlicense | Optional CLI alternative for automated jump-cuts / dead-sound removal | `pip install auto-editor` |
| **[SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)** | MIT License | Optional local speech-to-text & word-level timestamps for tight caption/animation sync | `pip install faster-whisper` |
| **[m-bain/whisperX](https://github.com/m-bain/whisperX)** | BSD 2-Clause License | Optional forced word-level timestamp alignment for extra-precise cue points | `pip install whisperx` |
| **[motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas)** | MIT License | Optional TypeScript programmatic 2D vector animation framework | `npm init @motion-canvas@latest` |

## Current Setup Status
- **Installed right now:** `ffmpeg 6.1.1`, Python 3.12 (`Pillow`), Node.js 22, GitHub CLI (`gh`).
- **Deferred until needed:** `auto-editor`, `faster-whisper`, `whisperX`, and `motion-canvas` will only be installed if your topic/voiceover workflow needs them (keeping the workspace lightweight).
- **No external API keys required** because voiceover audio is user-supplied.
