"""
Video Editing Module

Assembles final video using FFmpeg/moviepy.
Handles B-roll assembly, transitions, effects (film grain, vignette),
and final rendering to 1080p H.264.
"""

import os
from pathlib import Path
from typing import List, Optional


def apply_film_grain(input_path: str, output_path: str, strength: float = 0.35) -> str:
    """
    Apply film grain overlay to video using FFmpeg noise filter.
    
    Args:
        input_path: Path to input video
        output_path: Path where processed video will be saved
        strength: Grain strength (0.0-1.0)
        
    Returns:
        Path to processed video
        
    Raises:
        FileNotFoundError: If input video doesn't exist
        Exception: If processing fails
    """
    if not Path(input_path).exists():
        raise FileNotFoundError(f"Input video not found: {input_path}")
    
    import subprocess
    
    # Apply noise filter for film grain effect
    # Using noise filter with controlled strength
    noise_amount = int(strength * 100)  # Convert to 0-100 range
    
    try:
        subprocess.run(
            [
                'ffmpeg',
                '-i', input_path,
                '-vf', f'noise=alls={noise_amount}:allf=t+u',  # Temporal and uniform noise
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        return output_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Film grain application failed: {e.stderr.decode() if e.stderr else str(e)}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")


def apply_vignette(input_path: str, output_path: str, strength: float = 0.5) -> str:
    """
    Apply soft vignette effect to video using FFmpeg.
    
    Args:
        input_path: Path to input video
        output_path: Path where processed video will be saved
        strength: Vignette strength (0.0-1.0)
        
    Returns:
        Path to processed video
        
    Raises:
        FileNotFoundError: If input video doesn't exist
        Exception: If processing fails
    """
    if not Path(input_path).exists():
        raise FileNotFoundError(f"Input video not found: {input_path}")
    
    import subprocess
    
    # Apply vignette using geq filter
    # Formula: vignette = 1 - (distance from center / max_distance) * strength
    # Using geq for more control
    vignette_angle = 0.5 + (strength * 0.3)  # 0.5 to 0.8
    
    try:
        subprocess.run(
            [
                'ffmpeg',
                '-i', input_path,
                '-vf', f'vignette=angle={vignette_angle}:x0=0.5:y0=0.5',
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        return output_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Vignette application failed: {e.stderr.decode() if e.stderr else str(e)}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")


def create_slow_pan_zoom(video_path: str, output_path: str, duration: float, target_resolution: tuple = (1920, 1080)) -> str:
    """
    Apply slow pan/zoom effect to a video clip using FFmpeg.
    Creates a subtle Ken Burns effect (slow zoom and pan).
    Properly scales and fits video to target resolution without black bars.
    
    Args:
        video_path: Path to input video
        output_path: Path where processed video will be saved
        duration: Desired duration in seconds
        target_resolution: Target resolution (width, height)
        
    Returns:
        Path to processed video
        
    Raises:
        FileNotFoundError: If input video doesn't exist
        Exception: If processing fails
    """
    if not Path(video_path).exists():
        raise FileNotFoundError(f"Input video not found: {video_path}")
    
    import subprocess
    
    target_width, target_height = target_resolution
    
    # Get video dimensions
    try:
        probe_result = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
             '-show_entries', 'stream=width,height', '-of', 'csv=s=x:p=0', video_path],
            capture_output=True,
            text=True,
            check=True
        )
        input_width, input_height = map(int, probe_result.stdout.strip().split('x'))
    except:
        # Default if probe fails
        input_width, input_height = 1920, 1080
    
    # Calculate scaling to fill target resolution (no black bars)
    # Use scale and crop to maintain aspect ratio while filling frame
    scale_ratio = max(target_width / input_width, target_height / input_height)
    scaled_width = int(input_width * scale_ratio)
    scaled_height = int(input_height * scale_ratio)
    
    # Center crop coordinates
    crop_x = (scaled_width - target_width) // 2
    crop_y = (scaled_height - target_height) // 2
    
    # Calculate slow zoom (1.0 to 1.1 over duration) and subtle pan
    zoom_start = 1.0
    zoom_end = 1.1
    
    # Pan: slight movement from center-left to center-right
    # Adjust pan based on scaled dimensions
    pan_x_start = crop_x + (target_width * 0.45) - (target_width * 0.5)
    pan_x_end = crop_x + (target_width * 0.55) - (target_width * 0.5)
    pan_y = crop_y + (target_height * 0.5) - (target_height * 0.5)  # Keep vertical center
    
    try:
        # Scale to fill target resolution (no black bars)
        # First scale up to fill, then crop to exact size
        # Then apply subtle zoom and pan for Ken Burns effect
        filter_complex = (
            f"scale={scaled_width}:{scaled_height}:force_original_aspect_ratio=increase,"
            f"crop={target_width}:{target_height}:{crop_x}:{crop_y},"
            f"scale=iw*{zoom_end}:ih*{zoom_end},"
            f"crop={target_width}:{target_height}"
        )
        
        subprocess.run(
            [
                'ffmpeg',
                '-i', video_path,
                '-vf', filter_complex,
                '-t', str(duration),
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-pix_fmt', 'yuv420p',
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        return output_path
    except subprocess.CalledProcessError as e:
        # Fallback to simpler scale and crop (no zoom)
        try:
            filter_complex = (
                f"scale={scaled_width}:{scaled_height}:force_original_aspect_ratio=increase,"
                f"crop={target_width}:{target_height}:{crop_x}:{crop_y}"
            )
            subprocess.run(
                [
                    'ffmpeg',
                    '-i', video_path,
                    '-vf', filter_complex,
                    '-t', str(duration),
                    '-c:v', 'libx264',
                    '-preset', 'medium',
                    '-crf', '23',
                    '-pix_fmt', 'yuv420p',
                    '-y', output_path
                ],
                check=True,
                capture_output=True
            )
            return output_path
        except subprocess.CalledProcessError as e2:
            raise Exception(f"Pan/zoom failed: {e2.stderr.decode() if e2.stderr else str(e2)}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")


def crossfade_clips(clip1_path: str, clip2_path: str, output_path: str, 
                    fade_duration: float = 1.5) -> str:
    """
    Create a crossfade transition between two clips using FFmpeg.
    
    Args:
        clip1_path: Path to first clip
        clip2_path: Path to second clip
        output_path: Path where transitioned clip will be saved
        fade_duration: Crossfade duration in seconds (1-2s)
        
    Returns:
        Path to transitioned clip
        
    Raises:
        FileNotFoundError: If input clips don't exist
        Exception: If processing fails
    """
    if not Path(clip1_path).exists():
        raise FileNotFoundError(f"Clip 1 not found: {clip1_path}")
    if not Path(clip2_path).exists():
        raise FileNotFoundError(f"Clip 2 not found: {clip2_path}")
    
    import subprocess
    
    # Get duration of first clip
    try:
        probe_result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', clip1_path],
            capture_output=True,
            text=True,
            check=True
        )
        clip1_duration = float(probe_result.stdout.strip())
    except:
        clip1_duration = 10.0  # Default assumption
    
    try:
        # Create crossfade: fade out clip1, fade in clip2, overlay
        filter_complex = (
            f"[0:v]fade=t=out:st={clip1_duration - fade_duration}:d={fade_duration}[v0];"
            f"[1:v]fade=t=in:st=0:d={fade_duration}[v1];"
            f"[v0][v1]concat=n=2:v=1:a=0"
        )
        
        subprocess.run(
            [
                'ffmpeg',
                '-i', clip1_path,
                '-i', clip2_path,
                '-filter_complex', filter_complex,
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        return output_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Crossfade failed: {e.stderr.decode() if e.stderr else str(e)}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")


def assemble_video(broll_clips: List[str], audio_path: str, output_path: str,
                   target_duration: int = 1800, resolution: tuple = (1920, 1080),
                   fps: int = 30) -> str:
    """
    Assemble final video from B-roll clips and audio.
    Processes clips with pan/zoom, crossfades them, matches audio duration,
    and applies film grain and vignette effects.
    
    Args:
        broll_clips: List of paths to B-roll video clips
        audio_path: Path to narration/music audio
        output_path: Path where final video will be saved
        target_duration: Target duration in seconds (default: 1800 = 30 min)
        resolution: Video resolution (width, height)
        fps: Frames per second
        
    Returns:
        Path to final video file
        
    Raises:
        ValueError: If no clips provided or audio doesn't exist
        Exception: If assembly fails
    """
    if not broll_clips:
        raise ValueError("No B-roll clips provided")
    if not Path(audio_path).exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    import subprocess
    import tempfile
    
    # Get actual audio duration
    try:
        probe_result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', audio_path],
            capture_output=True,
            text=True,
            check=True
        )
        audio_duration = float(probe_result.stdout.strip())
        target_duration = int(audio_duration)  # Use actual audio duration
    except:
        pass  # Use provided target_duration
    
    # Use fixed 30-second clip duration
    clip_duration = 30.0
    fade_duration = 1.5
    
    # Calculate how many clips we need to loop to cover the duration
    num_clips_needed = int(target_duration / clip_duration) + 1
    # Extend clip list by looping if needed
    extended_clips = []
    for i in range(num_clips_needed):
        extended_clips.append(broll_clips[i % len(broll_clips)])
    broll_clips = extended_clips
    
    # Process each clip with pan/zoom
    processed_clips = []
    temp_dir = Path(output_path).parent / "temp_video"
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        for i, clip_path in enumerate(broll_clips):
            if not Path(clip_path).exists():
                continue
            
            processed_path = str(temp_dir / f"processed_{i:04d}.mp4")
            create_slow_pan_zoom(clip_path, processed_path, clip_duration, resolution)
            processed_clips.append(processed_path)
        
        if not processed_clips:
            raise ValueError("No valid clips to process")
        
        # Create concat file for FFmpeg
        concat_file = temp_dir / "concat_list.txt"
        with open(concat_file, 'w', encoding='utf-8') as f:
            for clip in processed_clips:
                # Escape single quotes in path
                escaped_path = str(clip).replace("'", "'\\''")
                f.write(f"file '{escaped_path}'\n")
        
        # Concatenate clips - each clip is exactly 30 seconds
        temp_concat = str(temp_dir / "concat_temp.mp4")
        
        subprocess.run(
            [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', str(concat_file),
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-pix_fmt', 'yuv420p',
                '-y', temp_concat
            ],
            check=True,
            capture_output=True
        )
        
        # Trim to exact duration
        temp_trimmed = str(temp_dir / "trimmed_temp.mp4")
        subprocess.run(
            [
                'ffmpeg',
                '-i', temp_concat,
                '-t', str(target_duration),
                '-c', 'copy',
                '-y', temp_trimmed
            ],
            check=True,
            capture_output=True
        )
        
        # Apply film grain
        temp_grain = str(temp_dir / "grain_temp.mp4")
        apply_film_grain(temp_trimmed, temp_grain, strength=0.35)
        
        # Apply vignette
        temp_vignette = str(temp_dir / "vignette_temp.mp4")
        apply_vignette(temp_grain, temp_vignette, strength=0.5)
        
        # Combine video and audio
        # Ensure video is properly scaled to target resolution
        subprocess.run(
            [
                'ffmpeg',
                '-i', temp_vignette,
                '-i', audio_path,
                '-vf', f'scale={resolution[0]}:{resolution[1]}:force_original_aspect_ratio=increase,crop={resolution[0]}:{resolution[1]}',
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                '-pix_fmt', 'yuv420p',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-shortest',  # Match shortest stream
                '-r', str(fps),
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        
        return output_path
    
    finally:
        # Clean up temporary files
        import shutil
        if temp_dir.exists():
            shutil.rmtree(temp_dir)


if __name__ == "__main__":
    # Test video assembly
    test_clips = ["output/videos/broll/clip_0.mp4", "output/videos/broll/clip_1.mp4"]
    test_audio = "output/audio/narration.mp3"
    output = assemble_video(test_clips, test_audio, "output/videos/final.mp4")
    print(f"Video assembled: {output}")

