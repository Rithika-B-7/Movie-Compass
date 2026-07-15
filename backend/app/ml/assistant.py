"""
Rule-based natural language understanding for the AI Movie Assistant.

Deliberately not an LLM call: this parses a handful of well-defined query
patterns (genre, mood, runtime, rating, recency, "similar to X") into
structured filters, which then run through the same search/recommendation
code the rest of the app uses. It won't understand arbitrary phrasing, but
it's fast, free, fully explainable, and covers the query shapes in the
product spec ("suggest a comedy under 2 hours", "highly rated thrillers",
"something like Interstellar", "recommend a movie based on my mood").
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

KNOWN_GENRES = [
    "Action", "Sci-Fi", "Comedy", "Drama", "Horror",
    "Romance", "Thriller", "Animation", "Mystery",
]

MOOD_TO_GENRES = {
    "happy": ["Comedy"], "cheer": ["Comedy"], "fun": ["Comedy"], "funny": ["Comedy"],
    "laugh": ["Comedy"], "feel-good": ["Comedy", "Romance"],
    "sad": ["Drama"], "cry": ["Drama"], "emotional": ["Drama"],
    "scared": ["Horror"], "spooky": ["Horror"], "creepy": ["Horror"], "scary": ["Horror"],
    "exciting": ["Action", "Thriller"], "adrenaline": ["Action"], "action-packed": ["Action"],
    "romantic": ["Romance"], "date night": ["Romance"],
    "thought-provoking": ["Sci-Fi", "Drama"], "mind-bending": ["Sci-Fi", "Mystery"],
    "relaxing": ["Romance", "Comedy"], "chill": ["Comedy", "Romance"],
    "tense": ["Thriller"], "suspenseful": ["Thriller", "Mystery"],
    "nostalgic": ["Drama"], "weird": ["Mystery"], "cerebral": ["Mystery", "Sci-Fi"],
}

RATING_PHRASES = [
    (re.compile(r"\bhighly rated\b|\bbest\b|\btop rated\b|\bcritically acclaimed\b", re.I), 8.0),
    (re.compile(r"\bgood\b|\bwell[- ]?reviewed\b|\bdecent\b", re.I), 7.0),
]

SIMILAR_TO_RE = re.compile(r"(?:similar to|like|in the style of)\s+([A-Za-z0-9:' \-]+?)(?:$|[.,!?])", re.I)
UNDER_MINUTES_RE = re.compile(r"under\s+(\d+)\s*(?:minutes|mins|min)\b", re.I)
UNDER_HOURS_RE = re.compile(r"under\s+(\d+(?:\.\d+)?)\s*(?:hours|hrs|hr)\b", re.I)
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
RECENT_RE = re.compile(r"\brecent\b|\bnew\b|\blatest\b", re.I)


@dataclass
class ParsedQuery:
    genres: list[str] = field(default_factory=list)
    max_runtime_minutes: int | None = None
    min_rating: float | None = None
    year: int | None = None
    recent: bool = False
    similar_to_title: str | None = None
    matched_mood: str | None = None


def parse_query(text: str) -> ParsedQuery:
    lowered = text.lower()
    result = ParsedQuery()

    similar_match = SIMILAR_TO_RE.search(text)
    if similar_match:
        result.similar_to_title = similar_match.group(1).strip()

    for genre in KNOWN_GENRES:
        if genre.lower() in lowered:
            result.genres.append(genre)

    if not result.genres:
        for mood, genres in MOOD_TO_GENRES.items():
            if mood in lowered:
                result.genres.extend(g for g in genres if g not in result.genres)
                result.matched_mood = mood
                break

    for pattern, threshold in RATING_PHRASES:
        if pattern.search(lowered):
            result.min_rating = threshold
            break

    minutes_match = UNDER_MINUTES_RE.search(lowered)
    hours_match = UNDER_HOURS_RE.search(lowered)
    if minutes_match:
        result.max_runtime_minutes = int(minutes_match.group(1))
    elif hours_match:
        result.max_runtime_minutes = int(float(hours_match.group(1)) * 60)

    year_match = YEAR_RE.search(text)
    if year_match:
        result.year = int(year_match.group(0))
    elif RECENT_RE.search(lowered):
        result.recent = True

    return result
