"""
Text-to-Speech Module

Converts story scripts to narration using OpenAI TTS API (Echo voice).
Handles text chunking, API calls, and audio file generation.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def chunk_text(text: str, max_chunk_length: int = 4000) -> list:
    """
    Split text into chunks suitable for TTS API calls.
    Attempts to break at sentence boundaries to maintain natural speech flow.
    
    Args:
        text: Full story text
        max_chunk_length: Maximum characters per chunk (default: 4000 for OpenAI TTS)
        
    Returns:
        List of text chunks
    """
    chunks = []
    sentences = text.split('. ')
    current_chunk = ""
    
    for sentence in sentences:
        # Add period back if it's not the last sentence
        sentence_with_period = sentence + '. '
        
        # Check if adding this sentence would exceed the limit
        if len(current_chunk) + len(sentence_with_period) <= max_chunk_length:
            current_chunk += sentence_with_period
        else:
            # Save current chunk if it has content
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            
            # If a single sentence is too long, split it at word boundaries
            if len(sentence) > max_chunk_length:
                words = sentence.split()
                temp_chunk = ""
                for word in words:
                    if len(temp_chunk) + len(word) + 1 <= max_chunk_length:
                        temp_chunk += word + " "
                    else:
                        if temp_chunk.strip():
                            chunks.append(temp_chunk.strip() + ".")
                        temp_chunk = word + " "
                current_chunk = temp_chunk
            else:
                current_chunk = sentence_with_period
    
    # Add remaining chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks


def concatenate_audio_files(audio_files: list, output_path: str) -> str:
    """
    Concatenate multiple audio files into one using ffmpeg.
    
    Args:
        audio_files: List of paths to audio files to concatenate
        output_path: Path where concatenated audio will be saved
        
    Returns:
        Path to concatenated audio file
    """
    if not audio_files:
        raise ValueError("No audio files to concatenate")
    
    if len(audio_files) == 1:
        # If only one file, just copy it
        import shutil
        shutil.copy(audio_files[0], output_path)
        return output_path
    
    # Create a temporary file list for ffmpeg
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        for audio_file in audio_files:
            # Escape single quotes and write file path
            escaped_path = audio_file.replace("'", "'\\''")
            f.write(f"file '{escaped_path}'\n")
        concat_list_path = f.name
    
    try:
        # Use ffmpeg to concatenate
        import subprocess
        subprocess.run(
            [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_list_path,
                '-c', 'copy',
                '-y',  # Overwrite output file
                output_path
            ],
            check=True,
            capture_output=True
        )
    except subprocess.CalledProcessError as e:
        raise Exception(f"FFmpeg concatenation failed: {e.stderr.decode()}")
    except FileNotFoundError:
        raise Exception("FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.")
    finally:
        # Clean up temp file
        if os.path.exists(concat_list_path):
            os.remove(concat_list_path)
    
    return output_path


def text_to_speech(text: str, output_path: str, api_key: Optional[str] = None, voice: str = "nova") -> str:
    """
    Convert text to speech using OpenAI TTS API.
    
    Args:
        text: Story text to convert
        output_path: Path where audio file will be saved
        api_key: Optional OpenAI API key (defaults to OPENAI_API_KEY env var)
        voice: Voice to use (default: "nova")
        
    Returns:
        Path to generated audio file
        
    Raises:
        ValueError: If API key is missing
        Exception: If TTS API call fails
    """
    if api_key is None:
        api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables")
    
    # Ensure output directory exists
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Chunk the text (OpenAI TTS has a 4096 character limit per request)
    chunks = chunk_text(text, max_chunk_length=4000)
    
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    
    # Generate audio for each chunk
    audio_files = []
    temp_dir = output_dir / "temp_tts"
    temp_dir.mkdir(exist_ok=True)
    
    try:
        for i, chunk in enumerate(chunks):
            chunk_path = str(temp_dir / f"chunk_{i:04d}.mp3")
            
            # Generate speech for this chunk
            response = client.audio.speech.create(
                model="tts-1",  # Use tts-1 for better quality (or tts-1-hd for highest quality)
                voice=voice,
                input=chunk,
                speed=0.9  # Slightly slower for sleep-friendly pacing
            )
            
            # Save chunk to file
            response.stream_to_file(chunk_path)
            audio_files.append(chunk_path)
        
        # Concatenate all chunks into final audio file
        concatenate_audio_files(audio_files, output_path)
        
    finally:
        # Clean up temporary chunk files
        for audio_file in audio_files:
            if os.path.exists(audio_file):
                os.remove(audio_file)
        # Remove temp directory if empty
        try:
            temp_dir.rmdir()
        except OSError:
            pass
    
    return output_path


if __name__ == "__main__":
    # Test TTS
    test_text = "This is a test of the text-to-speech system. It should generate calm, soothing narration."
    output = text_to_speech(test_text, "output/audio/test.mp3")
    print(f"Audio saved to: {output}")

