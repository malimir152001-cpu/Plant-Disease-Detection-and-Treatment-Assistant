import os
import secrets
import re
from flask import request, g
from functools import lru_cache

URL = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")
MODE = "postgres" if URL else "browser"
LIMIT = 100
COOKIE = "plantcare_history_v1"


def owner():
    if not hasattr(g, "pc_owner"):
        key = request.cookies.get(COOKIE, "")
        if not re.fullmatch(r"[a-f0-9]{64}", key):
            key = secrets.token_hex(32)
            g.pc_new = True
        g.pc_owner = key
    return g.pc_owner


def set_cookie(response):
    if getattr(g, "pc_new", False):
        response.set_cookie(
            COOKIE,
            owner(),
            max_age=60 * 60 * 24 * 90,
            httponly=True,
            secure=request.is_secure or bool(os.getenv("VERCEL")),
            samesite="Lax",
        )
    return response


def connect():
    import psycopg

    return psycopg.connect(URL, connect_timeout=6, prepare_threshold=None)


@lru_cache(maxsize=1)
def initialize():
    with connect() as cn:
        cn.execute("SELECT pg_advisory_xact_lock(75915013)")
        cn.execute("""CREATE TABLE IF NOT EXISTS plantcare_history_v1 (
             id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
             visitor TEXT NOT NULL, payload JSONB NOT NULL,
             stored_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
        cn.execute(
            "CREATE INDEX IF NOT EXISTS plantcare_history_visitor ON plantcare_history_v1(visitor,id DESC)"
        )
    return True


def store(row):
    if not URL:
        return row
    from psycopg.types.json import Jsonb

    initialize()
    who = owner()
    with connect() as cn:
        result = cn.execute(
            "INSERT INTO plantcare_history_v1(visitor,payload) VALUES (%s,%s) RETURNING id",
            (who, Jsonb(row)),
        ).fetchone()[0]
        cn.execute(
            """DELETE FROM plantcare_history_v1 WHERE visitor=%s AND id IN
                (SELECT id FROM plantcare_history_v1 WHERE visitor=%s ORDER BY id DESC OFFSET %s)""",
            (who, who, LIMIT),
        )
    return dict(row, id=result)


def rows():
    if not URL:
        return []
    initialize()
    with connect() as cn:
        rr = cn.execute(
            "SELECT id,payload FROM plantcare_history_v1 WHERE visitor=%s ORDER BY id DESC LIMIT %s",
            (owner(), LIMIT),
        )
        return [dict(data, id=i) for i, data in rr]


def remove(row_id):
    initialize()
    with connect() as cn:
        return bool(
            cn.execute(
                "DELETE FROM plantcare_history_v1 WHERE visitor=%s AND id=%s",
                (owner(), row_id),
            ).rowcount
        )
