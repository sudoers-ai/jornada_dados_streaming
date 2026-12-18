# -*- coding: utf-8 -*-
"""
Chamado p1: dois relatorios contam os pedidos do fluxo.

O painel (Paulo) e a diretoria leem o mesmo topico 'pedidos' (3 particoes) e
contam os pedidos do dia. Rode:

    make rodar f=chamados/p1.py
"""
from liga.pg import conexao

PARTICOES = 3

# cada relatorio e um consumidor; o group.id diz a que GRUPO ele pertence.
# Consumidores do MESMO grupo dividem as particoes entre si (um nao le o que o
# outro leu). Consumidores de grupos DIFERENTES leem, cada um, o fluxo inteiro.
GRUPO = {
    "painel": "relatorios",
    "diretoria": "relatorios",
}


def particoes_do_relatorio(relatorio):
    """As particoes que o Kafka entrega a este relatorio, pela atribuicao por faixa."""
    grupo = GRUPO[relatorio]
    membros = sorted(r for r, g in GRUPO.items() if g == grupo)
    i = membros.index(relatorio)
    n = len(membros)
    base, resto = PARTICOES // n, PARTICOES % n
    inicio = i * base + min(i, resto)
    quantidade = base + (1 if i < resto else 0)
    return list(range(inicio, inicio + quantidade))


def main():
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT id_pedido, particao FROM chamados.particoes")
    topico = cur.fetchall()

    cur.execute("DROP TABLE IF EXISTS chamados.visto_p1;")
    cur.execute("CREATE TABLE chamados.visto_p1 (relatorio text, id_pedido int);")
    for relatorio in GRUPO:
        minhas = particoes_do_relatorio(relatorio)
        vistos = [idp for idp, p in topico if p in minhas]
        for idp in vistos:
            cur.execute("INSERT INTO chamados.visto_p1 VALUES (%s, %s)", (relatorio, idp))
        print("%s leu %d pedidos (particoes %s)" % (relatorio, len(vistos), minhas))
    con.close()


if __name__ == "__main__":
    main()
