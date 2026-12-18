# -*- coding: utf-8 -*-
"""
Chamado s3: o estado atual dos clientes, reconstruido do fluxo de CDC.

O Debezium manda cada mudanca do banco (c=cria, u=atualiza, d=apaga) como um
evento. Este consumidor aplica os eventos e reconstroi a cidade atual de cada
cliente em chamados.estado_s3. Rode:

    make rodar f=chamados/s3.py
"""
from liga.pg import conexao

# por qual coluna ordenar os eventos antes de aplicar:
#   "entrega" a ordem em que chegaram ao consumidor
#   "lsn"     a ordem real no log de transacoes
ORDENAR_POR = "entrega"


def main():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT entrega, lsn, op, id_cliente, cidade FROM chamados.cdc_log_s3 "
                "ORDER BY " + ("lsn" if ORDENAR_POR == "lsn" else "entrega"))
    eventos = cur.fetchall()

    estado = {}
    for entrega, lsn, op, id_cliente, cidade in eventos:
        if op in ("c", "u"):
            estado[id_cliente] = cidade
        elif op == "d":
            estado.pop(id_cliente, None)

    cur.execute("DROP TABLE IF EXISTS chamados.estado_s3;")
    cur.execute("CREATE TABLE chamados.estado_s3 (id_cliente int PRIMARY KEY, cidade text);")
    for id_cliente, cidade in estado.items():
        cur.execute("INSERT INTO chamados.estado_s3 VALUES (%s, %s)", (id_cliente, cidade))
    con.close()
    print("estado com %d clientes (ordem=%s)" % (len(estado), ORDENAR_POR))


if __name__ == "__main__":
    main()
