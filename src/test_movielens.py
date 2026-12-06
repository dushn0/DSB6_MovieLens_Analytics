"""Unified offline checks for the classes used by the MovieLens report."""

import os
import json

import pytest
import requests

from movielens_analysis import Movies, Tags, Links, Ratings, average, median, variance

RATINGS_CASES = {
    "ratings": [
        {
            "file": "mixed.csv",
            "rows": 4,
            "distribution": {0.5: 1, 3.0: 1, 4.0: 2},
            "counts": {"Movie A": 2, "Movie B": 2},
            "average": {"Movie A": 3.5, "Movie B": 2.25},
            "median": {"Movie A": 3.5, "Movie B": 2.25},
            "variance": {"Movie B": 3.06, "Movie A": 0.25},
        },
        {
            "file": "empty.csv",
            "rows": 0,
            "distribution": {},
            "counts": {},
            "average": {},
            "median": {},
            "variance": {},
        },
        {
            "file": "repeated.csv",
            "rows": 3,
            "distribution": {5.0: 3},
            "counts": {"Movie A": 2, "Movie B": 1},
            "average": {"Movie A": 5.0, "Movie B": 5.0},
            "median": {"Movie A": 5.0, "Movie B": 5.0},
            "variance": {"Movie A": 0.0, "Movie B": 0.0},
        },
        {
            "file": "single.csv",
            "rows": 1,
            "distribution": {2.5: 1},
            "counts": {"Movie A": 1},
            "average": {"Movie A": 2.5},
            "median": {"Movie A": 2.5},
            "variance": {"Movie A": 0.0},
        },
        {
            "file": "equivalent.csv",
            "rows": 4,
            "distribution": {3.0: 1, 4.0: 3},
            "counts": {"Movie A": 2, "Movie B": 2},
            "average": {"Movie A": 4.0, "Movie B": 3.5},
            "median": {"Movie A": 4.0, "Movie B": 3.5},
            "variance": {"Movie B": 0.25, "Movie A": 0.0},
        },
    ],
    "users": [
        {
            "id": "different-metrics",
            "rows": (
                "10,1,1.0,1000000000\n"
                "2,1,2.0,1000000000\n"
                "10,2,1.0,1000000000\n"
                "3,1,3.0,1000000000\n"
                "2,2,4.0,1000000000\n"
                "10,3,5.0,1000000000\n"
            ),
            "counts": {1: 1, 2: 1, 3: 1},
            "average": {2.33: 1, 3.0: 2},
            "median": {1.0: 1, 3.0: 2},
            "variance": {10: 3.56, 2: 1.0, 3: 0.0},
        },
        {
            "id": "empty", "rows": "",
            "counts": {}, "average": {}, "median": {}, "variance": {},
        },
        {
            "id": "single", "rows": "7,10,4.0,1000000000\n",
            "counts": {1: 1}, "average": {4.0: 1},
            "median": {4.0: 1}, "variance": {7: 0.0},
        },
        {
            "id": "equal-users",
            "rows": "7,10,4.0,1000000000\n8,10,4.0,1000000000\n",
            "counts": {1: 2}, "average": {4.0: 2},
            "median": {4.0: 2}, "variance": {7: 0.0, 8: 0.0},
        },
    ],
    "years": [{
        "id": "multiple-years",
        "rows": (
            "1,10,4.0,1656633600\n"
            "2,10,3.0,1593561600\n"
            "3,20,5.0,1625097600\n"
            "4,20,2.0,1593561600\n"
        ),
        "expected": {2020: 2, 2021: 1, 2022: 1},
    }],
    "limits": [0, 1, 2, 10],
    "invalid_limits": [(-1, ValueError), (1.5, TypeError)],
    "metrics": [(average, "average"), (median, "median")],
    "movie_methods": [
        ("top_by_num_of_ratings", {}, "counts"),
        ("top_by_ratings", {}, "average"),
        ("top_by_ratings", {"metric": average}, "average"),
        ("top_by_ratings", {"metric": median}, "median"),
        ("top_controversial", {}, "variance"),
    ],
}


@pytest.fixture(params=RATINGS_CASES["ratings"], ids=[ratings_case["file"] for ratings_case in RATINGS_CASES["ratings"]])
def ratings_case(request):
    return request.param


@pytest.fixture
def movies_path(tmp_path):
    path = tmp_path / "movies.csv"
    path.write_text(
        "movieId,title,genres\n10,Movie A,Drama\n20,Movie B,Comedy\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture
def ratings(ratings_case, movies_path):
    path = os.path.join(os.path.dirname(__file__), "tests_ratings", ratings_case["file"])
    return Ratings(path, movies_path)


@pytest.fixture(params=RATINGS_CASES["users"], ids=lambda ratings_case: ratings_case["id"])
def user_case(request):
    return request.param


@pytest.fixture
def users(user_case, tmp_path, movies_path):
    path = tmp_path / "user_ratings.csv"
    path.write_text(
        "userId,movieId,rating,timestamp\n" + user_case["rows"],
        encoding="utf-8",
    )
    return Ratings(path, movies_path).users


MOVIES_CASES = [
    {
        "file": "mixed.csv",
        "most_genres": {"Toy Story (1995)": 5, "Bottle Rocket (1996)": 4, "City Hall (1996)": 1},
        "distribution": {"1995": 1, "1996": 2},
        "genres": {"Adventure": 2, "Animation": 1, "Children": 1, "Comedy": 2, "Fantasy": 1, "Drama": 1, "Crime": 1, "Romance": 1}
    },
    {
        "file": "empty.csv",
        "most_genres": {},
        "distribution": {},
        "genres": {}
    },
    {
        "file": "repeated.csv",
        "most_genres": {"Bottle Rocket (1996)": 4},
        "distribution": {"1996": 3},
        "genres": {"Adventure": 3, "Comedy": 3, "Crime": 3, "Romance": 3}
    },
    {
        "file": "single.csv",
        "most_genres": {"Toy Story (1995)": 5},
        "distribution": {"1995": 1},
        "genres": {"Adventure": 1, "Animation": 1, "Children": 1, "Comedy": 1,"Fantasy": 1}
    },
    {
        "file": "equivalent.csv",
        "most_genres": {"Heat (1995)": 3, "Sabrina (1995)": 2, "Tom and Huck (1995)": 2, "Sudden Death (1995)": 1},
        "distribution": {"1995": 4},
        "genres": {"Action": 2, "Crime": 1, "Thriller": 1, "Comedy": 1, "Romance": 1, "Adventure": 1, "Children": 1}
    },
]


@pytest.fixture(params=MOVIES_CASES, ids=[movies_case["file"] for movies_case in MOVIES_CASES])
def movies_case(request):
    return request.param


@pytest.fixture
def movies(movies_case):
    path = os.path.join(os.path.dirname(__file__), "tests_movies", movies_case["file"])
    analyzer = Movies(path)
    analyzer.clear_data()
    return analyzer


@pytest.fixture
def tags(tmp_path):
    path = tmp_path / "tags.csv"
    values = [
        "space opera", "fun", "epic space adventure",
        "fun", "extraordinary", "space opera", "a b c d",
    ]
    rows = [
        f"{index},10,{tag},1000000000\n"
        for index, tag in enumerate(values, start=1)
    ]
    path.write_text(
        "userId,movieId,tag,timestamp\n" + "".join(rows),
        encoding="utf-8",
    )
    return Tags(path)


LINKS_CASES = [
    ("top_directors", {"Ada": 2, "Bob": 1}),
    ("most_expensive", {"B": 300, "A": 100, "C": 0}),
    ("most_profitable", {"A": 60, "C": 0, "B": -100}),
    ("longest", {"B": 100, "A": 3, "C": 0}),
    ("top_cost_per_minute", {"A": 33.33, "B": 3.0}),
]


@pytest.fixture(autouse=True)
def block_network(monkeypatch):
    def blocked(*args, **kwargs):
        pytest.fail("Unexpected network request in an offline test")
    monkeypatch.setattr(requests.sessions.Session, "request", blocked)


@pytest.fixture
def links_path(tmp_path):
    path = tmp_path / "links.csv"
    path.write_text(
        "movieId,imdbId,tmdbId\n"
        "1,0000001,11\n"
        "2,0000002,22\n"
        "10,0000010,\n"
        "20,0000020,44\n",
        encoding="utf-8-sig",
    )
    return path


@pytest.fixture
def cached_links(links_path):
    entries = [
        ("tt0000001", "A", "Ada, Bob", 100, 160, 3),
        ("tt0000002", "B", "Ada", 300, 200, 100),
        ("tt0000010", "C", None, 0, 0, 0),
        ("tt0000020", None, None, None, None, None),
    ]
    cache = {
        imdb_id: {
            "Title": title,
            "Director": director,
            "Budget": budget,
            "Cumulative Worldwide Gross": gross,
            "Runtime": runtime,
        }
        for imdb_id, title, director, budget, gross, runtime in entries
    }
    links_path.with_name("imdb_cache.json").write_text(
        json.dumps(cache), encoding="utf-8"
    )
    return Links(links_path)


@pytest.fixture
def fake_response(monkeypatch):
    """Install a fake Session.post; return recorded calls."""
    def install(payload=None, content=b"json", json_error=False, http_error=False):
        calls = []

        class Response:
            status_code = 200

            def raise_for_status(self):
                if http_error:
                    raise requests.HTTPError("HTTP failure")

            def json(self):
                if json_error:
                    raise ValueError("Invalid JSON")
                return payload

        response = Response()
        response.content = content

        def post(session, url, **kwargs):
            calls.append({"url": url, **kwargs})
            return response

        monkeypatch.setattr(requests.Session, "post", post)
        return calls
    return install


class Tests:
    def test_ratings_creates_analyzers(self, ratings):
        assert isinstance(ratings.movies, Ratings.Movies)
        assert isinstance(ratings.users, Ratings.Users)
        assert ratings.movies.ratings is ratings
        assert ratings.users.ratings is ratings

    def test_ratings_read_file(self, ratings, ratings_case):
        rows = list(ratings.read_file())

        assert len(rows) == ratings_case["rows"]
        assert all(len(row.strip().split(",")) == 4 for row in rows)
        assert all(not row.startswith("userId,") for row in rows)
        assert list(ratings.read_file()) == rows


    def test_ratings_dist_by_rating(self, ratings, ratings_case):
        result = ratings.movies.dist_by_rating()

        assert isinstance(result, dict)
        assert result == ratings_case["distribution"]
        assert list(result) == sorted(ratings_case["distribution"])
        assert all(isinstance(key, float) for key in result)
        assert all(type(count) is int for count in result.values())

    def test_ratings_dist_by_year(self, ratings, ratings_case):
        expected = {2001: ratings_case["rows"]} if ratings_case["rows"] else {}
        result = ratings.movies.dist_by_year()

        assert isinstance(result, dict)
        assert result == expected
        assert list(result) == sorted(expected)
        assert all(type(year) is int for year in result)
        assert all(type(count) is int for count in result.values())

    @pytest.mark.parametrize("year_case", RATINGS_CASES["years"], ids=lambda ratings_case: ratings_case["id"])
    def test_ratings_dist_by_year_multiple_years(self, tmp_path, movies_path, year_case):
        path = tmp_path / "years.csv"
        path.write_text(
            "userId,movieId,rating,timestamp\n" + year_case["rows"],
            encoding="utf-8",
        )
        result = Ratings(path, movies_path).movies.dist_by_year()
        assert isinstance(result, dict)
        assert result == year_case["expected"]
        assert list(result) == sorted(year_case["expected"])

    @pytest.mark.parametrize("n", RATINGS_CASES["limits"])
    @pytest.mark.parametrize("method, kwargs, expected_key", RATINGS_CASES["movie_methods"])
    def test_ratings_top(self, ratings, ratings_case, n, method, kwargs, expected_key):
        result = getattr(ratings.movies, method)(n, **kwargs)
        expected = dict(list(ratings_case[expected_key].items())[:n])

        assert isinstance(result, dict)
        assert result == expected
        assert list(result) == list(expected)
        assert all(isinstance(title, str) for title in result)
        if expected_key == "counts":
            assert all(type(value) is int for value in result.values())


    def test_ratings_inherits_movies(self):
        assert issubclass(Ratings.Users, Ratings.Movies)

    def test_ratings_dist_by_num_of_ratings(self, users, user_case):
        result = users.dist_by_num_of_ratings()
        expected = user_case["counts"]
        assert isinstance(result, dict)
        assert result == expected
        assert list(result) == sorted(expected)
        assert all(type(key) is int and type(value) is int for key, value in result.items())

    @pytest.mark.parametrize("metric, expected_key", RATINGS_CASES["metrics"])
    def test_ratings_dist_by_ratings(self, users, user_case, metric, expected_key):
        result = users.dist_by_ratings(metric=metric)
        expected = user_case[expected_key]
        assert isinstance(result, dict)
        assert result == expected
        assert list(result) == sorted(expected)
        assert all(type(key) is float and type(value) is int for key, value in result.items())

    def test_ratings_default_metric(self, users, user_case):
        assert users.dist_by_ratings() == user_case["average"]

    @pytest.mark.parametrize("n", RATINGS_CASES["limits"])
    def test_ratings_top_controversial(self, users, user_case, n):
        expected = dict(list(user_case["variance"].items())[:n])
        result = users.top_controversial(n)
        assert isinstance(result, dict)
        assert result == expected
        assert list(result) == list(expected)
        assert all(type(key) is int and type(value) is float for key, value in result.items())

    @pytest.mark.parametrize("n, error", RATINGS_CASES["invalid_limits"])
    def test_ratings_invalid_limit(self, users, n, error):
        with pytest.raises(error):
            users.top_controversial(n)

    @staticmethod
    def assert_counts(result, expected):
        assert isinstance(result, dict)
        assert result == expected
        assert all(isinstance(key, str) for key in result)
        assert all(type(value) is int for value in result.values())
        assert list(result.values()) == sorted(result.values(), reverse=True)

    def test_movies_dist_by_release(self, movies, movies_case):
        self.assert_counts(movies.dist_by_release(), movies_case["distribution"])

    def test_movies_dist_by_genres(self, movies, movies_case):
        self.assert_counts(movies.dist_by_genres(), movies_case["genres"])

    @pytest.mark.parametrize("n", [0, 1, 3, 10])
    def test_movies_most_genres(self, movies, movies_case, n):
        expected = dict(list(movies_case["most_genres"].items())[:n])
        self.assert_counts(movies.most_genres(n), expected)

    @pytest.mark.parametrize(
        "method, expected",
        [
            ("most_words", {
                "a b c d": 4, "epic space adventure": 3,
                "space opera": 2, "extraordinary": 1, "fun": 1,
            }),
            ("most_popular", {
                "space opera": 2, "fun": 2, "epic space adventure": 1,
                "extraordinary": 1, "a b c d": 1,
            }),
        ],
    )
    def test_tags_dict_result(self, tags, method, expected):
        result = getattr(tags, method)(5)

        assert isinstance(result, dict)
        assert result == expected
        assert all(isinstance(key, str) for key in result)
        assert all(type(value) is int for value in result.values())
        assert list(result.values()) == sorted(result.values(), reverse=True)

    def test_tags_longest(self, tags):
        result = tags.longest(5)

        assert isinstance(result, list)
        assert result == [
            "epic space adventure", "extraordinary", "space opera",
            "a b c d", "fun",
        ]
        assert all(isinstance(tag, str) for tag in result)
        lengths = [len(tag) for tag in result]
        assert lengths == sorted(lengths, reverse=True)

    def test_tags_most_words_and_longest(self, tags):
        result = tags.most_words_and_longest(3)

        assert isinstance(result, list)
        assert all(isinstance(tag, str) for tag in result)
        assert set(result) == {"epic space adventure", "space opera"}
        assert len(result) == 2

    def test_tags_tags_with(self, tags):
        result = tags.tags_with("space")

        assert isinstance(result, list)
        assert result == ["epic space adventure", "space opera"]
        assert all(isinstance(tag, str) for tag in result)
        assert result == sorted(result)

    @pytest.mark.parametrize(
        "method",
        ["most_words", "longest", "most_words_and_longest", "most_popular"],
    )
    @pytest.mark.parametrize("n", [0, -1])
    def test_tags_invalid_limit(self, tags, method, n):
        with pytest.raises(Exception, match="Number must be >0!"):
            getattr(tags, method)(n)

    def test_tags_empty_search_word(self, tags):
        with pytest.raises(Exception, match="Enter the word!"):
            tags.tags_with("")

    def test_tags_missing_file(self, tmp_path):
        with pytest.raises(Exception, match="File not found!"):
            Tags(tmp_path / "missing.csv")

    def test_links_init(self, links_path):
        links = Links(links_path)
        assert len(links.data) == 4
        assert links.data[0] == {
            "movieId": "1", "imdbId": "0000001", "tmdbId": "11"
        }
        assert links.data[2]["tmdbId"] == ""
        assert links.cache == {}

    def test_links_first_thousand(self, tmp_path):
        path = tmp_path / "links.csv"
        rows = [f"{i},{i:07d},{i}\n" for i in range(1, 1002)]
        path.write_text("movieId,imdbId,tmdbId\n" + "".join(rows), encoding="utf-8")
        links = Links(path)
        assert len(links.data) == 1000
        assert links.data[-1]["movieId"] == "1000"

    def test_links_get_imdb_cached_field_order_and_numeric_sort(self, cached_links):
        result = cached_links.get_imdb(
            [1, 20, 2, 10], ["Runtime", "Title", "Budget"]
        )
        assert result == [
            [20, None, None, None],
            [10, 0, "C", 0],
            [2, 100, "B", 300],
            [1, 3, "A", 100],
        ]
        assert isinstance(result, list)
        assert all(isinstance(row, list) for row in result)
        assert all(type(row[0]) is int for row in result)

    def test_links_get_imdb_empty(self, cached_links):
        assert cached_links.get_imdb([], ["Title"]) == []
        assert cached_links.get_imdb([1, 10], []) == [[10], [1]]

    @pytest.mark.parametrize(
        "movie_ids, fields",
        [([999], ["Title"]), ([1], ["Unknown"])],
    )
    def test_links_get_imdb_invalid_arguments(self, cached_links, movie_ids, fields):
        with pytest.raises(ValueError):
            cached_links.get_imdb(movie_ids, fields)

    @pytest.mark.parametrize("method, expected", LINKS_CASES)
    @pytest.mark.parametrize("n", [0, 1, 2, 10])
    def test_links_top_methods(self, cached_links, method, expected, n):
        result = getattr(cached_links, method)(n)
        expected_top = dict(list(expected.items())[:n])
        assert isinstance(result, dict)
        assert result == expected_top
        assert list(result.values()) == sorted(result.values(), reverse=True)
        assert all(isinstance(key, str) for key in result)
        value_type = float if method == "top_cost_per_minute" else int
        assert all(type(value) is value_type for value in result.values())

    @pytest.mark.parametrize("method, expected", LINKS_CASES)
    def test_links_top_empty_dataset(self, tmp_path, method, expected):
        path = tmp_path / "links.csv"
        path.write_text("movieId,imdbId,tmdbId\n", encoding="utf-8")
        assert getattr(Links(path), method)(5) == {}

    @pytest.mark.parametrize("method, expected", LINKS_CASES)
    @pytest.mark.parametrize("n, error", [(-1, ValueError), (1.5, TypeError)])
    def test_links_invalid_n(self, cached_links, method, expected, n, error):
        with pytest.raises(error):
            getattr(cached_links, method)(n)

    def test_links_get_imdb_parsing_and_persistent_cache(self, links_path, fake_response):
        def credit(name):
            return {"name": {"nameText": {"text": name}}}

        payload = {
            "data": {
                "title": {
                    "titleText": {"text": "Sample"},
                    "productionBudget": {"budget": {"amount": 100, "currency": "USD"}},
                    "lifetimeGross": {"total": {"amount": 160, "currency": "USD"}},
                    "runtime": {"seconds": 239},
                    "principalCredits": [
                        {"category": {"id": "actor"}, "credits": [credit("Actor")]},
                        {
                            "category": {"id": "director"},
                            "credits": [credit("Ada"), credit("Bob"), credit("Ada")],
                        },
                    ],
                }
            }
        }
        calls = fake_response(payload)
        fields = ["Title", "Director", "Budget", "Cumulative Worldwide Gross", "Runtime"]
        expected = [[1, "Sample", "Ada, Bob", 100, 160, 3]]
        links = Links(links_path)

        assert links.get_imdb([1], fields) == expected
        assert len(calls) == 1
        assert calls[0]["json"]["variables"] == {"id": "tt0000001"}
        assert calls[0]["timeout"] > 0
        assert links.get_imdb([1], fields) == expected
        assert Links(links_path).get_imdb([1], fields) == expected
        assert len(calls) == 1

        cache_path = links_path.with_name("imdb_cache.json")
        saved = json.loads(cache_path.read_text(encoding="utf-8"))
        assert saved["tt0000001"]["Director"] == "Ada, Bob"
        assert not links_path.with_name("imdb_cache.json.tmp").exists()

    def test_links_missing_optional_fields(self, links_path, fake_response):
        fake_response({"data": {"title": {"titleText": {"text": "Minimal"}}}})
        result = Links(links_path).get_imdb(
            [1], ["Title", "Director", "Budget", "Cumulative Worldwide Gross", "Runtime"]
        )
        assert result == [[1, "Minimal", None, None, None, None]]

    @pytest.mark.parametrize(
        "options, error",
        [
            ({"content": b""}, ValueError),
            ({"json_error": True}, ValueError),
            ({"payload": {"errors": [{"message": "Unavailable"}]}}, ValueError),
            ({"payload": {"data": {"title": None}}}, ValueError),
            ({"http_error": True}, requests.HTTPError),
        ],
        ids=["empty-response", "invalid-json", "graphql-error", "missing-title", "http-error"],
    )
    def test_links_api_errors_do_not_pollute_cache(self, links_path, fake_response, options, error):
        fake_response(**options)
        links = Links(links_path)
        with pytest.raises(error):
            links.get_imdb([1], ["Title"])
        assert links.cache == {}
        assert not links_path.with_name("imdb_cache.json").exists()

    @pytest.mark.parametrize("text, expected", [("space - opera", 2), ("one two three", 3)])
    def test_tags_count_words(self, tags, text, expected):
        value = tags.count_words(text)
        assert type(value) is int
        assert value == expected

    def test_tags_uniq_tags(self, tags):
        value = tags.uniq_tags()
        assert type(value) is int
        assert value == 5

    @pytest.mark.parametrize(
        "metric, values, expected",
        [(average, [1, 2, 3, 4], 2.5), (median, [4, 1, 3, 2], 2.5),
         (median, [5, 1, 3], 3.0), (variance, [1, 2, 3, 4], 1.25)],
    )
    def test_math_results(self, metric, values, expected):
        result = metric(values)
        assert type(result) is float
        assert result == expected

    @pytest.mark.parametrize("metric", [average, median, variance])
    def test_math_empty(self, metric):
        with pytest.raises(ValueError):
            metric([])

    def test_movies_clear_data(self, movies_case):
        path = os.path.join(os.path.dirname(__file__), "tests_movies", movies_case["file"])
        analyzer = Movies(path)
        assert analyzer.clear_data() is None
        assert isinstance(analyzer.data, list)
        assert all(isinstance(row, list) for row in analyzer.data)
        assert all(isinstance(field, str) for row in analyzer.data for field in row)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
