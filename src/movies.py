from collections import Counter
import re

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
        self.raw_data = [line[:-1] + line[-1].split('|') for line in self.raw_data]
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
        return dict(Counter(release_years).most_common())    
        
    
    def dist_by_genres(self) -> dict:
        """
        The method returns a dict where the keys are genres and the values are counts.
     Sort it by counts descendingly.
        """
        # создаём список вида [['жанр', 'жанр'], ['жанр', 'жанр']]:
        genres = [line[2:] for line in self.data]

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

        movies = {row[1]: len(row[2:]) for row in self.data}
        top = sorted(movies.items(), key=lambda kv: kv[1], reverse=True)[:n]
        return dict(top)


def main():
    mov = Movies('movies.csv')
    mov.clear_data()

    # res = mov.data
    # with open('raw_data.csv', 'w') as file:
    #     for line in res:
    #         file.write(str(line) + '\n')


    # common = mov.dist_by_release()
    # print(common)

    # genres = mov.dist_by_genres()
    # print(genres)

    genres_each = mov.most_genres(100)
    print(genres_each)





if __name__ == '__main__':
    main()