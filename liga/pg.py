# -*- coding: utf-8 -*-
"""Conexao com o Postgres da loja (onde os jobs de streaming gravam o resultado)."""
import os

import psycopg2

_CFG = dict(host=os.getenv("PGHOST", "postgres"), dbname=os.getenv("PGDATABASE", "loja"),
            user=os.getenv("PGUSER", "sudoers"), password=os.getenv("PGPASSWORD", "password"),
            port=int(os.getenv("PGPORT", "5432")))


def conexao():
    con = psycopg2.connect(**_CFG)
    con.autocommit = True
    return con


def linhas(consulta, *args):
    con = conexao()
    try:
        cur = con.cursor()
        cur.execute(consulta, args or None)
        try:
            return cur.fetchall()
        except psycopg2.ProgrammingError:
            return []
    finally:
        con.close()


def valor(consulta, *args):
    r = linhas(consulta, *args)
    return r[0][0] if r and r[0] else None


def existe_tabela(schema, nome):
    return bool(valor("SELECT to_regclass(%s) IS NOT NULL", "%s.%s" % (schema, nome)))
