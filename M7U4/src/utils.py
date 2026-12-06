import os

from dotenv import load_dotenv
from neo4j import GraphDatabase


def load_neo4j_config() -> tuple[str | None, str | None, str | None]:
    load_dotenv()
    return (
        os.getenv("NEO4J_URI"),
        os.getenv("NEO4J_USERNAME"),
        os.getenv("NEO4J_PASSWORD"),
    )


def mask_password(password: str | None) -> str:
    if not password:
        return "None"
    return "*" * len(password)


def validate_config(
    uri: str | None, username: str | None, password: str | None
) -> bool:
    return all([uri, username, password])


def test_neo4j_connection(uri: str, username: str, password: str) -> dict[str, str]:
    with GraphDatabase.driver(uri, auth=(username, password)) as driver:
        driver.verify_connectivity()
        with driver.session() as session:
            result = session.run(
                "CALL dbms.components() YIELD versions RETURN 'Connection Successful!' AS message, versions[0] AS version LIMIT 1"
            )
            record = result.single()

    return {"Status": record["message"], "Neo4j Version": record["version"]}
