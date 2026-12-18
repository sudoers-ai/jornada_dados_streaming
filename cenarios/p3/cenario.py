# -*- coding: utf-8 -*-
"""p3: a chave de particao errada embaralha a ordem dos pedidos de cada cliente."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.fluxo import por_cliente
from liga.pg import conexao


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def abrir():
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.log_p3, chamados.ordem_p3;")
    cur.execute("CREATE TABLE chamados.log_p3 (seq int PRIMARY KEY, id_pedido int, id_cliente int, uf text);")
    for e in evs:
        cur.execute("INSERT INTO chamados.log_p3 VALUES (%s,%s,%s,%s)",
                    (e["seq"], e["id_pedido"], e["id_cliente"], e["uf"]))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.log_p3, chamados.ordem_p3;")
    con.close()


def conferir(aberto_em):
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.log_p3') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.log_p3 sumiu: abra o chamado de novo (make cenario c=p3)")
    cur.execute("SELECT seq, id_pedido, id_cliente, uf FROM chamados.log_p3")
    linhas = cur.fetchall()
    esperado = {e["seq"]: (e["id_pedido"], e["id_cliente"], e["uf"]) for e in evs}
    intacto = (len(linhas) == len(evs)
               and all((idp, idc, uf) == esperado.get(seq) for seq, idp, idc, uf in linhas))
    out = [(intacto,
            "o log continua intacto (%d pedidos, com a uf de cada um; conserte a chave, nao a tabela)"
            % len(linhas))]
    cur.execute("SELECT to_regclass('chamados.ordem_p3') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.ordem_p3: rode o script (make rodar f=chamados/p3.py)"))
        return out
    cur.execute("SELECT id_cliente, id_pedido, pos FROM chamados.ordem_p3 ORDER BY id_cliente, pos")
    do_aluno = {}
    for idc, idp, _pos in cur.fetchall():
        do_aluno.setdefault(idc, []).append(idp)
    con.close()
    certo = por_cliente(evs)
    faltam = [c for c in certo if c not in do_aluno]
    fora = [c for c in certo if c in do_aluno and do_aluno[c] != certo[c]]
    out.append((not faltam, "os %d clientes aparecem no relatorio%s"
                % (len(certo), "" if not faltam else " (faltam %d)" % len(faltam))))
    out.append((not fora,
                "os pedidos de cada cliente estao na ordem do log%s"
                % ("" if not fora else ": %d cliente(s) fora de ordem (ex.: cliente %s)" % (len(fora), fora[0]))))
    return out
