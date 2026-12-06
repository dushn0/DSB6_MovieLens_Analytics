from my_math import average, median, variance
import datetime as dt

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

    class Users:
        def __init__(self, ratings):
            self.ratings = ratings
        """
        In this class, three methods should work. 
        The 1st returns the distribution of users by the number of ratings made by them.
        The 2nd returns the distribution of users by average or median ratings made by them.
        The 3rd returns top-n users with the biggest variance of their ratings.
     Inherit from the class Movies. Several methods are similar to the methods from it.
        """
