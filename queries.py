from neo4j import GraphDatabase


def create_driver(uri, user, password):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    return driver


def create_constraints(session):
    session.run("""
        CREATE CONSTRAINT person_id_unique IF NOT EXISTS
        FOR (person:Person)
        REQUIRE person.id IS UNIQUE
    """).consume()


def save_person(session, person):
    session.run(
        """
        MERGE (person:Person {id: $id})
        SET person.name = $name,
            person.interests = $interests
        """,
        id=person["id"],
        name=person["name"],
        interests=person["interests"],
    ).consume()


def save_friendship(session, first_id, second_id):
    if first_id == second_id:
        raise ValueError("Пользователь не может дружить сам с собой")
    left_id, right_id = sorted((first_id, second_id))
    record = session.run(
        """
        MATCH (left:Person {id: $left_id})
        MATCH (right:Person {id: $right_id})
        MERGE (left)-[:FRIEND]->(right)
        RETURN count(*) AS saved
        """,
        left_id=left_id,
        right_id=right_id,
    ).single()
    if record is None or record["saved"] == 0:
        raise ValueError(f"Пользователи {left_id}/{right_id} не найдены")


def load_data(session, people, friendships):
    create_constraints(session)
    for p in people:
        save_person(session, p)
    for a, b in friendships:
        save_friendship(session, a, b)


def get_counts(session):
    people = session.run(
        "MATCH (p:Person) RETURN count(p) AS total"
    ).single()["total"]
    friendships = session.run(
        "MATCH ()-[:FRIEND]->() RETURN count(*) AS total"
    ).single()["total"]
    return people, friendships


def get_friends(session, person_id):
    result = session.run(
        """
        MATCH (:Person {id: $person_id})-[:FRIEND]-(friend:Person)
        RETURN friend.id AS id, friend.name AS name
        ORDER BY name, id
        """,
        person_id=person_id,
    )
    return [dict(r) for r in result]


def get_common_friends(session, first_id, second_id):
    result = session.run(
        """
        MATCH (a:Person {id: $first_id})-[:FRIEND]-(common:Person)-[:FRIEND]-(b:Person {id: $second_id})
        WHERE a <> b
        RETURN DISTINCT common.id AS id, common.name AS name
        ORDER BY name, id
        """,
        first_id=first_id,
        second_id=second_id,
    )
    return [dict(r) for r in result]


def get_distance_two(session, person_id):
    result = session.run(
        """
        MATCH (start:Person {id: $person_id})-[:FRIEND]-(mid:Person)-[:FRIEND]-(candidate:Person)
        WHERE candidate <> start
          AND NOT (start)-[:FRIEND]-(candidate)
        RETURN DISTINCT candidate.id AS id, candidate.name AS name
        ORDER BY name, id
        """,
        person_id=person_id,
    )
    return [dict(r) for r in result]


def get_recommendations(session, person_id, limit=None):
    query = """
        MATCH (start:Person {id: $person_id})-[:FRIEND]-(common:Person)-[:FRIEND]-(candidate:Person)
        WHERE candidate <> start
          AND NOT (start)-[:FRIEND]-(candidate)
        WITH candidate, collect(DISTINCT common) AS commons
        RETURN candidate.id AS id,
               candidate.name AS name,
               size(commons) AS common_count,
               [c IN commons | c.name] AS common_names
        ORDER BY common_count DESC, name ASC, id ASC
    """
    params = {"person_id": person_id}
    if limit is not None:
        query += " LIMIT $limit"
        params["limit"] = limit
    return [dict(r) for r in session.run(query, **params)]