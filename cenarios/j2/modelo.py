# -*- coding: utf-8 -*-
"""
Chamado j2: o painel de pedidos por minuto.

Retoma a leitura do fluxo e conta os pedidos por minuto. Rode:

    make rodar f=chamados/j2.py
"""
import datetime as dt

from liga import kafka_util as k
from liga.pg import conexao


def offset_salvo():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT pos FROM chamados.offset_salvo")
    pos = cur.fetchone()[0]
    con.close()
    return pos


def main():
    eventos = k.carregar_eventos()
    # retoma de onde o painel parou ontem
    inicio = offset_salvo()
    fluxo = eventos[inicio:]

    cont = {}
    for e in fluxo:
        m = dt.datetime.fromisoformat(e["ts_evento"]).replace(second=0, microsecond=0).isoformat()
        cont[m] = cont.get(m, 0) + 1

    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.contagem_j2;")
    cur.execute("CREATE TABLE chamados.contagem_j2 (minuto text PRIMARY KEY, pedidos int);")
    for m, n in cont.items():
        cur.execute("INSERT INTO chamados.contagem_j2 VALUES (%s, %s)", (m, n))
    con.close()
    print("%d pedidos contados em %d minutos" % (sum(cont.values()), len(cont)))


if __name__ == "__main__":
    main()
