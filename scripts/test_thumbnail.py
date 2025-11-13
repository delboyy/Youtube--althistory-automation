"""
Thumbnail Test Script

Tests thumbnail generation independently using an existing video file or generates a test frame.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from scripts.thumbnail import generate_thumbnail, extract_frame
from scripts.utils.logger import setup_logger
from scripts.utils.helpers import get_project_root


def main():
    """
    Test thumbnail generation.
    """
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("THUMBNAIL TEST")
    logger.info("=" * 60)
    
    project_root = get_project_root()
    
    # Check if test video exists
    test_video = project_root / "output" / "videos" / "test_video_final.mp4"
    
    if not test_video.exists():
        logger.warning(f"Test video not found: {test_video}")
        logger.info("Please run test_pipeline.py first to generate a test video.")
        logger.info("Or provide a path to an existing video file.")
        
        # Ask for video path
        video_path = input("Enter path to video file (or press Enter to exit): ").strip()
        if not video_path:
            return
        test_video = Path(video_path)
        if not test_video.exists():
            logger.error(f"Video file not found: {test_video}")
            return
    else:
        logger.info(f"Using test video: {test_video}")
    
    # Test thumbnail text
    thumbnail_text = input("Enter thumbnail text (or press Enter for default): ").strip()
    if not thumbnail_text:
        thumbnail_text = "WHAT IF ROME LIVED"
    
    # Generate thumbnail
    thumbnail_dir = project_root / "output" / "thumbnails"
    thumbnail_dir.mkdir(parents=True, exist_ok=True)
    thumbnail_path = thumbnail_dir / "test_thumbnail.jpg"
    
    try:
        logger.info("Generating thumbnail...")
        generate_thumbnail(
            str(test_video),
            str(thumbnail_path),
            thumbnail_text
        )
        logger.info("=" * 60)
        logger.info("THUMBNAIL GENERATED SUCCESSFULLY!")
        logger.info(f"Thumbnail saved to: {thumbnail_path}")
        logger.info("=" * 60)
        
        # Also test frame extraction
        logger.info("\nTesting frame extraction...")
        frame_path = thumbnail_dir / "test_frame.jpg"
        extract_frame(str(test_video), str(frame_path), timestamp=5.0)
        logger.info(f"Test frame extracted to: {frame_path}")
        
    except Exception as e:
        logger.error(f"Thumbnail generation failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    main()

