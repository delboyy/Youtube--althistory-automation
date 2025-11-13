"""
Metadata Generation Module

Generates SEO-optimized YouTube metadata (title, description, tags)
using OpenAI GPT-5 based on the story script and topic.
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def load_metadata_prompt(prompt_path: Optional[str] = None) -> str:
    """
    Load the metadata generation prompt template.
    
    Args:
        prompt_path: Optional path to metadata_prompt.txt
        
    Returns:
        Prompt template as string
    """
    if prompt_path is None:
        script_file = Path(__file__).resolve()
        project_root = script_file.parent.parent
        prompt_path = project_root / "Config" / "metadata-prompt.txt"
    
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()


def load_youtube_defaults(config_path: Optional[str] = None) -> Dict:
    """
    Load YouTube default settings from config.
    
    Args:
        config_path: Optional path to youtube-defaults.json
        
    Returns:
        Dictionary with default YouTube settings
    """
    if config_path is None:
        script_file = Path(__file__).resolve()
        project_root = script_file.parent.parent
        config_path = project_root / "Config" / "youtube-defaults.json"
    
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_metadata(topic: Dict, story_script: str, api_key: Optional[str] = None) -> Dict:
    """
    Generate YouTube metadata using OpenAI GPT-5.
    
    Args:
        topic: Topic dictionary
        story_script: Full story script text
        api_key: Optional OpenAI API key (defaults to OPENAI_API_KEY env var)
        
    Returns:
        Dictionary with keys: title, description, tags, thumbnail_text
        
    Raises:
        ValueError: If API key is missing
        Exception: If OpenAI API call fails
    """
    if api_key is None:
        api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables")
    
    # Load prompt template
    prompt_template = load_metadata_prompt()
    
    # Load YouTube defaults for base tags
    youtube_defaults = load_youtube_defaults()
    base_tags = youtube_defaults.get('base_hashtags', [])
    
    # Fill in template variables
    prompt = prompt_template.replace('{{TOPIC_TITLE}}', topic.get('title', ''))
    # Truncate story script to fit in prompt (keep first 2000 chars)
    story_preview = story_script[:2000] + "..." if len(story_script) > 2000 else story_script
    prompt = prompt.replace('{{STORY_SCRIPT}}', story_preview)
    prompt = prompt.replace('{{KEYWORDS}}', ', '.join(topic.get('tags', [])))
    
    # Implement OpenAI API call
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    
    try:
        response = client.chat.completions.create(
            model="gpt-5",
            messages=[
                {
                    "role": "system",
                    "content": "You are an SEO-focused YouTube copywriter specializing in calm, alternate history sleep content. Always return valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"}
        )
        
        metadata = json.loads(response.choices[0].message.content)
        
        # Validate and enhance metadata
        # Ensure title is within YouTube limits (100 chars)
        if len(metadata.get('title', '')) > 100:
            metadata['title'] = metadata['title'][:97] + "..."
        
        # Combine base tags with topic-specific tags
        topic_tags = metadata.get('tags', [])
        # Remove duplicates and limit to 25 tags (YouTube limit)
        all_tags = list(dict.fromkeys(base_tags + topic_tags))[:25]
        metadata['tags'] = all_tags
        
        # Ensure thumbnail text is short and uppercase
        if 'thumbnail_text' not in metadata or not metadata['thumbnail_text']:
            # Generate from title
            thumbnail_text = topic.get('title', '').upper()
            # Remove "WHAT IF" prefix if present, keep it short
            if thumbnail_text.startswith('WHAT IF '):
                thumbnail_text = thumbnail_text[8:]  # Remove "WHAT IF "
            # Limit to 5 words
            words = thumbnail_text.split()[:5]
            metadata['thumbnail_text'] = ' '.join(words)
        else:
            # Ensure it's uppercase and short
            metadata['thumbnail_text'] = metadata['thumbnail_text'].upper()[:30]
        
        # Enhance description with YouTube defaults footer
        description = metadata.get('description', '')
        footer_lines = youtube_defaults.get('default_footer', [])
        if footer_lines:
            description += '\n\n' + '\n'.join(footer_lines)
        
        metadata['description'] = description
        
        return metadata
    
    except json.JSONDecodeError as e:
        # Fallback if JSON parsing fails
        raise Exception(f"Failed to parse metadata JSON: {str(e)}")
    except Exception as e:
        raise Exception(f"Metadata generation failed: {str(e)}")


if __name__ == "__main__":
    # Test metadata generation
    test_topic = {
        'title': 'What If Rome Never Fell?',
        'short_pitch': 'Explore a world where the Western Roman Empire survives.',
        'tags': ['rome', 'empire', 'europe']
    }
    test_script = "In this alternate timeline, the Western Roman Empire never fell..."
    metadata = generate_metadata(test_topic, test_script)
    print(f"Generated metadata: {json.dumps(metadata, indent=2)}")

