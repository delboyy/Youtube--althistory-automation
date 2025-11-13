"""
Topic Picker Module

Selects an alternate history topic from the topics.json configuration file.
Handles topic selection logic, tracking used topics, and ensuring variety.
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional


def load_topics(config_path: Optional[str] = None) -> list:
    """
    Load topics from the topics.json configuration file.
    
    Args:
        config_path: Optional path to topics.json. Defaults to Config/topics.json
        
    Returns:
        List of topic dictionaries
        
    Raises:
        FileNotFoundError: If topics.json doesn't exist
        json.JSONDecodeError: If topics.json is invalid
    """
    if config_path is None:
        # Get project root (scripts/topic_picker.py -> scripts -> project_root)
        script_file = Path(__file__).resolve()  # Get absolute path
        project_root = script_file.parent.parent  # Go up 2 levels: scripts -> project_root
        config_path = project_root / "Config" / "topics.json"
    
    with open(config_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get('topics', [])


def load_used_topics(used_topics_file: Optional[str] = None) -> set:
    """
    Load set of recently used topic IDs.
    
    Args:
        used_topics_file: Optional path to file tracking used topics
        
    Returns:
        Set of topic IDs that have been used recently
    """
    if used_topics_file is None:
        used_topics_file = Path(__file__).parent.parent.parent / "output" / "logs" / "used_topics.json"
    
    used_topics_file = Path(used_topics_file)
    
    if not used_topics_file.exists():
        return set()
    
    try:
        with open(used_topics_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Keep only last 30 used topics to allow rotation
            used_list = data.get('used_topics', [])
            return set(used_list[-30:])
    except (json.JSONDecodeError, KeyError):
        return set()


def save_used_topic(topic_id: str, used_topics_file: Optional[str] = None) -> None:
    """
    Save a topic ID to the used topics file.
    
    Args:
        topic_id: ID of the topic that was used
        used_topics_file: Optional path to file tracking used topics
    """
    if used_topics_file is None:
        used_topics_file = Path(__file__).parent.parent.parent / "output" / "logs" / "used_topics.json"
    
    used_topics_file = Path(used_topics_file)
    used_topics_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Load existing used topics
    used_topics = load_used_topics(str(used_topics_file))
    used_topics.add(topic_id)
    
    # Convert to list and keep only last 30
    used_list = list(used_topics)[-30:]
    
    # Save back to file
    with open(used_topics_file, 'w', encoding='utf-8') as f:
        json.dump({'used_topics': used_list}, f, indent=2)


def pick_topic(config_path: Optional[str] = None, used_topics_file: Optional[str] = None) -> Dict:
    """
    Pick a topic from the available topics, avoiding recently used ones.
    
    Args:
        config_path: Optional path to topics.json
        used_topics_file: Optional path to file tracking used topics
        
    Returns:
        Dictionary containing topic information (id, title, short_pitch, era, tags)
        
    Raises:
        ValueError: If no topics are available
    """
    topics = load_topics(config_path)
    
    if not topics:
        raise ValueError("No topics available in topics.json")
    
    # Load recently used topics
    used_topic_ids = load_used_topics(used_topics_file)
    
    # Filter out recently used topics
    available_topics = [t for t in topics if t.get('id') not in used_topic_ids]
    
    # If all topics have been used recently, reset and use all topics
    if not available_topics:
        available_topics = topics
    
    # Pick a random topic from available ones
    import random
    selected_topic = random.choice(available_topics)
    
    # Mark this topic as used
    save_used_topic(selected_topic['id'], used_topics_file)
    
    return selected_topic


if __name__ == "__main__":
    # Test the topic picker
    topic = pick_topic()
    print(f"Selected topic: {topic['title']}")
    print(f"Description: {topic['short_pitch']}")

