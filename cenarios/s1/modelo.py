# -*- coding: utf-8 -*-
"""
Chamado s1: o replay da regra de fraude corrigida.

A regra foi corrigida e precisamos reprocessar o historico. Este script le o
resultado que ja estava gravado e aplica a regra nova. Rode:

    make rodar f=chamados/s1.py
"""
from liga import kafka_util as k
from liga.fluxo import alertas_fraude
from liga.pg import conexao


def main():
    eventos = k.carregar_eventos()
    novos = alertas_fraude(eventos)              # a regra corrigida

    con = conexao(); cur = con.cursor()
    # parte do que ja estava gravado e acrescenta os alertas novos
    cur.execute("SELECT id_pedido FROM chamados.alertas_estado")
    resultado = {x for (x,) in cur.fetchall()}
    resultado |= novos

    cur.execute("DROP TABLE IF EXISTS chamados.alertas_s1;")
    cur.execute("CREATE TABLE chamados.alertas_s1 (id_pedido int PRIMARY KEY);")
    for idp in resultado:
        cur.execute("INSERT INTO chamados.alertas_s1 VALUES (%s)", (idp,))
    con.close()
    print("%d alertas depois do replay" % len(resultado))


if __name__ == "__main__":
    main()
