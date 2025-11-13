"""
B-Roll Acquisition Module

Fetches dark, atmospheric video clips from Pexels and Pixabay APIs.
Handles API calls, video downloading, caching, and fallback logic.
"""

import os
from pathlib import Path
from typing import List, Optional, Dict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def search_pexels(query: str, api_key: Optional[str] = None, per_page: int = 20) -> List[Dict]:
    """
    Search for videos on Pexels API.
    
    Args:
        query: Search query (e.g., "dark atmospheric landscape")
        api_key: Optional Pexels API key (defaults to PEXELS_API_KEY env var)
        per_page: Number of results per page
        
    Returns:
        List of video dictionaries with download URLs
        
    Raises:
        ValueError: If API key is missing
        Exception: If API call fails
    """
    if api_key is None:
        api_key = os.getenv('PEXELS_API_KEY')
    
    if not api_key:
        raise ValueError("PEXELS_API_KEY not found in environment variables")
    
    import requests
    
    headers = {"Authorization": api_key}
    url = "https://api.pexels.com/videos/search"
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": "landscape",  # Prefer landscape for video
        "size": "large"  # Get higher quality videos
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get('videos', [])
    except requests.exceptions.RequestException as e:
        raise Exception(f"Pexels API request failed: {str(e)}")


def search_pixabay(query: str, api_key: Optional[str] = None, per_page: int = 20) -> List[Dict]:
    """
    Search for videos on Pixabay API (fallback).
    
    Args:
        query: Search query
        api_key: Optional Pixabay API key (defaults to PIXABAY_API_KEY env var)
        per_page: Number of results per page
        
    Returns:
        List of video dictionaries with download URLs
        
    Raises:
        ValueError: If API key is missing
        Exception: If API call fails
    """
    if api_key is None:
        api_key = os.getenv('PIXABAY_API_KEY')
    
    if not api_key:
        raise ValueError("PIXABAY_API_KEY not found in environment variables")
    
    import requests
    
    url = "https://pixabay.com/api/videos/"
    params = {
        "key": api_key,
        "q": query,
        "per_page": per_page,
        "video_type": "film",  # Prefer film/video content
        "min_width": 1280,  # Minimum HD quality
        "safesearch": "true"
    }
    
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get('hits', [])
    except requests.exceptions.RequestException as e:
        raise Exception(f"Pixabay API request failed: {str(e)}")


def download_video(video_url: str, output_path: str) -> str:
    """
    Download a video from a URL.
    
    Args:
        video_url: URL of the video to download
        output_path: Path where video will be saved
        
    Returns:
        Path to downloaded video file
        
    Raises:
        Exception: If download fails
    """
    import requests
    
    try:
        response = requests.get(video_url, stream=True, timeout=60)
        response.raise_for_status()
        
        # Ensure output directory exists
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Download in chunks
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        return output_path
    except requests.exceptions.RequestException as e:
        raise Exception(f"Video download failed: {str(e)}")


def get_best_video_url(video_data: Dict, source: str = "pexels") -> Optional[str]:
    """
    Extract the best quality video URL from API response.
    
    Args:
        video_data: Video data dictionary from API
        source: Source API ("pexels" or "pixabay")
        
    Returns:
        Best quality video URL, or None if not found
    """
    if source == "pexels":
        # Pexels provides video files array with different qualities
        video_files = video_data.get('video_files', [])
        if not video_files:
            return None
        
        # Prefer HD quality (1080p or closest)
        # Sort by width descending
        video_files.sort(key=lambda x: x.get('width', 0), reverse=True)
        
        # Look for 1080p first, then 720p, then largest available
        for video_file in video_files:
            if video_file.get('width', 0) >= 1920:
                return video_file.get('link')
        
        # Return highest quality available
        return video_files[0].get('link')
    
    elif source == "pixabay":
        # Pixabay provides videos object with different qualities
        videos = video_data.get('videos', {})
        if not videos:
            return None
        
        # Prefer large, then medium, then small
        for quality in ['large', 'medium', 'small']:
            if quality in videos:
                return videos[quality].get('url')
        
        return None
    
    return None


def fetch_broll_clips(topic: Dict, count: int = 15, output_dir: Optional[str] = None) -> List[str]:
    """
    Fetch B-roll clips for a given topic.
    Tries Pexels first, falls back to Pixabay if needed.
    
    Args:
        topic: Topic dictionary with tags and era
        count: Number of clips to fetch (10-20)
        output_dir: Directory to save clips (defaults to output/videos/broll/)
        
    Returns:
        List of paths to downloaded video clips
        
    Raises:
        Exception: If unable to fetch sufficient clips
    """
    if output_dir is None:
        output_dir = Path(__file__).parent.parent.parent / "output" / "videos" / "broll"
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Build search queries from topic tags and era
    # Add "dark", "atmospheric", "moody" modifiers for sleep-friendly content
    queries = []
    base_modifiers = ["dark", "atmospheric", "moody", "calm"]
    
    for tag in topic.get('tags', [])[:3]:
        for modifier in base_modifiers[:2]:  # Use first 2 modifiers
            queries.append(f"{modifier} {tag}")
    
    queries.append(f"dark atmospheric {topic.get('era', '')}")
    queries.append(f"moody {topic.get('era', '')} landscape")
    
    clips = []
    seen_video_ids = set()  # Avoid duplicates
    
    for query in queries:
        if len(clips) >= count:
            break
        
        # Try Pexels first
        try:
            pexels_results = search_pexels(query, per_page=min(count * 2, 20))
            for video in pexels_results:
                if len(clips) >= count:
                    break
                
                video_id = video.get('id')
                if video_id in seen_video_ids:
                    continue
                
                video_url = get_best_video_url(video, source="pexels")
                if video_url:
                    try:
                        clip_path = str(output_dir / f"pexels_{video_id}.mp4")
                        download_video(video_url, clip_path)
                        clips.append(clip_path)
                        seen_video_ids.add(video_id)
                    except Exception as e:
                        # Skip this video if download fails
                        continue
        
        except Exception as e:
            # Fallback to Pixabay
            try:
                pixabay_results = search_pixabay(query, per_page=min(count * 2, 20))
                for video in pixabay_results:
                    if len(clips) >= count:
                        break
                    
                    video_id = video.get('id')
                    if video_id in seen_video_ids:
                        continue
                    
                    video_url = get_best_video_url(video, source="pixabay")
                    if video_url:
                        try:
                            clip_path = str(output_dir / f"pixabay_{video_id}.mp4")
                            download_video(video_url, clip_path)
                            clips.append(clip_path)
                            seen_video_ids.add(video_id)
                        except Exception as e:
                            # Skip this video if download fails
                            continue
            
            except Exception as e:
                # Continue to next query if this one fails
                continue
    
    # Minimum clip requirement (flexible for test mode)
    min_clips = 5 if count <= 5 else 10
    if len(clips) < min_clips:
        raise Exception(f"Only fetched {len(clips)} clips, need at least {min_clips}. Check API keys and internet connection.")
    
    return clips


if __name__ == "__main__":
    # Test B-roll fetching
    test_topic = {
        'title': 'What If Rome Never Fell?',
        'tags': ['rome', 'empire', 'europe'],
        'era': 'Antiquity'
    }
    clips = fetch_broll_clips(test_topic, count=5)
    print(f"Fetched {len(clips)} clips")

