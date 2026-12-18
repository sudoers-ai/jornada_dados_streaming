# -*- coding: utf-8 -*-
"""
Chamado j3: o total de pedidos do dia e a contagem por minuto.

Le o movimento que o consumidor gravou e conta. Rode:

    make rodar f=chamados/j3.py
"""
import datetime as dt

from liga.pg import conexao


def carregar_movimento():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT seq, id_pedido, ts_evento FROM chamados.lote_dup ORDER BY seq")
    cols = ["seq", "id_pedido", "ts_evento"]
    evs = [dict(zip(cols, r)) for r in cur.fetchall()]
    con.close()
    return evs


def main():
    movimento = carregar_movimento()

    total = len(movimento)
    cont = {}
    for e in movimento:
        m = dt.datetime.fromisoformat(e["ts_evento"]).replace(second=0, microsecond=0).isoformat()
        cont[m] = cont.get(m, 0) + 1

    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.total_j3, chamados.contagem_j3;")
    cur.execute("CREATE TABLE chamados.total_j3 (total int);")
    cur.execute("CREATE TABLE chamados.contagem_j3 (minuto text PRIMARY KEY, pedidos int);")
    cur.execute("INSERT INTO chamados.total_j3 VALUES (%s)", (total,))
    for m, n in cont.items():
        cur.execute("INSERT INTO chamados.contagem_j3 VALUES (%s, %s)", (m, n))
    con.close()
    print("total de pedidos: %d" % total)


if __name__ == "__main__":
    main()
