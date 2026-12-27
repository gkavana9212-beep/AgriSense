
import os
import psycopg

connection = psycopg.connect(os.environ["DATABASE_URL"])

rows = connection.execute(
    "SELECT table_name FROM information_schema.tables "
    "WHERE table_schema = 'public' ORDER BY table_name"
).fetchall()

print("\n========== NEON DATABASE TABLES ==========")

for row in rows:
    print(row[0])

print("\nTotal tables:", len(rows))

connection.close()
