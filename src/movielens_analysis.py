from collections import Counter
import re
import os
import json
import requests
from my_math import average, median, variance
import datetime as dt

class Tags:
    """
    Analyzing data from tags.csv
    """
    def __init__(self, path_to_the_file):
        """
        Put here any fields that you think you will need.
        """

        if path_to_the_file:
            try:
                with open(path_to_the_file, 'r') as file:
                    temp = [line.strip().split(',') for line in file if line.strip()]

                    #добавлена обработка тегов вида 'aaa - aaa'
                    # cleaned = [[word.replace(' - ', ' ') for word in line] for line in temp]

                    self.data = temp[1:1001]
            except FileNotFoundError:
                raise Exception('File not found!')
                
    def count_words(self, tag):
        tag = tag.replace(' - ', ' ')
        return len(tag.split())
    
    def most_words(self, n) -> dict:
        """
        The method returns top-n tags with most words inside. It is a dict 
where the keys are tags and the values are the number of words inside the tag.
Drop the duplicates. Sort it by numbers descendingly.
        """

        if n < 1:
            raise Exception('Number must be >0!')
        
        tags_dict = {line[2]: self.count_words(line[2]) for line in self.data}
        big_tags = dict(sorted(tags_dict.items(), key=lambda x: (-x[1], x[0])))

        return dict(list(big_tags.items())[:n])

    def longest(self, n) -> list:
        """
        The method returns top-n longest tags in terms of the number of characters.
        It is a list of the tags. Drop the duplicates. Sort it by numbers descendingly.
        """

        if n < 1:
            raise Exception('Number must be >0!')

        tags_list = {line[2] for line in self.data}
        big_tags = sorted(tags_list, key=lambda x: (-len(x), x))
        return big_tags[:n]
        

    def most_words_and_longest(self, n) -> list:
        """
        The method returns the intersection between top-n tags with most words inside and 
        top-n longest tags in terms of the number of characters.
        Drop the duplicates. It is a list of the tags.
        """
        if n < 1:
            raise Exception('Number must be >0!')

        longest_tags_by_characters = self.longest(n)


        tags_list= {line[2] for line in self.data}

        longest_tags_by_words = set(sorted(tags_list, key=lambda x: (-self.count_words(x), x))[:n])
        intersection = set(longest_tags_by_words).intersection(longest_tags_by_characters)

        return sorted(intersection, key=lambda x: (-len(x), x))
        
    def most_popular(self, n) -> dict:
        """
        The method returns the most popular tags. 
        It is a dict where the keys are tags and the values are the counts.
        Drop the duplicates. Sort it by counts descendingly.
        """
        if n < 1:
            raise Exception('Number must be >0!')

        tags_list = [line[2] for line in self.data]
        popular_tags = dict(Counter(tags_list).most_common(n))

        return popular_tags
        
    def tags_with(self, word) -> list:
        """
        The method returns all unique tags that include the word given as the argument.
        Drop the duplicates. It is a list of the tags. Sort it by tag names alphabetically.
        """
        if not word:
            raise Exception('Enter the word!')
        
        tags_dict = {line[2] for line in self.data}
        tags_with_word = [tag for tag in tags_dict if word.lower() in tag.lower()]

        return sorted(tags_with_word)

    # bonus

    def uniq_tags(self) -> int:
        uniq_tags = {line[2] for line in self.data}
        return len(uniq_tags)

class Movies:
    """
    Analyzing data from movies.csv
    """
    def __init__(self, path_to_the_file):
        #хз че пока делать с тем, что нужно первую 1000 из 16000, пока сделал так,
        #   потом можно будет файл обрезать или в тупую циклом
        try:
            self.path = path_to_the_file
            with open(self.path, 'r') as file:
                self.data = [line for line in file]
                self.data = self.data[1:1001]
        except FileNotFoundError:
            raise Exception('File not found!')

    def clear_data(self) -> None:
        #очистка данных
        flag = 0
        self.raw_data = []
        for line in self.data:
            buff = ''
            for ch in line:
                if ch == '"':
                    flag = not(flag)
                if ch == ',' and not flag:
                    ch = '@'     
                buff+=ch 
            self.raw_data.append(buff)
        self.raw_data = [line.split('@') for line in self.raw_data]
        for row in self.raw_data:
            row[-1] = row[-1].rstrip('\n')
        self.data = self.raw_data
        self.data = [[field[1:-1] if len(field) >= 2 and field[0] == field[-1] == '"' else field for field in row] for row in self.data]
        

    def dist_by_release(self) -> dict:
        """
        The method returns a dict or an OrderedDict where the keys are years and the values are counts. 
        You need to extract years from the titles. Sort it by counts descendingly.
        """
        
        #  проходимся по data,
        #  с помощью регулярки ищем в названии фильма год,
        #  добавляем в массив,
        #  подсчитываем количество фильмов, вышедших в каждом году и сортируем

        release_years = []

        for line in self.data:
            title = line[1]
            year = re.search(r'\((\d{4})\)', title)
            if year:
                release_years.append(year.group(1))
            else:
                raise Exception('Error! The release year is missing!')
        return dict(Counter(release_years).most_common())    
        
    
    def dist_by_genres(self) -> dict:
        """
        The method returns a dict where the keys are genres and the values are counts.
     Sort it by counts descendingly.
        """
        # создаём список вида [['жанр', 'жанр'], ['жанр', 'жанр']]:

        splitted_genres = [line[:-1] + line[-1].split('|') for line in self.raw_data]

        genres = [line[2:] for line in splitted_genres]

        # слепляем его в один список:
        onion = [item for sub in genres for item in sub]

        # считаем количесво каждого жанра и сортируем
        sorted_by_genres = dict(Counter(onion).most_common())
        return sorted_by_genres
        

    def most_genres(self, n) -> dict:
        """
        The method returns a dict with top-n movies where the keys are movie titles and 
        the values are the number of genres of the movie. Sort it by numbers descendingly.
        """

        movies = {row[1]: len(row[2].split('|')) for row in self.data}
        top = sorted(movies.items(), key=lambda kv: kv[1], reverse=True)[:n]
        return dict(top)



class Links:
    """
    Analyzing data from links.csv
    """

    def __init__(self, path_to_the_file):
        self.data = []

        with open(path_to_the_file, encoding="utf-8-sig") as file:
            next(file)
            for line in file:
                if len(self.data) >= 1000:
                    break

                movie_id, imdb_id, tmdb_id = line.strip().split(",")
                self.data.append({
                    "movieId": movie_id,
                    "imdbId": imdb_id,
                    "tmdbId": tmdb_id,
                })

        #загружаем сохраненные данные в кэш, чтобы не повторять при каждом запуске 1000 API-запросов 
        #не знаю как потом на проверке оставлять
        self.cache_path = os.path.join(
            os.path.dirname(os.path.abspath(path_to_the_file)),
            "imdb_cache.json",
        )

        self.cache = {}
        if os.path.isfile(self.cache_path):
            with open(self.cache_path, encoding="utf-8") as file:
                self.cache = json.load(file)

    #нашла в чатике DS часть кода и кинула ее в codex, возможно можно было проще эту функцую сделать
    def get_imdb(self, list_of_movies, list_of_fields):
        """
        Return lists [movieId, field1, field2, ...].
        Sort by movieId descendingly.
        Missing values are returned as None.
        """
        allowed_fields = {
            "Title",
            "Director",
            "Budget",
            "Cumulative Worldwide Gross",
            "Runtime",
        }

        for field in list_of_fields:
            if field not in allowed_fields:
                raise ValueError(f"Неизвестное поле: {field}")

        imdb_ids = {
            int(row["movieId"]): "tt" + row["imdbId"]
            for row in self.data
        }

        for movie_id in list_of_movies:
            if movie_id not in imdb_ids:
                raise ValueError(
                    f"Фильм {movie_id} не найден "
                    "в первых 1000 записях links.csv"
                )

        query = """
        query GetMovieData($id: ID!) {
          title(id: $id) {
            titleText {
              text
            }
            productionBudget {
              budget {
                amount
                currency
              }
            }
            lifetimeGross(boxOfficeArea: WORLDWIDE) {
              total {
                amount
                currency
              }
            }
            runtime {
              seconds
            }
            principalCredits {
              category {
                id
              }
              credits {
                name {
                  nameText {
                    text
                  }
                }
              }
            }
          }
        }
        """

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/139.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Origin": "https://www.imdb.com",
            "Referer": "https://www.imdb.com/",
        }

        imdb_info = []

        missing_ids = {
            movie_id
            for movie_id in list_of_movies
            if imdb_ids[movie_id] not in self.cache
        }
        total = len(missing_ids)
        loaded = 0

        with requests.Session() as session:
            for movie_id in sorted(list_of_movies, reverse=True):
                imdb_id = imdb_ids[movie_id]

                if imdb_id not in self.cache:
                    print(
                        f"Загрузка {loaded + 1}/{total}: "
                        f"movieId={movie_id}",
                        flush=True,
                    )

                    response = session.post(
                        "https://api.graphql.imdb.com/",
                        json={
                            "query": query,
                            "variables": {"id": imdb_id},
                        },
                        headers=headers,
                        timeout=30,
                    )

                    response.raise_for_status()

                    if not response.content:
                        raise ValueError(
                            f"IMDb вернул пустой ответ "
                            f"для фильма {movie_id}. "
                            f"Статус: {response.status_code}"
                        )

                    try:
                        answer = response.json()
                    except ValueError:
                        raise ValueError(
                            f"IMDb вернул не JSON "
                            f"для фильма {movie_id}"
                        ) from None

                    if answer.get("errors"):
                        messages = [
                            error.get("message", "Неизвестная ошибка")
                            for error in answer["errors"]
                        ]
                        raise ValueError(
                            "Ошибка API IMDb: " + "; ".join(messages)
                        )

                    movie = (answer.get("data") or {}).get("title")

                    if movie is None:
                        raise ValueError(
                            f"IMDb не нашёл фильм {imdb_id}"
                        )

                    title = (movie.get("titleText") or {}).get("text")

                    directors = []

                    for section in movie.get("principalCredits") or []:
                        category = section.get("category") or {}

                        if category.get("id") != "director":
                            continue

                        for credit in section.get("credits") or []:
                            name = (
                                (credit.get("name") or {})
                                .get("nameText") or {}
                            ).get("text")

                            if name and name not in directors:
                                directors.append(name)

                    budget = (
                        (movie.get("productionBudget") or {})
                        .get("budget") or {}
                    ).get("amount")

                    gross = (
                        (movie.get("lifetimeGross") or {})
                        .get("total") or {}
                    ).get("amount")

                    seconds = (
                        movie.get("runtime") or {}
                    ).get("seconds")

                    runtime = None
                    if seconds is not None:
                        runtime = seconds // 60

                    self.cache[imdb_id] = {
                        "Title": title,
                        "Director": ", ".join(directors) or None,
                        "Budget": budget,
                        "Cumulative Worldwide Gross": gross,
                        "Runtime": runtime,
                    }

                    temporary_path = self.cache_path + ".tmp"

                    with open(
                        temporary_path, "w", encoding="utf-8"
                    ) as file:
                        json.dump(
                            self.cache,
                            file,
                            ensure_ascii=False,
                            indent=2,
                        )

                    os.replace(temporary_path, self.cache_path)
                    loaded += 1

                values = self.cache[imdb_id]
                result = [movie_id]

                for field in list_of_fields:
                    result.append(values[field])

                imdb_info.append(result)

        return imdb_info

    def top_directors(self, n):
        """
        The method returns a dict with top-n directors where the keys are directors and 
        the values are numbers of movies created by them. Sort it by numbers descendingly.
        """
        if not isinstance(n, int):
            raise TypeError("n должно быть целым числом")

        if n < 0:
            raise ValueError("n не должно быть отрицательным")

        movie_ids = []
        for row in self.data:
            movie_id = int(row["movieId"])
            movie_ids.append(movie_id)
        movies = self.get_imdb(movie_ids, ["Director"])

        names = []
        for movie in movies:
            if movie[1] is not None:
                names.extend(movie[1].split(", "))

        directors = dict(Counter(names).most_common(n))
        return directors

    def most_expensive(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are their budgets. Sort it by budgets descendingly.
        """
        if not isinstance(n, int):
            raise TypeError("n должно быть целым числом")

        if n < 0:
            raise ValueError("n не должно быть отрицательным")

        movie_ids = []
        for row in self.data:
            movie_id = int(row["movieId"])
            movie_ids.append(movie_id)
        movies = self.get_imdb(movie_ids, ["Title", "Budget"])

        budgets = {}
        for movie in movies:
            if movie[1] is not None and movie[2] is not None:
                budgets[movie[1]] = movie[2]

        budgets = dict(sorted(budgets.items(), key=lambda item: item[1], reverse=True)[:n])
        return budgets

    def most_profitable(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are the difference between cumulative worldwide gross and budget.
        Sort it by the difference descendingly.
        """
        if not isinstance(n, int):
            raise TypeError("n должно быть целым числом")

        if n < 0:
            raise ValueError("n не должно быть отрицательным")

        movie_ids = []
        for row in self.data:
            movie_id = int(row["movieId"])
            movie_ids.append(movie_id)
        movies = self.get_imdb(movie_ids, ["Title", "Budget", "Cumulative Worldwide Gross"])

        profits = {}
        for movie in movies:
            if movie[1] is not None and movie[2] is not None and movie[3] is not None:
                profits[movie[1]] = movie[3] - movie[2]

        profits = dict(sorted(profits.items(), key=lambda item: item[1], reverse=True)[:n])
        return profits

    def longest(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are their runtime. If there are more than one version – choose any.
        Sort it by runtime descendingly.
        """
        if not isinstance(n, int):
            raise TypeError("n должно быть целым числом")

        if n < 0:
            raise ValueError("n не должно быть отрицательным")

        movie_ids = []
        for row in self.data:
            movie_id = int(row["movieId"])
            movie_ids.append(movie_id)
        movies = self.get_imdb(movie_ids, ["Title", "Runtime"])

        runtimes = {}
        for movie in movies:
            if movie[1] is not None and movie[2] is not None:
                runtimes[movie[1]] = movie[2]

        runtimes = dict(sorted(runtimes.items(), key=lambda item: item[1], reverse=True)[:n])
        return runtimes

    def top_cost_per_minute(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are the budgets divided by their runtime.
        The budgets can be in different currencies – do not pay attention to it.
        The values should be rounded to 2 decimals.
        Sort it by the division descendingly.
        """
        if not isinstance(n, int):
            raise TypeError("n должно быть целым числом")

        if n < 0:
            raise ValueError("n не должно быть отрицательным")

        movie_ids = []
        for row in self.data:
            movie_id = int(row["movieId"])
            movie_ids.append(movie_id)
        movies = self.get_imdb(movie_ids, ["Title", "Budget", "Runtime"])

        costs = {}
        for movie in movies:
            if movie[1] is not None and movie[2] is not None and movie[3] is not None and movie[3] > 0:
                costs[movie[1]] = round(movie[2]/movie[3], 2)

        costs = dict(sorted(costs.items(), key=lambda item: item[1], reverse=True)[:n])
        return costs




class Ratings:
    """
    Analyzing data from ratings.csv
    """
    def __init__(self, path_to_the_file, movies_path):
        """
        Put here any fields that you think you will need.
        """
        self.path_to_the_file = path_to_the_file
        self.movies = self.Movies(self)
        self.users = self.Users(self)


    def read_file(self):
        with open(self.path_to_the_file, encoding='utf-8') as file:
            next(file, None)
            yield from file
    
    class Movies:
        def __init__(self, ratings):
            self.ratings = ratings    

        def dist_by_year(self):
            """
            The method returns a dict where the keys are years and the values are counts. 
            Sort it by years ascendingly. You need to extract years from timestamps.
            """
            ratings_by_year = {}
            for line in self.ratings.read_file():
                if not line:
                    raise ValueError("Пустая строка")
                line_listed = line.split(",")
                rating = dt.datetime.fromtimestamp(int(line_listed[3]))

                ratings_by_year[rating.year] = ratings_by_year.get(rating.year, 0) + 1
            sorted_ratings_by_year = dict(sorted(ratings_by_year.items()))
            return sorted_ratings_by_year
        
        def dist_by_rating(self):
            """
            The method returns a dict where the keys are ratings and the values are counts.
         Sort it by ratings ascendingly.
            """
            ratings_distribution = {}
            for line in self.ratings.read_file():
                if not line:
                    raise ValueError("Пустая строка")
                line_listed = line.split(",")
                rating = float(line_listed[2])
                ratings_distribution[rating] = ratings_distribution.get(rating, 0) + 1
            sorted_ratings_distribution = dict(sorted(ratings_distribution.items()))
            return sorted_ratings_distribution
        
        def top_by_num_of_ratings(self, n):
            """
            The method returns top-n movies by the number of ratings. 
            It is a dict where the keys are movie titles and the values are numbers.
     Sort it by numbers descendingly.
            """
            movies_ratings_amout = {}
            for line in self.ratings.read_file():
                if not line:
                    raise ValueError("Пустая строка")
                line_listed = line.split(",")
                movies_ratings_amout[line_listed[1]] = movies_ratings_amout.get(line_listed[1], 0) + 1
            sorted_movies_ratings_amount = dict(sorted(movies_ratings_amout.items(), key=lambda x: x[1], reverse=True)[:n])
            return sorted_movies_ratings_amount
        
        def top_by_ratings(self, n, metric=average):
            """
            The method returns top-n movies by the average or median of the ratings.
            It is a dict where the keys are movie titles and the values are metric values.
            Sort it by metric descendingly.
            The values should be rounded to 2 decimals.
            """
            movies_ratings = {}
            for line in self.ratings.read_file():
                if not line:
                    raise ValueError("Пустая строка")
                line_listed = line.split(",")
                movies_ratings.setdefault(line_listed[1], []).append(line_listed[2])
            metrics = {movie_id: metric(movie_rating) for movie_id, movie_rating in movies_ratings.items()}
            sorted_movies_ratings = dict(sorted(metrics.items(), key=lambda x: x[1], reverse=True)[:n])
            return sorted_movies_ratings
        
        def top_controversial(self, n):
            """
            The method returns top-n movies by the variance of the ratings.
            It is a dict where the keys are movie titles and the values are the variances.
          Sort it by variance descendingly.
            The values should be rounded to 2 decimals.
            """
            movies_ratings = {}
            for line in self.ratings.read_file():
                if not line:
                    raise ValueError("Пустая строка")
                line_listed = line.split(",")
                movies_ratings.setdefault(line_listed[1], []).append(line_listed[2])
            variances = {movie_id: variance(values) for movie_id, values in movies_ratings.items()}
            sorted_movies_ratings = dict(sorted(variances.items(), key=lambda x: x[1], reverse=True)[:n])
            return sorted_movies_ratings

    class Users(Movies):
        """
        In this class, three methods should work. 
        The 1st returns the distribution of users by the number of ratings made by them.
        The 2nd returns the distribution of users by average or median ratings made by them.
        The 3rd returns top-n users with the biggest variance of their ratings.
     Inherit from the class Movies. Several methods are similar to the methods from it.
        """

        def _ratings_by_user(self):
            """Group numeric ratings by integer user ID."""
            users = {}
            for line in self.ratings.read_file():
                fields = line.strip().split(",")
                user_id = int(fields[0])
                rating = float(fields[2])
                users.setdefault(user_id, []).append(rating)
            return users

        def dist_by_num_of_ratings(self):
            """Rating count -> user count, ordered by rating count ascending."""
            distribution = {}
            for values in self._ratings_by_user().values():
                count = len(values)
                distribution[count] = distribution.get(count, 0) + 1
            return dict(sorted(distribution.items()))

        def dist_by_ratings(self, metric=average):
            """Mean/median rating -> user count, ordered by rating ascending."""
            distribution = {}
            for values in self._ratings_by_user().values():
                score = round(metric(values), 2)
                distribution[score] = distribution.get(score, 0) + 1
            return dict(sorted(distribution.items()))

        def top_controversial(self, n):
            """Return top-n user IDs and variances, ordered by variance descending."""
            if not isinstance(n, int) or isinstance(n, bool):
                raise TypeError("n должно быть целым числом")
            if n < 0:
                raise ValueError("n не должно быть отрицательным")
            variances = {
                user_id: variance(values)
                for user_id, values in self._ratings_by_user().items()
            }
            return dict(
                sorted(variances.items(), key=lambda item: item[1], reverse=True)[:n]
            )


