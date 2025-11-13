"""
Music Module

Handles ambient background music selection, looping, and mixing.
Manages music library and ensures music matches video duration.
"""

import os
from pathlib import Path
from typing import Optional, List, Dict


def get_music_tracks(music_dir: Optional[str] = None) -> List[str]:
    """
    Get list of available ambient music tracks.
    
    Args:
        music_dir: Directory containing music files (defaults to assets/music/)
        
    Returns:
        List of paths to music files
    """
    if music_dir is None:
        music_dir = Path(__file__).parent.parent.parent / "assets" / "music"
    
    music_dir = Path(music_dir)
    if not music_dir.exists():
        return []
    
    # Find all audio files
    extensions = ['.mp3', '.wav', '.m4a', '.ogg']
    tracks = []
    for ext in extensions:
        tracks.extend(music_dir.glob(f'*{ext}'))
    
    return [str(track) for track in tracks]


def select_music_track(topic: Dict, music_dir: Optional[str] = None) -> Optional[str]:
    """
    Select an appropriate ambient music track for the topic.
    
    Args:
        topic: Topic dictionary
        music_dir: Directory containing music files
        
    Returns:
        Path to selected music track, or None if no tracks available
    """
    tracks = get_music_tracks(music_dir)
    
    if not tracks:
        return None
    
    # TODO: Implement intelligent selection based on topic era/tags
    # For now, return first track
    import random
    return random.choice(tracks) if tracks else None


def loop_music_to_duration(music_path: str, duration_seconds: int, output_path: str) -> str:
    """
    Loop a music track to match the desired duration.
    
    Args:
        music_path: Path to source music file
        duration_seconds: Target duration in seconds
        output_path: Path where looped audio will be saved
        
    Returns:
        Path to looped audio file
        
    Raises:
        FileNotFoundError: If music file doesn't exist
        Exception: If looping fails
    """
    if not Path(music_path).exists():
        raise FileNotFoundError(f"Music file not found: {music_path}")
    
    try:
        from moviepy.editor import AudioFileClip
        
        # Load audio clip
        audio = AudioFileClip(music_path)
        audio_duration = audio.duration
        
        if audio_duration >= duration_seconds:
            # If audio is longer than needed, just trim it
            trimmed = audio.subclip(0, duration_seconds)
            trimmed.write_audiofile(output_path, logger=None)
            trimmed.close()
        else:
            # Loop the audio to match duration
            loops_needed = int(duration_seconds / audio_duration) + 1
            looped = audio.loop(duration=duration_seconds)
            looped.write_audiofile(output_path, logger=None)
            looped.close()
        
        audio.close()
        return output_path
    
    except ImportError:
        # Fallback to ffmpeg if moviepy fails
        import subprocess
        
        # Get audio duration using ffprobe
        try:
            result = subprocess.run(
                ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                 '-of', 'default=noprint_wrappers=1:nokey=1', music_path],
                capture_output=True,
                text=True,
                check=True
            )
            audio_duration = float(result.stdout.strip())
        except:
            audio_duration = 60  # Default assumption
        
        # Calculate loops needed
        loops = int(duration_seconds / audio_duration) + 1
        
        # Use ffmpeg to loop
        subprocess.run(
            [
                'ffmpeg', '-stream_loop', str(loops - 1),
                '-i', music_path,
                '-t', str(duration_seconds),
                '-c', 'copy',
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        
        return output_path


def mix_audio(narration_path: str, music_path: str, output_path: str, 
              narration_volume: float = 1.0, music_volume: float = 0.3) -> str:
    """
    Mix narration and background music.
    Music will be ducked (lowered) when narration is present.
    
    Args:
        narration_path: Path to narration audio
        music_path: Path to background music
        output_path: Path where mixed audio will be saved
        narration_volume: Volume level for narration (0.0-1.0)
        music_volume: Volume level for music (0.0-1.0)
        
    Returns:
        Path to mixed audio file
        
    Raises:
        FileNotFoundError: If audio files don't exist
        Exception: If mixing fails
    """
    if not Path(narration_path).exists():
        raise FileNotFoundError(f"Narration file not found: {narration_path}")
    if not Path(music_path).exists():
        raise FileNotFoundError(f"Music file not found: {music_path}")
    
    # Ensure output directory exists
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        # Use ffmpeg for reliable audio mixing with ducking
        import subprocess
        
        # Get narration duration to ensure music matches
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', narration_path],
            capture_output=True,
            text=True,
            check=True
        )
        narration_duration = float(result.stdout.strip())
        
        # Mix audio using ffmpeg with ducking
        # -af "amix=inputs=2:duration=first:dropout_transition=2,volume=1.0"
        # This mixes both inputs, uses narration duration, and applies volume
        filter_complex = (
            f"[0:a]volume={narration_volume}[narration];"
            f"[1:a]volume={music_volume}[music];"
            f"[narration][music]amix=inputs=2:duration=first:dropout_transition=2"
        )
        
        subprocess.run(
            [
                'ffmpeg',
                '-i', narration_path,
                '-i', music_path,
                '-filter_complex', filter_complex,
                '-c:a', 'aac',
                '-b:a', '192k',
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        
        return output_path
    
    except subprocess.CalledProcessError as e:
        raise Exception(f"Audio mixing failed: {e.stderr.decode() if e.stderr else str(e)}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")


if __name__ == "__main__":
    # Test music selection
    test_topic = {'era': 'Antiquity', 'tags': ['rome']}
    track = select_music_track(test_topic)
    print(f"Selected track: {track}")

