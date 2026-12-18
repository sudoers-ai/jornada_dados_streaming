# -*- coding: utf-8 -*-
"""p1: dois relatorios no MESMO grupo de consumo dividem as particoes do topico."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.pg import conexao

PARTICOES = 3


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def abrir():
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.particoes, chamados.visto_p1;")
    cur.execute("CREATE TABLE chamados.particoes (id_pedido int PRIMARY KEY, id_cliente int, particao int);")
    for e in evs:
        cur.execute("INSERT INTO chamados.particoes VALUES (%s,%s,%s)",
                    (e["id_pedido"], e["id_cliente"], e["id_cliente"] % PARTICOES))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.particoes, chamados.visto_p1;")
    con.close()


def conferir(aberto_em):
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.particoes') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.particoes sumiu: abra o chamado de novo (make cenario c=p1)")
    cur.execute("SELECT id_pedido, id_cliente, particao FROM chamados.particoes")
    linhas = cur.fetchall()
    esperado = {e["id_pedido"]: e["id_cliente"] % PARTICOES for e in evs}
    intacto = (len(linhas) == len(evs)
               and all(p == esperado.get(idp) for idp, _, p in linhas)
               and {idp for idp, _, _ in linhas} == set(esperado))
    out = [(intacto,
            "o topico particionado continua intacto (%d pedidos em %d particoes; conserte o script, nao a tabela)"
            % (len(linhas), PARTICOES))]
    cur.execute("SELECT to_regclass('chamados.visto_p1') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.visto_p1: rode o script (make rodar f=chamados/p1.py)"))
        return out
    cur.execute("SELECT relatorio, id_pedido FROM chamados.visto_p1")
    por_rel = {}
    for rel, idp in cur.fetchall():
        por_rel.setdefault(rel, set()).add(idp)
    con.close()
    todos = set(esperado)
    out.append((len(por_rel) >= 2,
                "ha %d relatorio(s) lendo o fluxo (o painel e a diretoria)" % len(por_rel)))
    for rel in sorted(por_rel):
        out.append((por_rel[rel] == todos,
                    "o relatorio '%s' leu o fluxo inteiro: %d pedidos (esperado %d)"
                    % (rel, len(por_rel[rel]), len(todos))))
    return out
