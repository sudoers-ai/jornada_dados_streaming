# -*- coding: utf-8 -*-
"""
Chamado j1: o script de alerta de fraude (do antifraude).

Ele le o movimento e marca os pedidos em alerta de fraude. Rode:

    make rodar f=chamados/j1.py
"""
from liga.fluxo import alertas_fraude
from liga.pg import conexao


def carregar_movimento():
    # o lote de ONTEM, tirado do banco de manha
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT id_pedido, id_cliente, valor_centavos, ts_evento, ts_log, atraso_s "
                "FROM chamados.lote_batch ORDER BY id_pedido")
    cols = ["id_pedido", "id_cliente", "valor_centavos", "ts_evento", "ts_log", "atraso_s"]
    evs = [dict(zip(cols, r)) for r in cur.fetchall()]
    con.close()
    return evs


def main():
    movimento = carregar_movimento()
    alerta = alertas_fraude(movimento)
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.alertas_j1;")
    cur.execute("CREATE TABLE chamados.alertas_j1 (id_pedido int PRIMARY KEY);")
    for pid in alerta:
        cur.execute("INSERT INTO chamados.alertas_j1 VALUES (%s)", (pid,))
    con.close()
    print("%d pedidos em alerta" % len(alerta))


if __name__ == "__main__":
    main()
