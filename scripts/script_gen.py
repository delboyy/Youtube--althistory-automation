"""
Script Generation Module

Generates alternate history sleep story scripts using OpenAI GPT-5.
Uses an embedded sleep-friendly prompt template and generates
3,500-4,500 word calming narratives.
"""

import os
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def load_story_prompt(prompt_path: Optional[str] = None) -> str:
    """
    Get the story generation prompt template.
    
    Returns:
        Prompt template as string
    """
    return """You are a calm, vivid, emotionally rich alternate history narrator.

Your job is to write a sleep-friendly, long-form alternate history story designed to help the listener relax, feel transported, and drift into restful sleep. The story must feel immersive, emotionally warm, richly described, and historically imaginative — but without sudden conflict or adrenaline.

TARGET:

- Length: 3,500–4,500 words

- Tone: Soft, slow, reflective, slightly poetic

- Pacing: ~100–115 words per minute if spoken aloud

- Style: Mix of sensory storytelling, plausible geopolitics, and personal-level vignettes

- Purpose: Induce sleep while keeping listener gently engaged

TOPIC:

Write a fictional story based on the scenario:  

"What if {{TOPIC_TITLE}}?"

Use this context to shape your world:  

{{TOPIC_DESCRIPTION}}

Historical era: {{ERA}}  

Tags/keywords: {{TAGS}}

STRUCTURE:

Begin with a soft opening — speak directly to the listener in a calm tone.  

Example:  

"Tonight, let us wander into a world where things unfolded just a little differently…"

Then gradually build the alternate timeline.

MUST INCLUDE:

- A vivid point of divergence (the event that altered history)

- Smooth unfolding of consequences (political, cultural, technological)

- Rich sensory details (weather, clothes, architecture, daily life)

- Emotional undercurrents (regret, wonder, quiet pride, nostalgia)

- At least one "ground-level" story (a character's life in this world)

- Time progression (how the world evolves over decades/centuries)

- Reassuring metaphors (ripples, soft winds, turning pages, moonlight, tides)

DO NOT:

- Include violence, graphic war, or distressing events

- Use overly energetic or fast-paced narration

- End abruptly — gently wind down toward rest

ENDING FORMAT:

Close with a calm, meditative reflection on this world.  

Use soft affirmations and imagery that soothe the listener to sleep.  

Example:  

"As the stars return to their quiet watch above this imagined world, feel yourself letting go… drifting with the tides of possibility… gently, gently, toward sleep."

Final line should always invite rest:

"Thank you for dreaming with us tonight. Sleep well."

OUTPUT:

Return ONLY the full story text. Do not explain, format, or introduce the story."""


def generate_story(topic: Dict, api_key: Optional[str] = None) -> str:
    """
    Generate a sleep story script using OpenAI GPT-5.
    
    Args:
        topic: Dictionary containing topic information (title, short_pitch, era, tags)
        api_key: Optional OpenAI API key (defaults to OPENAI_API_KEY env var)
        
    Returns:
        Generated story text (3,500-4,500 words)
        
    Raises:
        ValueError: If API key is missing
        Exception: If OpenAI API call fails
    """
    if api_key is None:
        api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment variables")
    
    # Load prompt template
    prompt_template = load_story_prompt()
    
    # Fill in template variables
    prompt = prompt_template.replace('{{TOPIC_TITLE}}', topic.get('title', ''))
    prompt = prompt.replace('{{TOPIC_DESCRIPTION}}', topic.get('short_pitch', ''))
    prompt = prompt.replace('{{ERA}}', topic.get('era', ''))
    prompt = prompt.replace('{{TAGS}}', ', '.join(topic.get('tags', [])))
    
    # Implement OpenAI API call
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    
    # Use GPT-5 model for high-quality story generation
    # Request enough tokens for 3,500-4,500 words (approximately 4,500-6,000 tokens)
    response = client.chat.completions.create(
        model="gpt-5",  # GPT-5 model
        messages=[
            {
                "role": "system",
                "content": "You are a calm, vivid, emotionally rich alternate history narrator. Write sleep-friendly, long-form stories that help listeners relax and drift into restful sleep. Use soft, slow, reflective, slightly poetic language."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=16000,  # Allow for 4,500+ word stories (increased for GPT-5)
    )
    
    if not response.choices or len(response.choices) == 0:
        raise Exception("GPT-5 returned no choices in response.")
    
    story_content = response.choices[0].message.content
    if story_content is None or story_content == "":
        raise Exception("GPT-5 returned empty content. Check API response and max_completion_tokens setting.")
    
    story = story_content.strip()
    
    # Validate story length (should be 3,500-4,500 words)
    word_count = len(story.split())
    if word_count < 3000:
        # If too short, request continuation
        continuation_response = client.chat.completions.create(
            model="gpt-5",
            messages=[
                {
                    "role": "system",
                    "content": "You are a calm, vivid, emotionally rich alternate history narrator. Continue the story naturally, maintaining the same soft, slow, reflective pace."
                },
                {
                    "role": "user",
                    "content": f"Continue this story naturally, maintaining the same calm, slow pace. Current word count: {word_count}. Target: 3,500-4,500 words. Keep the same soft, reflective tone with rich sensory details.\n\n{story}"
                }
            ],
            max_completion_tokens=8000,
        )
        continuation_content = continuation_response.choices[0].message.content
        if continuation_content is None:
            raise Exception("GPT-5 continuation returned None content. Check API response.")
        story = continuation_content.strip()
    
    if not story or word_count == 0:
        raise Exception(f"Generated story is empty. Response content: {story_content[:200] if story_content else 'None'}")
    
    return story


if __name__ == "__main__":
    # Test script generation
    test_topic = {
        'title': 'What If Rome Never Fell?',
        'short_pitch': 'Explore a world where the Western Roman Empire survives.',
        'era': 'Antiquity',
        'tags': ['rome', 'empire', 'europe']
    }
    story = generate_story(test_topic)
    print(f"Generated story length: {len(story)} characters")

