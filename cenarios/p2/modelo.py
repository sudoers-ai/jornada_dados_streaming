# -*- coding: utf-8 -*-
"""
Chamado p2: pedidos por minuto, pela hora do evento, tratando quem chega atrasado.

Monta a contagem por minuto (janela fixa de 1 min, pela hora do evento) e separa
o que chegou atrasado demais. Rode:

    make rodar f=chamados/p2.py
"""
import datetime as dt

from liga.pg import conexao

# quanto tempo a janela espera por um pedido atrasado antes de fechar (a "watermark").
TOLERANCIA_S = 0


def main():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT id_pedido, ts_evento, atraso_s FROM chamados.chegadas")
    chegadas = cur.fetchall()

    janela, atrasados = {}, 0
    for id_pedido, ts_evento, atraso_s in chegadas:
        if atraso_s > TOLERANCIA_S:
            atrasados += 1                       # chegou depois da tolerancia: fica de fora
            continue
        minuto = dt.datetime.fromisoformat(ts_evento).replace(second=0, microsecond=0).isoformat()
        janela[minuto] = janela.get(minuto, 0) + 1

    cur.execute("DROP TABLE IF EXISTS chamados.janela_p2, chamados.atrasados_p2;")
    cur.execute("CREATE TABLE chamados.janela_p2 (minuto text PRIMARY KEY, pedidos int);")
    cur.execute("CREATE TABLE chamados.atrasados_p2 (total int);")
    for m, n in janela.items():
        cur.execute("INSERT INTO chamados.janela_p2 VALUES (%s, %s)", (m, n))
    cur.execute("INSERT INTO chamados.atrasados_p2 VALUES (%s)", (atrasados,))
    con.close()
    print("%d pedidos na janela, %d atrasados" % (sum(janela.values()), atrasados))


if __name__ == "__main__":
    main()
