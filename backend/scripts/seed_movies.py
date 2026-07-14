"""
Seeds the database with a small fictional movie catalog so search, filters,
and the detail page have real data to work against locally — without
needing network access to IMDb/TMDb.

This is intentionally NOT real movie/cast data: titles, people, and plots
below are invented for development and testing purposes only. The Phase 5+
import pipeline (scripts/import_imdb.py, to be added) replaces this with the
real IMDb Non-Commercial Datasets + TMDb enrichment — same tables, same API,
no code changes required elsewhere.

Run with:
    python -m scripts.seed_movies
"""
from app.db.session import SessionLocal, Base, engine
from app.models.movie import Movie, Genre, Person, MovieCast, MovieCrew, CrewJob
import app.models  # noqa: F401  ensure all models are registered on Base.metadata

GENRE_NAMES = [
    "Action", "Sci-Fi", "Comedy", "Drama", "Horror",
    "Romance", "Thriller", "Animation", "Mystery",
]

PEOPLE = [
    "Elena Marsh", "Devon Okafor", "Priya Nandakumar", "Marcus Webb",
    "Sofia Lindqvist", "Tomas Reyes", "Naomi Castellanos", "Ravi Deshmukh",
    "Julian Voss", "Ingrid Solberg", "Aiden Cho", "Grace Adeyemi",
]

MOVIES = [
    dict(
        title="Nightfall Horizon", tagline="The last light fades at the edge of everything.",
        overview="A salvage crew stranded beyond the reach of Earth's fleet must decide whether "
                  "to trust a signal that promises rescue — or reveals something far older.",
        release_year=2024, runtime_minutes=128, original_language="en",
        vote_average=8.4, vote_count=612, popularity=91.2,
        genres=["Sci-Fi", "Thriller"], director="Julian Voss",
        cast=["Elena Marsh", "Devon Okafor", "Naomi Castellanos"],
    ),
    dict(
        title="The Last Signal", tagline="Some transmissions should stay lost.",
        overview="An intelligence analyst intercepts a decades-old broadcast that unravels the "
                  "official story of a disaster everyone thought was solved.",
        release_year=2023, runtime_minutes=112, original_language="en",
        vote_average=7.9, vote_count=488, popularity=74.5,
        genres=["Thriller", "Mystery"], director="Ingrid Solberg",
        cast=["Devon Okafor", "Grace Adeyemi", "Marcus Webb"],
    ),
    dict(
        title="Paper Moons", tagline="Some things fold, some things fly.",
        overview="Two estranged sisters spend one last summer at their childhood home before it's "
                  "sold, and slowly rebuild what years of silence took apart.",
        release_year=2022, runtime_minutes=104, original_language="en",
        vote_average=8.1, vote_count=390, popularity=58.0,
        genres=["Drama", "Romance"], director="Naomi Castellanos",
        cast=["Priya Nandakumar", "Sofia Lindqvist"],
    ),
    dict(
        title="Crimson Tide Rising", tagline="No retreat. No signal. No mercy.",
        overview="A disgraced naval officer gets one shot at redemption when a rogue submarine "
                  "crew threatens to ignite a war nobody wants.",
        release_year=2025, runtime_minutes=134, original_language="en",
        vote_average=7.6, vote_count=201, popularity=88.9,
        genres=["Action", "Thriller"], director="Marcus Webb",
        cast=["Aiden Cho", "Tomas Reyes", "Ravi Deshmukh"],
    ),
    dict(
        title="Glass Orchard", tagline="Everything beautiful is breakable.",
        overview="A ceramicist rebuilding her life after a fire falls for the insurance "
                  "investigator assigned to prove she started it.",
        release_year=2021, runtime_minutes=98, original_language="en",
        vote_average=7.3, vote_count=210, popularity=41.2,
        genres=["Romance", "Drama"], director="Ingrid Solberg",
        cast=["Sofia Lindqvist", "Julian Voss"],
    ),
    dict(
        title="Echoes of Andor", tagline="The stars remember what we forget.",
        overview="A generation ship's archivist discovers her entire history has been rewritten — "
                  "and only she can hear the original recordings.",
        release_year=2024, runtime_minutes=141, original_language="en",
        vote_average=8.7, vote_count=725, popularity=97.4,
        genres=["Sci-Fi", "Drama"], director="Julian Voss",
        cast=["Elena Marsh", "Grace Adeyemi", "Ravi Deshmukh"],
    ),
    dict(
        title="Midnight Cartography", tagline="Every map lies eventually.",
        overview="A cartographer inherits her grandfather's notebooks and finds a city that "
                  "shouldn't exist, charted in impossible detail.",
        release_year=2020, runtime_minutes=118, original_language="en",
        vote_average=8.0, vote_count=333, popularity=52.3,
        genres=["Mystery", "Drama"], director="Naomi Castellanos",
        cast=["Priya Nandakumar", "Tomas Reyes"],
    ),
    dict(
        title="The Quiet Static", tagline="Listen closely. It's still speaking.",
        overview="After her twin vanishes without a trace, a radio engineer starts hearing his "
                  "voice buried in the static between stations.",
        release_year=2023, runtime_minutes=107, original_language="en",
        vote_average=7.8, vote_count=275, popularity=63.7,
        genres=["Horror", "Mystery"], director="Ingrid Solberg",
        cast=["Aiden Cho", "Naomi Castellanos"],
    ),
    dict(
        title="Comet Season", tagline="Once every lifetime, twice if you're lucky.",
        overview="Four childhood friends reunite in their hometown for the comet that only "
                  "appears every fifteen years, and everything they never said.",
        release_year=2022, runtime_minutes=101, original_language="en",
        vote_average=7.5, vote_count=180, popularity=45.6,
        genres=["Comedy", "Drama"], director="Marcus Webb",
        cast=["Grace Adeyemi", "Devon Okafor", "Sofia Lindqvist"],
    ),
    dict(
        title="Static Bloom", tagline="Grown in a lab. Grieving like anyone else.",
        overview="An android gardener tending the last botanical archive on Earth begins to "
                  "question whether her memories of the people who built her are real.",
        release_year=2025, runtime_minutes=122, original_language="en",
        vote_average=8.2, vote_count=402, popularity=79.1,
        genres=["Sci-Fi", "Animation"], director="Julian Voss",
        cast=["Elena Marsh", "Priya Nandakumar"],
    ),
    dict(
        title="Punchline City", tagline="Everyone's a comedian. Nobody's laughing.",
        overview="A washed-up stand-up comic takes a bodyguard gig for the city's most-hated "
                  "sitcom star and discovers the material of a lifetime.",
        release_year=2021, runtime_minutes=99, original_language="en",
        vote_average=6.9, vote_count=155, popularity=38.4,
        genres=["Comedy", "Action"], director="Marcus Webb",
        cast=["Aiden Cho", "Ravi Deshmukh", "Tomas Reyes"],
    ),
    dict(
        title="Hollow Harbor", tagline="The tide always brings something back.",
        overview="A lighthouse keeper's quiet routine breaks when the sea returns a ship that "
                  "sank fifty years earlier — with no bodies, and no answers.",
        release_year=2020, runtime_minutes=115, original_language="en",
        vote_average=7.7, vote_count=298, popularity=55.0,
        genres=["Horror", "Thriller"], director="Ingrid Solberg",
        cast=["Devon Okafor", "Grace Adeyemi"],
    ),
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(Movie).count() > 0:
            print("Movies already seeded — skipping. Delete movie_compass.db to reseed.")
            return

        genres = {name: Genre(name=name) for name in GENRE_NAMES}
        db.add_all(genres.values())

        people = {name: Person(name=name) for name in PEOPLE}
        db.add_all(people.values())
        db.flush()

        for data in MOVIES:
            movie = Movie(
                title=data["title"],
                original_title=data["title"],
                tagline=data["tagline"],
                overview=data["overview"],
                release_year=data["release_year"],
                runtime_minutes=data["runtime_minutes"],
                original_language=data["original_language"],
                vote_average=data["vote_average"],
                vote_count=data["vote_count"],
                popularity=data["popularity"],
                content_soup=" ".join(
                    [data["overview"], *data["genres"], data["director"], *data["cast"]]
                ),
            )
            movie.genres = [genres[g] for g in data["genres"]]
            db.add(movie)
            db.flush()

            db.add(MovieCrew(movie_id=movie.id, person_id=people[data["director"]].id, job=CrewJob.DIRECTOR))
            for order, actor_name in enumerate(data["cast"]):
                db.add(
                    MovieCast(
                        movie_id=movie.id,
                        person_id=people[actor_name].id,
                        character=None,
                        billing_order=order,
                    )
                )

        db.commit()
        print(f"Seeded {len(MOVIES)} movies, {len(genres)} genres, {len(people)} people.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
