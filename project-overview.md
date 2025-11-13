# Project Overview: Alternate Histories for Sleep

## Project Goal
Build a fully automated YouTube channel backend that generates and uploads 30-minute alternate-history sleep stories daily.

## Channel Concept
**Channel Name:** "Alternate Histories for Sleep"

**Content Type:** Slow, calming 30-minute alternate-history narratives designed for sleep, background listening, or relaxation.

**Target Audience:** People interested in history, "what if" scenarios, who also want calm, slow-paced content for sleep or study.

## Technical Architecture

### Core Pipeline
1. **Topic Selection** → Pick from `Config/topics.json`
2. **Script Generation** → GPT-4o generates 3,500-4,500 word sleep story
3. **Text-to-Speech** → OpenAI TTS (Echo voice) converts script to narration
4. **B-Roll Acquisition** → Fetch 10-20 dark/atmospheric clips from Pexels/Pixabay
5. **Video Assembly** → FFmpeg/moviepy creates 30-minute 1080p video with:
   - Slow pans/zooms
   - 1-2s crossfades
   - Film grain overlay
   - Soft vignette
   - Ambient background music
6. **Thumbnail Generation** → Dark, gold-accented thumbnail with "WHAT IF..." text
7. **Metadata Generation** → SEO-optimized title, description, tags
8. **YouTube Upload** → Upload video + thumbnail, schedule for 21:00
9. **Logging & Cleanup** → Log everything, clean temporary files

### Project Structure
```
/alt_history_sleep/
├─ .env.example
├─ config/
│   ├─ topics.json
│   ├─ branding.json
│   ├─ youtube_defaults.json
├─ prompts/
│   ├─ alt_history_story.txt
│   ├─ metadata_prompt.txt
├─ scripts/
│   ├─ generate_video.py (main entrypoint)
│   ├─ topic_picker.py
│   ├─ script_gen.py
│   ├─ tts.py
│   ├─ broll.py
│   ├─ music.py
│   ├─ video_edit.py
│   ├─ thumbnail.py
│   ├─ metadata.py
│   ├─ uploader.py
│   └─ utils/
│       ├─ logger.py
│       ├─ helpers.py
├─ assets/
│   ├─ music/
│   ├─ fonts/
│   └─ overlays/
├─ output/
│   ├─ videos/
│   ├─ audio/
│   ├─ thumbnails/
│   └─ logs/
```

## Implementation Phases

### PHASE 1: Project Scaffolding ✅
- Create folder structure
- Create `__init__.py` files
- Create stub modules with docstrings

### PHASE 2: Core Engine
- Implement `topic_picker.py`
- Implement `script_gen.py` (using `prompts/alt_history_story.txt`)
- Implement `tts.py` (OpenAI TTS Echo voice)

### PHASE 3: Visual Pipeline
- Implement `broll.py` (Pexels/Pixabay fetcher + caching)
- Implement `music.py` (ambient track selection + loop logic)
- Implement `video_edit.py` (FFmpeg/moviepy assembly)

### PHASE 4: Post-Production
- Implement `thumbnail.py` (frame extraction + sepia/vignette + text)
- Implement `metadata.py` (SEO title, description, tags)

### PHASE 5: YouTube Integration
- Implement `uploader.py` (upload + schedule)

### PHASE 6: Main Orchestrator
- Implement `generate_video.py`
- Full test run with a single topic
- Ensure logs and cleanup work correctly

## Technology Stack

- **Python 3.10+**
- **OpenAI API** (GPT-4o for scripts, TTS for narration)
- **Pexels API** (primary B-roll source)
- **Pixabay API** (fallback B-roll source)
- **FFmpeg** (video processing)
- **moviepy** (Python video editing)
- **Pillow** (thumbnail generation)
- **google-api-python-client** (YouTube uploads)
- **python-dotenv** (environment variables)

## Environment Variables Required

```
OPENAI_API_KEY=sk_...
PEXELS_API_KEY=...
PIXABAY_API_KEY=...
YOUTUBE_CLIENT_ID=...
YOUTUBE_CLIENT_SECRET=...
```

## Output Specifications

- **Video:** 1920x1080, 30fps, H.264, ~30 minutes
- **Audio:** AAC, mixed narration + ambient music
- **Thumbnail:** 1280x720, dark theme, gold accents
- **Style:** Slow, calming, no sudden cuts, film grain, vignette

## Deployment

- Designed to run on Linux VPS
- Single entrypoint: `python scripts/generate_video.py`
- Cron job triggers daily execution
- All logs saved to `output/logs/`
- Temporary files cleaned after completion

