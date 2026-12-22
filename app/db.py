"""Accès base de données : PostgreSQL en déploiement, SQLite pour les tests."""
import os
import sqlite3

SEED = [("Clavier", 250), ("Souris", 120), ("Ecran", 1800)]


def url():
    return os.environ.get("DATABASE_URL", "sqlite:///demo.db")


def query(sql, params=()):
    """Exécute une requête paramétrée (marqueur '?')."""
    target = url()
    if target.startswith("sqlite:///"):
        conn = sqlite3.connect(target.removeprefix("sqlite:///"))
    else:
        import psycopg
        conn = psycopg.connect(target)
        sql = sql.replace("?", "%s")
    try:
        cur = conn.cursor()
        # Sans paramètre, psycopg ne doit pas interpréter les '%' de la requête.
        cur.execute(sql, params) if params else cur.execute(sql)
        rows = cur.fetchall() if cur.description else []
        conn.commit()
        return rows
    finally:
        conn.close()


def init():
    query("CREATE TABLE IF NOT EXISTS products (name TEXT PRIMARY KEY, price INTEGER NOT NULL)")
    for name, price in SEED:
        query("INSERT INTO products (name, price) VALUES (?, ?) ON CONFLICT (name) DO NOTHING",
              (name, price))
