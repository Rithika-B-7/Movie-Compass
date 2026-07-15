from __future__ import annotations

from sqlalchemy.orm import Session

from app.ml.assistant import parse_query, ParsedQuery
from app.repositories.movie_repository import MovieRepository
from app.ml.recommender_cache import get_content_recommender
from app.schemas.assistant import AssistantAnswer
from app.schemas.movie import MovieSummary


class AssistantService:
    def __init__(self, db: Session):
        self.db = db
        self.movies = MovieRepository(db)

    def ask(self, message: str, limit: int = 10) -> AssistantAnswer:
        parsed = parse_query(message)

        if parsed.similar_to_title:
            return self._answer_similar_to(parsed, limit)

        return self._answer_filtered(parsed, limit)

    def _answer_similar_to(self, parsed: ParsedQuery, limit: int) -> AssistantAnswer:
        matches, _ = self.movies.search(query=parsed.similar_to_title, page=1, page_size=1)

        if not matches:
            return AssistantAnswer(
                reply=(
                    f"I couldn't find \"{parsed.similar_to_title}\" in the catalog yet, "
                    f"so I can't base recommendations on it. Try another title, or ask "
                    f"me for a genre or mood instead."
                ),
                understood={"similar_to_title": parsed.similar_to_title, "matched": False},
                results=[],
            )

        anchor = matches[0]
        recommender = get_content_recommender(self.db)
        ranked = recommender.similar_to(anchor.id, top_n=limit)
        ids_in_order = [mid for mid, _ in ranked]
        movies_by_id = {m.id: m for m in self.movies.get_by_ids(ids_in_order)}
        results = [
            MovieSummary.model_validate(movies_by_id[mid])
            for mid in ids_in_order
            if mid in movies_by_id
        ]

        reply = (
            f"Since you're into \"{anchor.title}\", here's what's closest in tone and content:"
            if results else
            f"I found \"{anchor.title}\", but nothing else in the catalog is similar "
            f"enough yet — try a broader ask, like a genre."
        )

        return AssistantAnswer(
            reply=reply,
            understood={"similar_to_title": parsed.similar_to_title, "matched_movie": anchor.title},
            results=results,
        )

    def _answer_filtered(self, parsed: ParsedQuery, limit: int) -> AssistantAnswer:
        genres_to_try = parsed.genres or [None]

        seen_ids: set[int] = set()
        collected = []
        for genre in genres_to_try:
            results, _ = self.movies.search(
                genre=genre,
                min_rating=parsed.min_rating,
                max_runtime_minutes=parsed.max_runtime_minutes,
                year=parsed.year,
                page=1,
                page_size=limit,
            )
            for movie in results:
                if movie.id not in seen_ids:
                    seen_ids.add(movie.id)
                    collected.append(movie)

        if parsed.recent:
            collected.sort(key=lambda m: m.release_year or 0, reverse=True)

        collected = collected[:limit]

        reply = self._build_reply(parsed, len(collected))
        understood = {
            "genres": parsed.genres,
            "mood": parsed.matched_mood,
            "min_rating": parsed.min_rating,
            "max_runtime_minutes": parsed.max_runtime_minutes,
            "year": parsed.year,
            "recent": parsed.recent,
        }

        return AssistantAnswer(
            reply=reply,
            understood=understood,
            results=[MovieSummary.model_validate(m) for m in collected],
        )

    def _build_reply(self, parsed: ParsedQuery, result_count: int) -> str:
        if result_count == 0:
            return (
                "I couldn't find anything matching all of that in the current catalog — "
                "try loosening a constraint (a lower rating bar, a longer runtime, or a "
                "different genre)."
            )

        descriptors = []
        if parsed.genres:
            descriptors.append(" or ".join(parsed.genres))
        if parsed.min_rating:
            descriptors.append(f"rated {parsed.min_rating}+")
        if parsed.max_runtime_minutes:
            descriptors.append(f"under {parsed.max_runtime_minutes} minutes")
        if parsed.year:
            descriptors.append(f"from {parsed.year}")
        elif parsed.recent:
            descriptors.append("recent")

        if not descriptors:
            return "Here's what's popular right now — try mentioning a genre, mood, or rating for something more specific."

        mood_note = f" (matched your mood: \"{parsed.matched_mood}\")" if parsed.matched_mood else ""
        return f"Here's what I found that's {', '.join(descriptors)}{mood_note}:"
