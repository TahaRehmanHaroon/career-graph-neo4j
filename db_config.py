"""Shared Neo4j connection helper.

Credentials are read from Streamlit secrets (when deployed) or from the
environment / .env file (when running scripts locally).
"""
import os

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


def _get(key):
    """Look in st.secrets first, then in environment variables."""
    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key]).strip().strip('"').strip("'")
    except Exception:
        pass  # no Streamlit, or no secrets file: fall back to env vars
    value = os.getenv(key)
    return value.strip().strip('"').strip("'") if value else None


def get_credentials():
    uri = _get("NEO4J_URI")
    user = _get("NEO4J_USER") or _get("NEO4J_USERNAME") or "neo4j"
    password = _get("NEO4J_PASSWORD")

    missing = [k for k, v in (("NEO4J_URI", uri), ("NEO4J_PASSWORD", password)) if not v]
    if missing:
        raise RuntimeError(
            f"Missing credentials: {', '.join(missing)}. "
            "Add them to Streamlit secrets (deployed) or to your .env file (local)."
        )
    if not uri.startswith(("neo4j+s://", "neo4j+ssc://", "bolt+s://", "neo4j://", "bolt://")):
        raise RuntimeError(
            f"NEO4J_URI looks wrong: '{uri}'. It must start with neo4j+s:// "
            "(example: neo4j+s://abcd1234.databases.neo4j.io)."
        )
    return uri, user, password


def make_driver():
    """Create a driver and confirm the database is reachable."""
    uri, user, password = get_credentials()
    driver = GraphDatabase.driver(
        uri,
        auth=(user, password),
        keep_alive=True,
        max_connection_lifetime=180,  # AuraDB drops idle connections; recycle early
        connection_timeout=30,
    )
    try:
        driver.verify_connectivity()
    except Exception as exc:
        driver.close()
        raise RuntimeError(
            f"Cannot reach Neo4j at {uri}. Check that the instance is Running "
            "(AuraDB Free pauses after 3 days of inactivity and is deleted after 30 "
            "days paused) and that the URI, username and password are correct. "
            f"Original error: {type(exc).__name__}"
        ) from exc
    return driver
