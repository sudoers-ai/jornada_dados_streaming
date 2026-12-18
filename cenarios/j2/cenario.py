# -*- coding: utf-8 -*-
"""j2: o painel retoma de um offset salvo e perde os eventos anteriores."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.fluxo import contagem_por_minuto
from liga.pg import conexao

OFFSET = 200


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def abrir():
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.offset_salvo, chamados.contagem_j2;")
    cur.execute("CREATE TABLE chamados.offset_salvo (pos int);")
    cur.execute("INSERT INTO chamados.offset_salvo VALUES (%s)", (OFFSET,))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.offset_salvo, chamados.contagem_j2;")
    con.close()


def conferir(aberto_em):
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.offset_salvo') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.offset_salvo sumiu: abra o chamado de novo (make cenario c=j2)")
    cur.execute("SELECT pos FROM chamados.offset_salvo")
    pos = cur.fetchone()[0]
    out = [(pos == OFFSET, "o offset salvo continua %s (nao mexa nele, mexa no script)" % pos)]
    cur.execute("SELECT to_regclass('chamados.contagem_j2') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.contagem_j2: rode o script (make rodar f=chamados/j2.py)"))
        return out
    cur.execute("SELECT minuto, pedidos FROM chamados.contagem_j2")
    tem = {str(m): int(n) for m, n in cur.fetchall()}
    con.close()
    certo = contagem_por_minuto(_eventos())
    soma = sum(tem.values())
    out.append((tem == certo,
                "a contagem cobre o fluxo inteiro: %d pedidos em %d minuto(s) (esperado %d em %d)"
                % (soma, len(tem), sum(certo.values()), len(certo))))
    return out
