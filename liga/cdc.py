# -*- coding: utf-8 -*-
"""
A sequencia DETERMINISTICA de mudancas no banco para a etapa de CDC.

A etapa 3 liga o Debezium na tabela loja.clientes e aplica, um a um, estes
comandos. O Debezium transforma cada mudanca em um evento no Kafka (c=create,
u=update, d=delete). Um consumidor reconstroi o estado atual em
stream.cdc_estado. A conferencia compara com a referencia daqui.

Como a sequencia e fixa, o resultado e o mesmo em qualquer maquina.
"""

# (operacao, id_cliente, cidade)  ->  'c' insere, 'u' atualiza a cidade, 'd' apaga
MUTACOES = [
    ("c", 1, "Sao Paulo"),
    ("c", 2, "Belo Horizonte"),
    ("c", 3, "Rio de Janeiro"),
    ("c", 4, "Campinas"),
    ("c", 5, "Niteroi"),
    ("u", 2, "Contagem"),
    ("u", 4, "Santos"),
    ("d", 5, None),
    ("u", 1, "Guarulhos"),
    ("d", 3, None),
]


def referencia_cdc():
    """Devolve (ops, estado): a contagem por operacao e o estado final por cliente."""
    ops = {"c": 0, "u": 0, "d": 0}
    estado = {}
    for op, cid, cidade in MUTACOES:
        ops[op] += 1
        if op == "c":
            estado[cid] = cidade
        elif op == "u":
            estado[cid] = cidade
        elif op == "d":
            estado.pop(cid, None)
    return ops, estado


def sql_mutacoes():
    """O SQL que a etapa aplica (um comando por linha, na ordem)."""
    linhas = []
    for op, cid, cidade in MUTACOES:
        if op == "c":
            linhas.append("INSERT INTO loja.clientes (id_cliente, cidade) VALUES (%d, '%s');" % (cid, cidade))
        elif op == "u":
            linhas.append("UPDATE loja.clientes SET cidade = '%s' WHERE id_cliente = %d;" % (cidade, cid))
        elif op == "d":
            linhas.append("DELETE FROM loja.clientes WHERE id_cliente = %d;" % cid)
    return "\n".join(linhas) + "\n"


if __name__ == "__main__":
    ops, estado = referencia_cdc()
    print("ops:", ops)
    print("estado final:", estado)
