import os
import psycopg
from psycopg.rows import dict_row
from pgvector.psycopg import register_vector

def connect():
    conn=psycopg.connect(os.environ["DATABASE_URL"],row_factory=dict_row)
    register_vector(conn)
    return conn

if __name__=="__main__":
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with open("schema.sql") as f: conn.execute(f.read())
