# -*- coding: utf-8 -*-
"""j3: reentregas (at-least-once) duplicam pedidos; falta idempotencia na contagem."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.fluxo import contagem_por_minuto
from liga.pg import conexao


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def _com_duplicados(evs):
    # o Kafka reentregou as mensagens de 1 em cada 5 (seq % 5 == 0)
    extra = [e for e in evs if e["seq"] % 5 == 0]
    return evs + extra


def abrir():
    evs = _eventos()
    lote = _com_duplicados(evs)
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.lote_dup, chamados.total_j3, chamados.contagem_j3;")
    cur.execute("CREATE TABLE chamados.lote_dup (seq int, id_pedido int, ts_evento text);")
    for e in lote:
        cur.execute("INSERT INTO chamados.lote_dup VALUES (%s,%s,%s)",
                    (e["seq"], e["id_pedido"], e["ts_evento"]))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.lote_dup, chamados.total_j3, chamados.contagem_j3;")
    con.close()


def conferir(aberto_em):
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.lote_dup') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.lote_dup sumiu: abra o chamado de novo (make cenario c=j3)")
    cur.execute("SELECT count(*) FROM chamados.lote_dup")
    tam = cur.fetchone()[0]
    esperado_lote = len(_com_duplicados(evs))
    out = [(tam == esperado_lote,
            "o lote reentregue continua intacto (%d linhas com repeticoes; conserte o script, nao o lote)" % tam)]
    cur.execute("SELECT to_regclass('chamados.total_j3') IS NOT NULL AND to_regclass('chamados.contagem_j3') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "faltam chamados.total_j3 e/ou chamados.contagem_j3: rode o script (make rodar f=chamados/j3.py)"))
        return out
    cur.execute("SELECT total FROM chamados.total_j3")
    total = cur.fetchone()[0]
    cur.execute("SELECT minuto, pedidos FROM chamados.contagem_j3")
    cont = {str(m): int(n) for m, n in cur.fetchall()}
    con.close()
    out.append((total == len(evs), "o total conta cada pedido uma vez: %s (esperado %d)" % (total, len(evs))))
    certo = contagem_por_minuto(evs)
    out.append((cont == certo, "a contagem por minuto bate com o movimento real (sem duplicatas)"))
    return out
