YouTube Meditation Automation — Python pipeline (Local XTTS + FFmpeg)

Overview
- Purpose: Fully-local Python pipeline to generate guided meditation videos: generate script (OpenAI) → synthesize voice (local XTTS) → looped background video + music → final render (exact duration) ready for upload.
- This repo runs entirely with Python tools; n8n is not required or used.

What’s here
- `scripts/generate_render.py` — end-to-end local generator (OpenAI → XTTS → concat → FFmpeg render).
- `scripts/xtts_server.py` — FastAPI local XTTS server (Coqui TTS) used by the generator.
- `scripts/setup_xtts_env.ps1` — PowerShell helper to create and populate a venv (Windows).
- `loop.mp4`, `music.mp3` — example assets used by the FFmpeg render (replace with your own licensed assets).
- `Output/` — generated voice and video outputs (gitignored by default).
- `requirements-xtts-base.txt` — pinned TTS dependencies for the venv.

Quick start — local (Windows)
1) Create & activate venv and install dependencies (PowerShell):
   .\scripts\setup_xtts_env.ps1
   # Activate the venv after creation:
   .venv\Scripts\Activate.ps1

2) Add credentials and options in `.env` at repo root (or export as env vars):
   OPENAI_API_KEY=sk_...
   XTTS_HOST=127.0.0.1
   XTTS_PORT=7861

3) Start the local XTTS server (in the activated venv):
   python scripts/xtts_server.py
   Wait until `/health` shows the model is loaded.

4) Generate a 60s test video (example):
   python scripts/generate_render.py --topic "breathing" --duration 60 --audience all --outcome n/a --out output/shorts_60s.mp4

What the generator does
- Requests a guided script from OpenAI (using `OPENAI_API_KEY`).
- Splits the script into TTS-friendly chunks and calls `http://{XTTS_HOST}:{XTTS_PORT}/tts` for each chunk.
- Concatenates the returned WAV chunks and pads silence if needed to reach the exact requested duration.
- Uses FFmpeg to loop the background `loop.mp4` and `music.mp3` inputs and mixes voice + music into the final MP4. Audio is encoded as AAC for broad compatibility.

Rendering longer videos
- To render 10-minute videos, pass `--duration 600` to `generate_render.py`. Expect longer processing time and higher CPU/VRAM/memory needs for TTS model inference. Consider using GPU or batching.

YouTube upload (optional)
- The pipeline does not include an uploader by default. I can add `scripts/upload_youtube.py` that uses Google OAuth to upload the produced MP4 once you want to automate uploads.

Environment and troubleshooting
- Use the provided `scripts/setup_xtts_env.ps1` to build a compatible venv; it pins NumPy/Numba and TTS versions. If you get import errors (numba/NumPy mismatch), re-create the venv using the script.
- If `.env` keys appear missing, the generator loads `.env` automatically; ensure `OPENAI_API_KEY` is present there or exported in your shell.
- If music drops out, the generator mixes compressed music and voice together so both remain present; tweak `scripts/generate_render.py` filter_complex if you want different ducking or volume.

Repository hygiene
- `.gitignore` excludes `.venv/`, `node_modules/`, `Output/`, `tmp_tts/`, `*.env`, `*.mp3`, and `*.mp4` to avoid committing generated media or secrets.

Next steps I can do for you
- Run `generate_render.py` locally and return exact durations/preview frames.
- Add an optional `upload_youtube.py` and walk you through OAuth client setup.
- Initialize a git repo here and push to a remote if you provide the repo URL and credentials.

If you want a tailored README section (e.g., developer notes, CI, or Dockerfile), tell me which and I’ll add it.
