"""
Thumbnail Generation Module

Creates dark, gold-accented thumbnails with "WHAT IF..." text.
Handles frame extraction, sepia overlay, vignette, and text rendering.
"""

import os
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image, ImageDraw, ImageFont


def extract_frame(video_path: str, output_path: str, timestamp: float = 0.0) -> str:
    """
    Extract a frame from video at specified timestamp using FFmpeg.
    
    Args:
        video_path: Path to video file
        output_path: Path where frame will be saved
        timestamp: Timestamp in seconds
        
    Returns:
        Path to extracted frame image
        
    Raises:
        FileNotFoundError: If video doesn't exist
        Exception: If extraction fails
    """
    if not Path(video_path).exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    import subprocess
    
    # Ensure output directory exists
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        subprocess.run(
            [
                'ffmpeg',
                '-ss', str(timestamp),
                '-i', video_path,
                '-vframes', '1',
                '-q:v', '2',  # High quality
                '-y', output_path
            ],
            check=True,
            capture_output=True
        )
        return output_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Frame extraction failed: {e.stderr.decode() if e.stderr else str(e)}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")


def apply_sepia_overlay(image_path: str, output_path: str, strength: float = 0.6) -> str:
    """
    Apply sepia tone overlay to image using Pillow.
    
    Args:
        image_path: Path to input image
        output_path: Path where processed image will be saved
        strength: Sepia strength (0.0-1.0)
        
    Returns:
        Path to processed image
        
    Raises:
        FileNotFoundError: If image doesn't exist
        Exception: If processing fails
    """
    if not Path(image_path).exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    from PIL import Image, ImageEnhance
    
    img = Image.open(image_path)
    
    # Convert to RGB if needed
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Apply sepia tone
    # Sepia formula: R = 0.393*R + 0.769*G + 0.189*B
    #                G = 0.349*R + 0.686*G + 0.168*B
    #                B = 0.272*R + 0.534*G + 0.131*B
    pixels = img.load()
    width, height = img.size
    
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            
            # Apply sepia transformation
            tr = int(0.393 * r + 0.769 * g + 0.189 * b)
            tg = int(0.349 * r + 0.686 * g + 0.168 * b)
            tb = int(0.272 * r + 0.534 * g + 0.131 * b)
            
            # Blend with original based on strength
            r = int(r * (1 - strength) + tr * strength)
            g = int(g * (1 - strength) + tg * strength)
            b = int(b * (1 - strength) + tb * strength)
            
            # Clamp values
            r = min(255, max(0, r))
            g = min(255, max(0, g))
            b = min(255, max(0, b))
            
            pixels[x, y] = (r, g, b)
    
    # Apply slight contrast enhancement for sepia effect
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.1)
    
    img.save(output_path, quality=95)
    return output_path


def apply_vignette_to_image(image_path: str, output_path: str, strength: float = 0.7) -> str:
    """
    Apply vignette effect to image using Pillow.
    
    Args:
        image_path: Path to input image
        output_path: Path where processed image will be saved
        strength: Vignette strength (0.0-1.0)
        
    Returns:
        Path to processed image
        
    Raises:
        FileNotFoundError: If image doesn't exist
        Exception: If processing fails
    """
    if not Path(image_path).exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    from PIL import Image, ImageFilter
    import math
    
    img = Image.open(image_path)
    
    # Convert to RGB if needed
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    width, height = img.size
    center_x, center_y = width / 2, height / 2
    max_distance = math.sqrt(center_x**2 + center_y**2)
    
    # Create vignette overlay
    vignette = Image.new('L', (width, height), 255)
    pixels_vig = vignette.load()
    
    for y in range(height):
        for x in range(width):
            # Calculate distance from center
            distance = math.sqrt((x - center_x)**2 + (y - center_y)**2)
            
            # Normalize distance (0 to 1)
            normalized_distance = min(1.0, distance / max_distance)
            
            # Apply vignette curve (more pronounced at edges)
            vignette_value = 1.0 - (normalized_distance ** 2) * strength
            
            # Convert to 0-255 range
            pixels_vig[x, y] = int(vignette_value * 255)
    
    # Apply slight blur to vignette for smoothness
    vignette = vignette.filter(ImageFilter.GaussianBlur(radius=width * 0.1))
    
    # Apply vignette to image
    img_vignette = Image.new('RGB', (width, height))
    pixels_img = img.load()
    pixels_vig = vignette.load()
    
    for y in range(height):
        for x in range(width):
            r, g, b = pixels_img[x, y]
            vig = pixels_vig[x, y] / 255.0
            
            # Darken edges based on vignette
            r = int(r * vig)
            g = int(g * vig)
            b = int(b * vig)
            
            pixels_img[x, y] = (r, g, b)
    
    img.save(output_path, quality=95)
    return output_path


def add_text_overlay(image_path: str, output_path: str, text: str,
                    font_path: Optional[str] = None, font_size: int = 120,
                    position: str = "center_lower_third", color: str = "#D4AF37",
                    outline_color: str = "#000000", outline_width: int = 3) -> str:
    """
    Add text overlay to thumbnail image using Pillow.
    
    Args:
        image_path: Path to base image
        output_path: Path where thumbnail will be saved
        text: Text to overlay (e.g., "WHAT IF ROME LIVED")
        font_path: Path to font file (defaults to system font)
        font_size: Font size in pixels
        position: Text position ("center_lower_third", "center", etc.)
        color: Text color (hex)
        outline_color: Text outline color (hex)
        outline_width: Outline width in pixels
        
    Returns:
        Path to thumbnail image
        
    Raises:
        FileNotFoundError: If image doesn't exist
        Exception: If text overlay fails
    """
    if not Path(image_path).exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    from PIL import ImageFont
    
    img = Image.open(image_path)
    
    # Convert to RGB if needed
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    draw = ImageDraw.Draw(img)
    
    # Load font
    try:
        if font_path and Path(font_path).exists():
            font = ImageFont.truetype(font_path, font_size)
        else:
            # Try to find a bold system font
            try:
                # Windows
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                try:
                    # Linux/Mac
                    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
                except:
                    # Fallback to default
                    font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    # Calculate text bounding box
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    img_width, img_height = img.size
    
    # Calculate position
    if position == "center_lower_third":
        x = (img_width - text_width) // 2
        y = img_height - (img_height // 3) - (text_height // 2)
    elif position == "center":
        x = (img_width - text_width) // 2
        y = (img_height - text_height) // 2
    else:
        x = (img_width - text_width) // 2
        y = img_height - (img_height // 3) - (text_height // 2)
    
    # Draw outline (shadow effect)
    for adj_x in range(-outline_width, outline_width + 1):
        for adj_y in range(-outline_width, outline_width + 1):
            if adj_x != 0 or adj_y != 0:
                draw.text((x + adj_x, y + adj_y), text, font=font, fill=outline_color)
    
    # Draw main text
    draw.text((x, y), text, font=font, fill=color)
    
    img.save(output_path, quality=95)
    return output_path


def generate_thumbnail(video_path: str, output_path: str, thumbnail_text: str,
                      branding_config: Optional[dict] = None) -> str:
    """
    Generate complete thumbnail from video frame.
    Extracts frame, applies sepia and vignette, then adds text overlay.
    
    Args:
        video_path: Path to video file
        output_path: Path where thumbnail will be saved
        thumbnail_text: Text to overlay (e.g., "WHAT IF ROME LIVED")
        branding_config: Optional branding configuration dict
        
    Returns:
        Path to generated thumbnail
        
    Raises:
        FileNotFoundError: If video doesn't exist
        Exception: If thumbnail generation fails
    """
    if not Path(video_path).exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    # Load branding config if provided
    if branding_config is None:
        script_file = Path(__file__).resolve()
        project_root = script_file.parent.parent
        branding_config_path = project_root / "Config" / "branding.json"
        if branding_config_path.exists():
            import json
            with open(branding_config_path, 'r') as f:
                branding_config = json.load(f)
    
    # Get thumbnail settings from branding config
    thumbnail_config = branding_config.get('thumbnail', {}) if branding_config else {}
    sepia_strength = thumbnail_config.get('apply_sepia_overlay', True) and 0.6 or 0.0
    vignette_strength = thumbnail_config.get('use_vignette', True) and 0.7 or 0.0
    
    # Get text styling from branding config
    text_color = branding_config.get('colors', {}).get('accent_gold', '#D4AF37') if branding_config else '#D4AF37'
    font_size = thumbnail_config.get('title_font_size', 120)
    position = thumbnail_config.get('title_position', 'center_lower_third')
    outline_width = thumbnail_config.get('text_outline', {}).get('width', 3) if thumbnail_config else 3
    
    # Try to find font file
    font_path = None
    if branding_config:
        fonts_dir = Path(__file__).parent.parent.parent / "assets" / "fonts"
        font_name = thumbnail_config.get('title_font', 'Cinzel-Bold.ttf')
        font_path = fonts_dir / font_name
        if not font_path.exists():
            font_path = None
    
    # Ensure output directory exists
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create temporary file paths
    temp_dir = output_dir / "temp_thumb"
    temp_dir.mkdir(exist_ok=True)
    
    try:
        # Extract frame (use 10% into video for better composition)
        import subprocess
        probe_result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', video_path],
            capture_output=True,
            text=True
        )
        if probe_result.returncode == 0:
            video_duration = float(probe_result.stdout.strip())
            frame_timestamp = video_duration * 0.1  # 10% into video
        else:
            frame_timestamp = 5.0  # Default
        
        frame_path = str(temp_dir / "frame.jpg")
        extract_frame(video_path, frame_path, frame_timestamp)
        
        # Resize to thumbnail dimensions (1280x720)
        img = Image.open(frame_path)
        thumbnail_size = (1280, 720)
        img = img.resize(thumbnail_size, Image.Resampling.LANCZOS)
        frame_path_resized = str(temp_dir / "frame_resized.jpg")
        img.save(frame_path_resized, quality=95)
        
        current_path = frame_path_resized
        
        # Apply sepia if enabled
        if sepia_strength > 0:
            sepia_path = str(temp_dir / "sepia.jpg")
            apply_sepia_overlay(current_path, sepia_path, strength=sepia_strength)
            current_path = sepia_path
        
        # Apply vignette if enabled
        if vignette_strength > 0:
            vignette_path = str(temp_dir / "vignette.jpg")
            apply_vignette_to_image(current_path, vignette_path, strength=vignette_strength)
            current_path = vignette_path
        
        # Add text overlay
        add_text_overlay(
            current_path,
            output_path,
            thumbnail_text,
            font_path=str(font_path) if font_path else None,
            font_size=font_size,
            position=position,
            color=text_color,
            outline_color="#000000",
            outline_width=outline_width
        )
        
        return output_path
    
    finally:
        # Clean up temporary files
        import shutil
        if temp_dir.exists():
            shutil.rmtree(temp_dir)


if __name__ == "__main__":
    # Test thumbnail generation
    test_video = "output/videos/final.mp4"
    thumbnail = generate_thumbnail(test_video, "output/thumbnails/test.jpg", "WHAT IF ROME LIVED")
    print(f"Thumbnail generated: {thumbnail}")

