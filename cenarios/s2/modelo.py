# -*- coding: utf-8 -*-
"""
Chamado s2: o consumidor firme, que nao perde nem duplica mesmo caindo no meio.

Le o fluxo em lotes de 100, grava cada pedido em chamados.processados_s2 e
confirma (commit) o offset do lote. No meio do caminho o job CAI (em
chamados.falha_s2) e retoma do ultimo offset confirmado. Rode:

    make rodar f=chamados/s2.py
"""
from liga.pg import conexao

LOTE = 100

# a ordem entre gravar e confirmar o offset:
#   "commit_primeiro"  confirma o offset e depois grava
#   "escreve_primeiro" grava e depois confirma
ORDEM = "commit_primeiro"


def main():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT seq, id_pedido FROM chamados.fluxo_s2 ORDER BY seq")
    fluxo = cur.fetchall()
    cur.execute("SELECT em_seq FROM chamados.falha_s2")
    falha = cur.fetchone()[0]
    n = len(fluxo)
    nlotes = (n + LOTE - 1) // LOTE
    lote_da_queda = falha // LOTE

    cur.execute("DROP TABLE IF EXISTS chamados.processados_s2;")
    cur.execute("CREATE TABLE chamados.processados_s2 (id_pedido int PRIMARY KEY);")

    def gravar(b):
        for seq, id_pedido in fluxo[b * LOTE:(b + 1) * LOTE]:
            cur.execute("INSERT INTO chamados.processados_s2 VALUES (%s) ON CONFLICT DO NOTHING", (id_pedido,))

    offset = 0
    b = 0
    while b < lote_da_queda and b < nlotes:
        gravar(b); offset = (b + 1) * LOTE; b += 1
    # o lote da queda:
    if lote_da_queda < nlotes:
        if ORDEM == "commit_primeiro":
            offset = (lote_da_queda + 1) * LOTE          # confirma o offset...
            # ...e cai ANTES de gravar: o lote nunca e escrito
        else:
            gravar(lote_da_queda)                        # grava...
            # ...e cai ANTES de confirmar: o offset fica no inicio do lote
    # retoma do ultimo offset confirmado
    b = offset // LOTE
    while b < nlotes:
        gravar(b); offset = (b + 1) * LOTE; b += 1
    con.close()
    print("processados ate aqui (ordem=%s)" % ORDEM)


if __name__ == "__main__":
    main()
