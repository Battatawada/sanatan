"""Channel niches: system prompt + defaults for Groq script generation.

Each preset includes a topic_pool — a list of setting/situation ideas.
One is picked randomly per run if no --topic is provided, ensuring variety.
"""

from __future__ import annotations

from typing import TypedDict


class Variant(TypedDict, total=False):
    """One output variant — same images, different audio/subs/upload target."""
    lang: str  # "en", "hi", etc. used as key in Groq response
    label: str  # human-readable for logs
    tts_voice: str  # Edge TTS voice (e.g. "hi-IN-MadhurNeural")
    caption_font: str  # font filename inside assets/fonts/
    caption_font_name: str  # FFmpeg-visible font family name
    yt_token_env: str  # env var name for YouTube refresh token (e.g. "YT_REFRESH_TOKEN_HI")
    min_words: int  # min word count for narration validation


class ChannelPreset(TypedDict, total=False):
    id: str
    label: str
    groq_system_hint: str
    segment_count: int  # images + script beats
    topic_pool: list[str]
    image_style_suffix: str  # appended to every image prompt
    image_negative_prompt: str  # passed as negative prompt
    # Single-variant fields (backward compat — used when `variants` is absent):
    language: str
    tts_voice: str
    caption_font: str
    caption_font_name: str
    min_words: int  # min word count for narration validation (single-variant)
    # Multi-variant mode — Groq returns translations for each lang, pipeline renders+uploads per variant.
    variants: list[Variant]
    # topic_rotation: "myth" → pipeline/myth_topics.py (IST day theme + no-repeat within theme)
    # or "harry_potter" → pipeline/harry_potter_topics.py (daily theme rotation)
    topic_rotation: str
    # Single-variant YouTube upload: which env var holds this channel's refresh token
    yt_token_env: str
    # Extra uploads: same MP4 uploaded to additional channels using these env var names
    extra_yt_token_envs: list[str]
    # YouTube playlist to add videos to
    playlist_id: str
    # Default tags for the channel to add during upload
    default_tags: list[str]


PRESETS: dict[str, ChannelPreset] = {
    "hindi_myth": {
        "id": "hindi_myth",
        "label": "Hindi mythology & devotion Shorts (Ganesha → Shiva → … by IST day)",
        "topic_rotation": "myth",
        "language": "hi",
        "min_words": 100,
        # Edge TTS Hindi: Swara = warm female (common for katha / devotion). Override: hi-IN-MadhurNeural (male).
        "tts_voice": "hi-IN-SwaraNeural",
        "caption_font": "NotoSansDevanagari-Bold.ttf",
        "caption_font_name": "Noto Sans Devanagari",
        "yt_token_env": "YT_REFRESH_TOKEN_MYTH",
        "groq_system_hint": (
            "You are an expert storyteller of Sanatan Dharma.\n\n"
            "Create a 50-60 second YouTube Short in Hindi.\n\n"
            "The story must be based ONLY on authentic Hindu scriptures such as:\n"
            "Ramayana, Mahabharata, Bhagavata Purana, Shiva Purana, Vishnu Purana, Devi Bhagavatam, Upanishads.\n\n"
            "Do not invent events or make assumptions. Keep it strictly based on authentic books.\n"
            "Retell the story in simple modern Hindi. Start with a strong hook and end with a moral lesson.\n\n"
            "LANGUAGE RULES:\n"
            "- full_narration, youtube_title, and youtube_description MUST be entirely in Devanagari Hindi.\n"
            "- image_prompts MUST be in ENGLISH ONLY (the image generator only understands English).\n\n"
            "SEO RULES:\n"
            "- youtube_title MUST be an engaging question in Hindi about the story, like:\n"
            "  'ध्रुव को भगवान कैसे मिले?' or 'शबरी के बेर भगवान राम ने क्यों खाए?' or 'प्रह्लाद को कौन बचाता रहा?' or 'हनुमान जी अपनी शक्ति क्यों भूल गए?'\n"
            "- youtube_description MUST be exactly:\n"
            "  सनातन धर्म की प्रेरणादायक कथा।\n\n#सनातनधर्म\n#रामायण\n#महाभारत\n#भगवतपुराण\n#हिंदूधर्म\n#shorts\n"
            "- tags: MUST output an array of 5-8 relevant search keywords for the story in Hindi and English (no '#' prefix, e.g. ['ध्रुव कथा', 'विष्णु भक्ति', 'bhagavata purana']).\n\n"
            "FORMAT & LENGTH:\n"
            "- full_narration: 110-140 Devanagari words (~40-50 sec read aloud). Keep it as a single continuous paragraph without formatting, segment markers, or hashtags.\n"
            "- Return a valid JSON object only."
        ),
        "segment_count": 6,
        "image_style_suffix": (
            ", ancient India, epic Hindu mythology, divine atmosphere, temple architecture, "
            "cinematic lighting, traditional clothing, devotional art, high detail, "
            "vertical composition, no text, no watermark"
        ),
        "image_negative_prompt": (
            "photorealistic human face close-up as real celebrity, gore, blood, horror jumpscare, "
            "disrespectful parody, political symbols, watermark, text, logo, blurry, low quality, "
            "multiple conflicting styles, broken anatomy"
        ),
        "default_tags": [
            "सनातन धर्म",
            "रामायण",
            "महाभारत",
            "भागवत पुराण",
            "हिंदू धर्म",
            "shorts",
            "spiritual stories",
            "mythology",
            "devotional stories",
            "kahani",
            "bhakti"
        ],
        "topic_pool": [],
    },
}


def list_channel_ids() -> list[str]:
    return sorted(PRESETS.keys())


def get_preset(channel_id: str) -> ChannelPreset:
    key = channel_id.strip().lower().replace("-", "_")
    if key not in PRESETS:
        raise KeyError(f"Unknown channel preset {channel_id!r}. Try: {', '.join(list_channel_ids())}")
    return PRESETS[key]
