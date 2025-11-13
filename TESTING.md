# Testing Guide

## Quick Start

### 1. Verify Environment Variables

First, check that all required API keys are set:

```powershell
# Activate virtual environment first
.venv\Scripts\Activate.ps1

# Check environment variables
python scripts/check_env.py
```

Required keys:
- `OPENAI_API_KEY` - For script generation and TTS
- `PEXELS_API_KEY` - For B-roll video fetching
- `PIXABAY_API_KEY` - Fallback for B-roll videos
- `YOUTUBE_CLIENT_ID` - YouTube OAuth (not needed for test)
- `YOUTUBE_CLIENT_SECRET` - YouTube OAuth (not needed for test)

### 2. Run 5-Minute Test Video

This generates a short test video locally **without uploading to YouTube**:

```powershell
# Make sure venv is activated
.venv\Scripts\Activate.ps1

# Run test pipeline
python scripts/test_pipeline.py
```

**What it does:**
- Selects a random topic
- Generates ~750 word story (≈5 minutes)
- Converts to narration using OpenAI TTS
- Fetches 5 B-roll clips from Pexels/Pixabay
- Mixes narration with background music (if available)
- Assembles 5-minute video with effects
- Generates thumbnail

**Outputs:**
- `output/videos/test_video_final.mp4` - Test video
- `output/thumbnails/test_video_thumbnail.jpg` - Thumbnail
- `output/audio/test_video_*.mp3` - Audio files

### 3. Test Thumbnail Generation Separately

If you want to test thumbnail generation on an existing video:

```powershell
python scripts/test_thumbnail.py
```

This will:
- Ask for a video file path (or use test video if available)
- Ask for thumbnail text
- Generate thumbnail with sepia, vignette, and text overlay

## Troubleshooting

### Missing Dependencies

If you get import errors, make sure venv is activated and dependencies are installed:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### FFmpeg Not Found

FFmpeg is required for video processing. Install it and ensure it's in your PATH:

- Windows: Download from https://ffmpeg.org/download.html
- Or use: `choco install ffmpeg` (if you have Chocolatey)

### No Music Tracks

Music is optional. If you don't have music files in `assets/music/`, the pipeline will use narration only.

### API Errors

- **OpenAI API**: Check your API key and account credits
- **Pexels/Pixabay**: Verify API keys are correct
- **B-roll fetching**: If one API fails, it will try the other automatically

## Expected Test Duration

- Script generation: ~30-60 seconds
- TTS conversion: ~2-5 minutes (depends on script length)
- B-roll fetching: ~1-2 minutes
- Video assembly: ~5-10 minutes (depends on system)
- Thumbnail: ~10-30 seconds

**Total: ~10-20 minutes** for a 5-minute test video

## Next Steps

Once the test video looks good:

1. Review the video quality, audio mixing, and thumbnail
2. Check logs in `output/logs/` for any warnings
3. Run full pipeline: `python scripts/generate_video.py` (30-minute video + upload)

