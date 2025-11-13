"""
Main Video Generation Orchestrator

End-to-end pipeline for generating and uploading alternate history sleep videos.
This is the main entrypoint that coordinates all modules.
"""

import sys
import os
from pathlib import Path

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
from scripts.metadata import generate_metadata, load_youtube_defaults
from scripts.uploader import upload_video
from scripts.utils.logger import setup_logger
from scripts.utils.helpers import ensure_dir, cleanup_temp_files, get_project_root


def main():
    """
    Main orchestration function for video generation pipeline.
    """
    # Set up logging
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("Starting Alternate History Sleep Video Generation")
    logger.info("=" * 60)
    
    project_root = get_project_root()
    temp_files = []
    
    try:
        # PHASE 1: Topic Selection
        logger.info("PHASE 1: Selecting topic...")
        topic = pick_topic()
        logger.info(f"Selected topic: {topic['title']}")
        
        # PHASE 2: Script Generation
        logger.info("PHASE 2: Generating story script...")
        story_script = generate_story(topic)
        word_count = len(story_script.split())
        logger.info(f"Generated script: {len(story_script)} characters, {word_count} words")
        
        # PHASE 3: Text-to-Speech
        logger.info("PHASE 3: Converting script to narration...")
        audio_dir = ensure_dir(project_root / "output" / "audio")
        narration_path = str(audio_dir / f"{topic['id']}_narration.mp3")
        text_to_speech(story_script, narration_path, voice="nova")
        logger.info(f"Narration saved: {narration_path}")
        temp_files.append(narration_path)
        
        # PHASE 4: B-Roll Acquisition
        logger.info("PHASE 4: Fetching B-roll clips...")
        broll_clips = fetch_broll_clips(topic, count=15)
        logger.info(f"Fetched {len(broll_clips)} B-roll clips")
        temp_files.extend(broll_clips)
        
        # PHASE 5: Music Selection and Mixing
        logger.info("PHASE 5: Selecting and mixing background music...")
        music_track = select_music_track(topic)
        if music_track:
            # Get actual narration duration for accurate music looping
            import subprocess
            try:
                probe_result = subprocess.run(
                    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                     '-of', 'default=noprint_wrappers=1:nokey=1', narration_path],
                    capture_output=True,
                    text=True,
                    check=True
                )
                estimated_duration = int(float(probe_result.stdout.strip()))
            except:
                # Fallback: estimate from word count (150 words per minute)
                estimated_duration = int((word_count / 150) * 60)  # seconds
            
            looped_music_path = str(audio_dir / f"{topic['id']}_music_looped.mp3")
            loop_music_to_duration(music_track, estimated_duration, looped_music_path)
            temp_files.append(looped_music_path)
            
            # Mix narration and music
            mixed_audio_path = str(audio_dir / f"{topic['id']}_mixed.mp3")
            mix_audio(narration_path, looped_music_path, mixed_audio_path)
            temp_files.append(mixed_audio_path)
            final_audio = mixed_audio_path
        else:
            logger.warning("No music track found, using narration only")
            final_audio = narration_path
        
        # PHASE 6: Video Assembly
        logger.info("PHASE 6: Assembling video...")
        video_dir = ensure_dir(project_root / "output" / "videos")
        final_video_path = str(video_dir / f"{topic['id']}_final.mp4")
        assemble_video(broll_clips, final_audio, final_video_path, target_duration=1800)
        logger.info(f"Video assembled: {final_video_path}")
        
        # PHASE 7: Thumbnail Generation
        logger.info("PHASE 7: Generating thumbnail...")
        thumbnail_dir = ensure_dir(project_root / "output" / "thumbnails")
        thumbnail_path = str(thumbnail_dir / f"{topic['id']}_thumbnail.jpg")
        
        # Generate metadata first to get thumbnail text
        metadata = generate_metadata(topic, story_script)
        generate_thumbnail(final_video_path, thumbnail_path, metadata['thumbnail_text'])
        logger.info(f"Thumbnail generated: {thumbnail_path}")
        
        # PHASE 8: YouTube Upload
        logger.info("PHASE 8: Uploading to YouTube...")
        youtube_defaults = load_youtube_defaults()
        schedule_time = os.getenv('YOUTUBE_SCHEDULE_TIME', '21:00')
        privacy_status = os.getenv('YOUTUBE_PRIVACY_STATUS', 'unlisted')
        
        video_id = upload_video(
            final_video_path,
            metadata,
            thumbnail_path,
            schedule_time=schedule_time,
            privacy_status=privacy_status
        )
        logger.info(f"Video uploaded successfully! YouTube ID: {video_id}")
        
        logger.info("=" * 60)
        logger.info("Video generation pipeline completed successfully!")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        raise
    
    finally:
        # Cleanup temporary files (keep final outputs)
        logger.info("Cleaning up temporary files...")
        try:
            # Keep final outputs: video, thumbnail, mixed audio
            final_outputs = []
            if 'final_video_path' in locals():
                final_outputs.append(final_video_path)
            if 'thumbnail_path' in locals():
                final_outputs.append(thumbnail_path)
            if 'final_audio' in locals() and 'mixed_audio_path' in locals():
                final_outputs.append(mixed_audio_path)
            
            # Remove only temporary files, not final outputs
            files_to_remove = [f for f in temp_files if f not in final_outputs]
            cleanup_temp_files(files_to_remove)
            logger.info(f"Cleaned up {len(files_to_remove)} temporary files")
        except Exception as e:
            logger.warning(f"Cleanup warning: {str(e)}")
        
        logger.info("Cleanup complete")


if __name__ == "__main__":
    main()

