from db_config import make_driver

driver = make_driver()
print("Connected to Neo4j AuraDB successfully!")
with driver.session() as session:
    count = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
    print(f"Nodes in database: {count}")
driver.close()
