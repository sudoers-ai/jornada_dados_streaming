# -*- coding: utf-8 -*-
"""s2: o consumidor confirma o offset ANTES de gravar; a queda perde um lote (at-most-once)."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.pg import conexao

FALHA_EM = 350          # o seq onde o job cai (no meio do 4o lote, de 100 em 100)


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def abrir():
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.fluxo_s2, chamados.falha_s2, chamados.processados_s2;")
    cur.execute("CREATE TABLE chamados.fluxo_s2 (seq int PRIMARY KEY, id_pedido int);")
    cur.execute("CREATE TABLE chamados.falha_s2 (em_seq int);")
    for e in sorted(evs, key=lambda e: e["seq"]):
        cur.execute("INSERT INTO chamados.fluxo_s2 VALUES (%s,%s)", (e["seq"], e["id_pedido"]))
    cur.execute("INSERT INTO chamados.falha_s2 VALUES (%s)", (FALHA_EM,))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.fluxo_s2, chamados.falha_s2, chamados.processados_s2;")
    con.close()


def conferir(aberto_em):
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.fluxo_s2') IS NOT NULL "
                "AND to_regclass('chamados.falha_s2') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.fluxo_s2/falha_s2 sumiu: abra o chamado de novo (make cenario c=s2)")
    cur.execute("SELECT count(*) FROM chamados.fluxo_s2")
    nfluxo = cur.fetchone()[0]
    cur.execute("SELECT em_seq FROM chamados.falha_s2")
    falha = cur.fetchone()[0]
    intacto = (nfluxo == len(evs) and falha == FALHA_EM)
    out = [(intacto,
            "o fluxo e o ponto de queda continuam intactos (%d eventos, queda no seq %s; conserte o consumo, nao a entrada)"
            % (nfluxo, falha))]
    cur.execute("SELECT to_regclass('chamados.processados_s2') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.processados_s2: rode o script (make rodar f=chamados/s2.py)"))
        return out
    cur.execute("SELECT id_pedido FROM chamados.processados_s2")
    proc = [x for (x,) in cur.fetchall()]
    con.close()
    todos = {e["id_pedido"] for e in evs}
    out.append((len(proc) == len(todos) and set(proc) == todos,
                "nada se perdeu e nada duplicou mesmo com a queda: %d pedido(s) processado(s) (esperado %d)"
                % (len(proc), len(todos))))
    return out
