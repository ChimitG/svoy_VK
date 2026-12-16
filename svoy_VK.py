import argparse
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from generator import generate_people, generate_friendships
from queries import (get_friends, get_common_friends,
                     get_distance_two, get_recommendations,
                     create_driver, load_data, get_counts)


def main():
    parser = argparse.ArgumentParser(description="Свой Вк")
    parser.add_argument("--people", type=int, default=50)
    parser.add_argument("--edges", type=int, default=150)
    parser.add_argument("--seed", type=int, default=123)
    parser.add_argument("--load", action="store_true", help="Загрузить данные")
    parser.add_argument("--friends", type=int, help="id пользователя: список друзей")
    parser.add_argument("--common", nargs=2, type=int, metavar=("A", "B"),
                        help="общие друзья двух пользователей")
    parser.add_argument("--distance2", type=int, help="пользователи на расстоянии 2")
    parser.add_argument("--recommend", type=int, help="рекомендации для пользователя")
    parser.add_argument("--limit", type=int, default=None, help="лимит рекомендаций")
    args = parser.parse_args()

    driver = create_driver(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    try:
        with driver.session() as session:
            if args.load:
                people = generate_people(args.people, args.seed)
                friendships = generate_friendships(people, args.edges, args.seed + 1)
                load_data(session, people, friendships)
                p, f = get_counts(session)
                print(f"Пользователей: {p}")
                print(f"Связей дружбы: {f}")

            if args.friends is not None:
                print(f"Друзья пользователя {args.friends}:")
                for row in get_friends(session, args.friends):
                    print(f"  {row['id']}: {row['name']}")

            if args.common:
                a, b = args.common
                print(f"Общие друзья пользователей {a} и {b}:")
                for row in get_common_friends(session, a, b):
                    print(f"  {row['id']}: {row['name']}")

            if args.distance2 is not None:
                print(f"Пользователи на расстоянии 2 от пользователя {args.distance2}:")
                for row in get_distance_two(session, args.distance2):
                    print(f"  {row['id']}: {row['name']}")

            if args.recommend is not None:
                print(f"Рекомендации для пользователя {args.recommend}:")
                for row in get_recommendations(session, args.recommend, args.limit):
                    names = ", ".join(row["common_names"])
                    print(f"  {row['id']}: {row['name']} "
                          f"(общих: {row['common_count']}; {names})")
    finally:
        driver.close()


if __name__ == "__main__":
    main()