# -*- coding: utf-8 -*-
"""
Chamado p3: o historico de pedidos de cada cliente, na ordem em que aconteceram.

O produtor publica os pedidos no topico com uma CHAVE de particao. O consumidor
le particao por particao e monta, para cada cliente, a ordem dos seus pedidos.
Rode:

    make rodar f=chamados/p3.py
"""
from liga.pg import conexao

PARTICOES = 3
UF_PARTICAO = {"SP": 0, "MG": 1, "RJ": 2}

# a chave que decide em qual particao cada pedido cai.
CHAVE = "uf"


def particao(id_cliente, uf):
    if CHAVE == "uf":
        return UF_PARTICAO[uf]
    return id_cliente % PARTICOES


def main():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT seq, id_pedido, id_cliente, uf FROM chamados.log_p3 ORDER BY seq")
    log = cur.fetchall()

    # o consumidor le uma particao de cada vez, na ordem do log dentro dela
    ordem = {}
    for p in range(PARTICOES):
        for seq, id_pedido, id_cliente, uf in log:
            if particao(id_cliente, uf) == p:
                ordem.setdefault(id_cliente, []).append(id_pedido)

    cur.execute("DROP TABLE IF EXISTS chamados.ordem_p3;")
    cur.execute("CREATE TABLE chamados.ordem_p3 (id_cliente int, id_pedido int, pos int);")
    for id_cliente, pedidos in ordem.items():
        for pos, id_pedido in enumerate(pedidos):
            cur.execute("INSERT INTO chamados.ordem_p3 VALUES (%s, %s, %s)", (id_cliente, id_pedido, pos))
    con.close()
    print("ordem montada para %d clientes (chave=%s)" % (len(ordem), CHAVE))


if __name__ == "__main__":
    main()
