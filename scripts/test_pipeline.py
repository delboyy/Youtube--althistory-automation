"""
Test Pipeline Script

Generates a short 3-minute test video locally without uploading to YouTube.
Tests all components: script generation, TTS, B-roll, music, video assembly, and thumbnail.
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scripts.topic_picker import pick_topic
from scripts.script_gen import generate_story
from scripts.tts import text_to_speech
from scripts.broll import fetch_broll_clips
from scripts.music import select_music_track, loop_music_to_duration, mix_audio
from scripts.video_edit import assemble_video
from scripts.thumbnail import generate_thumbnail
from scripts.metadata import generate_metadata
from scripts.utils.logger import setup_logger
from scripts.utils.helpers import ensure_dir, get_project_root


def generate_test_script(topic: dict, target_words: int = 450) -> str:
    """
    Generate a shorter test script (approximately 3 minutes when read).
    
    Args:
        topic: Topic dictionary
        target_words: Target word count (450 words ≈ 3 minutes)
        
    Returns:
        Shortened story script
    """
    # Generate full story first
    full_script = generate_story(topic)
    
    # Truncate to target word count
    words = full_script.split()
    if len(words) > target_words:
        truncated_words = words[:target_words]
        # Try to end at a sentence boundary
        script = ' '.join(truncated_words)
        # Find last period
        last_period = script.rfind('.')
        if last_period > len(script) * 0.8:  # If period is in last 20%, use it
            script = script[:last_period + 1]
        else:
            script = ' '.join(truncated_words) + '.'
    else:
        script = full_script
    
    return script


def main():
    """
    Test pipeline: Generate a 3-minute video locally without uploading.
    """
    # Set up logging
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("TEST MODE: Generating 3-minute test video")
    logger.info("=" * 60)
    
    project_root = get_project_root()
    test_id = "test_video"
    
    try:
        # PHASE 1: Topic Selection
        logger.info("PHASE 1: Selecting topic...")
        topic = pick_topic()
        logger.info(f"Selected topic: {topic['title']}")
        
        # PHASE 2: Script Generation (Shortened for test)
        logger.info("PHASE 2: Generating test story script (~450 words)...")
        story_script = generate_test_script(topic, target_words=450)
        word_count = len(story_script.split())
        logger.info(f"Generated script: {len(story_script)} characters, {word_count} words")
        
        # PHASE 3: Text-to-Speech
        logger.info("PHASE 3: Converting script to narration...")
        audio_dir = ensure_dir(project_root / "output" / "audio")
        narration_path = str(audio_dir / f"{test_id}_narration.mp3")
        text_to_speech(story_script, narration_path, voice="nova")
        logger.info(f"Narration saved: {narration_path}")
        
        # PHASE 4: B-Roll Acquisition (Fewer clips for test)
        logger.info("PHASE 4: Fetching B-roll clips (5 clips for test)...")
        broll_clips = fetch_broll_clips(topic, count=5)
        logger.info(f"Fetched {len(broll_clips)} B-roll clips")
        
        # PHASE 5: Music Selection and Mixing
        logger.info("PHASE 5: Selecting and mixing background music...")
        music_track = select_music_track(topic)
        if music_track:
            # Get actual narration duration
            import subprocess
            try:
                probe_result = subprocess.run(
                    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                     '-of', 'default=noprint_wrappers=1:nokey=1', narration_path],
                    capture_output=True,
                    text=True,
                    check=True
                )
                narration_duration = int(float(probe_result.stdout.strip()))
            except:
                narration_duration = 180  # Default 3 minutes
            
            looped_music_path = str(audio_dir / f"{test_id}_music_looped.mp3")
            loop_music_to_duration(music_track, narration_duration, looped_music_path)
            
            # Mix narration and music
            mixed_audio_path = str(audio_dir / f"{test_id}_mixed.mp3")
            mix_audio(narration_path, looped_music_path, mixed_audio_path)
            final_audio = mixed_audio_path
            logger.info(f"Mixed audio saved: {final_audio}")
        else:
            logger.warning("No music track found, using narration only")
            final_audio = narration_path
        
        # PHASE 6: Video Assembly (3 minutes = 180 seconds)
        logger.info("PHASE 6: Assembling test video (3 minutes)...")
        video_dir = ensure_dir(project_root / "output" / "videos")
        final_video_path = str(video_dir / f"{test_id}_final.mp4")
        assemble_video(broll_clips, final_audio, final_video_path, target_duration=180)
        logger.info(f"Video assembled: {final_video_path}")
        
        # PHASE 7: Thumbnail Generation
        logger.info("PHASE 7: Generating thumbnail...")
        thumbnail_dir = ensure_dir(project_root / "output" / "thumbnails")
        thumbnail_path = str(thumbnail_dir / f"{test_id}_thumbnail.jpg")
        
        # Generate metadata for thumbnail text
        metadata = generate_metadata(topic, story_script)
        logger.info(f"Generated metadata - Title: {metadata['title']}")
        logger.info(f"Thumbnail text: {metadata['thumbnail_text']}")
        
        # Generate thumbnail
        generate_thumbnail(final_video_path, thumbnail_path, metadata['thumbnail_text'])
        logger.info(f"Thumbnail generated: {thumbnail_path}")
        
        logger.info("=" * 60)
        logger.info("TEST COMPLETE!")
        logger.info("=" * 60)
        logger.info(f"Video: {final_video_path}")
        logger.info(f"Thumbnail: {thumbnail_path}")
        logger.info(f"Audio: {final_audio}")
        logger.info("=" * 60)
        logger.info("Review the outputs above. If everything looks good, run the full pipeline!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Test pipeline failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    main()

