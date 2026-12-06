def average(ratings_list: list[float | str]) -> float:
    if not ratings_list:
        raise ValueError("Список оценок пуст")

    values = [float(num) for num in ratings_list]
    return round(sum(values) / len(values), 2)


def median(ratings_list: list[float | str]) -> float:
    if not ratings_list:
        raise ValueError("Список оценок пуст")

    values = sorted(float(num) for num in ratings_list)
    n = len(values)

    if n % 2 == 0:
        result = (values[n // 2 - 1] + values[n // 2]) / 2
    else:
        result = values[n // 2]

    return round(result, 2)


def variance(ratings_list: list[float | str]) -> float:
    if not ratings_list:
        raise ValueError("Список оценок пуст")

    values = [float(num) for num in ratings_list]
    mean = sum(values) / len(values)

    return average([(num - mean) ** 2 for num in values])