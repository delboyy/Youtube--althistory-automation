"""
YouTube Uploader Module

Handles video upload to YouTube using Google API.
Manages OAuth authentication, video upload, thumbnail attachment,
and scheduled publishing.
"""

import os
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def get_credentials(client_id: Optional[str] = None, client_secret: Optional[str] = None,
                   token_file: Optional[str] = None) -> 'google.oauth2.credentials.Credentials':
    """
    Get OAuth credentials for YouTube API.
    Handles token refresh and storage.
    
    Args:
        client_id: Optional YouTube client ID (defaults to YOUTUBE_CLIENT_ID env var)
        client_secret: Optional YouTube client secret (defaults to YOUTUBE_CLIENT_SECRET env var)
        token_file: Optional path to token file (defaults to credentials/youtube_token.json)
        
    Returns:
        OAuth credentials object
        
    Raises:
        ValueError: If credentials are missing
        Exception: If authentication fails
    """
    if client_id is None:
        client_id = os.getenv('YOUTUBE_CLIENT_ID')
    if client_secret is None:
        client_secret = os.getenv('YOUTUBE_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        raise ValueError("YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET must be set in environment variables")
    
    if token_file is None:
        token_file = Path(__file__).parent.parent.parent / "credentials" / "youtube_token.json"
    
    token_file = Path(token_file)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    
    SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
    creds = None
    
    # Load existing token if available
    if token_file.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
        except Exception:
            pass
    
    # If there are no (valid) credentials available, request authorization
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # Refresh the token
            creds.refresh(Request())
        else:
            # Create OAuth flow from client ID and secret
            from google_auth_oauthlib.flow import Flow
            from google.oauth2 import client
            
            # Create flow from client credentials
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": ["http://localhost:8080/"]
                    }
                },
                scopes=SCOPES,
                redirect_uri="http://localhost:8080/"
            )
            
            # Get authorization URL
            auth_url, _ = flow.authorization_url(prompt='consent')
            
            print(f"\nPlease visit this URL to authorize the application:")
            print(auth_url)
            print("\nAfter authorization, you will be redirected to a localhost URL.")
            print("Copy the full redirect URL and paste it here:")
            
            # For automated systems, you might want to use a local server
            # For now, we'll use manual copy-paste
            redirect_response = input("Enter the full redirect URL: ")
            
            # Extract authorization code from redirect URL
            flow.fetch_token(authorization_response=redirect_response)
            creds = flow.credentials
        
        # Save credentials for next run
        with open(token_file, 'w') as token:
            token.write(creds.to_json())
    
    return creds


def authenticate_youtube(client_id: Optional[str] = None, client_secret: Optional[str] = None):
    """
    Authenticate with YouTube Data API v3 and return service object.
    
    Args:
        client_id: Optional YouTube client ID (defaults to YOUTUBE_CLIENT_ID env var)
        client_secret: Optional YouTube client secret (defaults to YOUTUBE_CLIENT_SECRET env var)
        
    Returns:
        Authenticated YouTube service object
        
    Raises:
        ValueError: If credentials are missing
        Exception: If authentication fails
    """
    from googleapiclient.discovery import build
    
    creds = get_credentials(client_id, client_secret)
    youtube = build('youtube', 'v3', credentials=creds)
    return youtube


def calculate_schedule_time(schedule_time_str: str) -> Optional[str]:
    """
    Calculate ISO 8601 datetime string for scheduled publish time.
    
    Args:
        schedule_time_str: Time string in format "HH:MM" (e.g., "21:00")
        
    Returns:
        ISO 8601 datetime string, or None if invalid
    """
    if not schedule_time_str:
        return None
    
    try:
        from datetime import datetime, timedelta
        import pytz
        
        # Parse time string
        hour, minute = map(int, schedule_time_str.split(':'))
        
        # Get current date/time in UTC
        now_utc = datetime.now(pytz.UTC)
        
        # Assume schedule_time is in local timezone, convert to UTC
        # For simplicity, we'll use UTC and let user specify UTC time
        # Or use a default timezone (you can configure this)
        local_tz = pytz.timezone('UTC')  # Default to UTC, can be configured
        
        # Create scheduled time for today in local timezone
        local_now = datetime.now(local_tz)
        scheduled_local = local_now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        # If time has passed today, schedule for tomorrow
        if scheduled_local <= local_now:
            scheduled_local += timedelta(days=1)
        
        # Convert to UTC
        scheduled_utc = scheduled_local.astimezone(pytz.UTC)
        
        # Convert to ISO 8601 format (required by YouTube API)
        return scheduled_utc.isoformat()
    
    except Exception as e:
        # Log error but don't fail
        return None


def upload_video(video_path: str, metadata: Dict, thumbnail_path: Optional[str] = None,
                schedule_time: Optional[str] = None, privacy_status: str = "unlisted",
                category_id: str = "27") -> str:
    """
    Upload video to YouTube with metadata, thumbnail, and optional scheduling.
    
    Args:
        video_path: Path to video file
        metadata: Dictionary with title, description, tags
        thumbnail_path: Optional path to thumbnail image
        schedule_time: Optional scheduled publish time (e.g., "21:00")
        privacy_status: Privacy status ("public", "unlisted", "private")
        category_id: YouTube category ID (default: "27" for Education)
        
    Returns:
        YouTube video ID
        
    Raises:
        FileNotFoundError: If video file doesn't exist
        Exception: If upload fails
    """
    if not Path(video_path).exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    
    if thumbnail_path and not Path(thumbnail_path).exists():
        raise FileNotFoundError(f"Thumbnail file not found: {thumbnail_path}")
    
    youtube = authenticate_youtube()
    
    from googleapiclient.http import MediaFileUpload
    from googleapiclient.errors import HttpError
    
    # Prepare video metadata
    body = {
        'snippet': {
            'title': metadata.get('title', 'Untitled Video'),
            'description': metadata.get('description', ''),
            'tags': metadata.get('tags', []),
            'categoryId': category_id
        },
        'status': {
            'privacyStatus': privacy_status
        }
    }
    
    # Add scheduled publish time if provided
    if schedule_time and privacy_status == 'private':
        scheduled_datetime = calculate_schedule_time(schedule_time)
        if scheduled_datetime:
            body['status']['publishAt'] = scheduled_datetime
            body['status']['privacyStatus'] = 'private'  # Must be private for scheduled
    
    try:
        # Upload video
        media = MediaFileUpload(
            video_path,
            chunksize=-1,
            resumable=True,
            mimetype='video/*'
        )
        
        # Insert video
        insert_request = youtube.videos().insert(
            part=','.join(body.keys()),
            body=body,
            media_body=media
        )
        
        # Execute upload with progress tracking
        response = None
        while response is None:
            status, response = insert_request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                print(f"Upload progress: {progress}%")
        
        video_id = response['id']
        print(f"Video uploaded successfully! Video ID: {video_id}")
        
        # Upload thumbnail if provided
        if thumbnail_path:
            try:
                youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=MediaFileUpload(thumbnail_path)
                ).execute()
                print(f"Thumbnail uploaded successfully!")
            except HttpError as e:
                print(f"Warning: Thumbnail upload failed: {e}")
                # Don't fail the whole operation if thumbnail fails
        
        return video_id
    
    except HttpError as e:
        error_details = e.error_details[0] if e.error_details else {}
        error_message = error_details.get('message', str(e))
        raise Exception(f"YouTube upload failed: {error_message}")
    except Exception as e:
        raise Exception(f"Video upload failed: {str(e)}")


if __name__ == "__main__":
    # Test upload
    test_metadata = {
        'title': 'Test Video',
        'description': 'Test description',
        'tags': ['test']
    }
    video_id = upload_video("output/videos/final.mp4", test_metadata, "output/thumbnails/test.jpg")
    print(f"Uploaded video ID: {video_id}")

