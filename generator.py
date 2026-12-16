import random

FIRST_NAMES = ["Артём", "Максим", "Евгений", "Анна", "Мария", "Ольга",
               "Дмитрий", "Елена", "Станислав", "Николай", "Чингис", "Ирина"]
LAST_NAMES = ["Николаев", "Петров", "Сидоров", "Дроздов", "Смирнов",
              "Александров", "Волков", "Алексеев", "Захаров", "Орлов"]
INTERESTS = ["игры", "спорт", "фильмы", "книги", "туризм",
             "шахматы", "фото", "кулинария", "рыбалка", "моделирование"]


def generate_people(count: int, seed: int = 123):
    rng = random.Random(seed)
    people = []
    for i in range(1, count + 1):
        name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
        interests = rng.sample(INTERESTS, k=rng.randint(1, 3))
        people.append({"id": i, "name": name, "interests": interests})
    return people


def generate_friendships(people, edges: int, seed: int = 123):
    rng = random.Random(seed)
    ids = [p["id"] for p in people]
    pairs = set()
    attempts = 0
    while len(pairs) < edges and attempts < edges * 100:
        attempts += 1
        a, b = rng.sample(ids, 2)
        if a == b:
            continue
        pairs.add(tuple(sorted((a, b))))
    return sorted(pairs)