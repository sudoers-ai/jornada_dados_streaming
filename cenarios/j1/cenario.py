# -*- coding: utf-8 -*-
"""j1: o alerta roda sobre um lote de ontem, e nao sobre o fluxo inteiro."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.fluxo import alertas_fraude
from liga.pg import conexao

CORTE = "2026-09-01T07:00:00"


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def abrir():
    evs = _eventos()
    lote = [e for e in evs if e["ts_evento"] < CORTE]
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.lote_batch, chamados.alertas_j1;")
    cur.execute("CREATE TABLE chamados.lote_batch (id_pedido int, id_cliente int, "
                "valor_centavos int, ts_evento text, ts_log text, atraso_s int);")
    for e in lote:
        cur.execute("INSERT INTO chamados.lote_batch VALUES (%s,%s,%s,%s,%s,%s)",
                    (e["id_pedido"], e["id_cliente"], e["valor_centavos"],
                     e["ts_evento"], e["ts_log"], e["atraso_s"]))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.lote_batch, chamados.alertas_j1;")
    con.close()


def conferir(aberto_em):
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.lote_batch') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.lote_batch sumiu: abra o chamado de novo (make cenario c=j1)")
    evs = _eventos()
    esperado_lote = len([e for e in evs if e["ts_evento"] < CORTE])
    cur.execute("SELECT count(*) FROM chamados.lote_batch")
    tam = cur.fetchone()[0]
    out = [(tam == esperado_lote,
            "o lote de ontem continua intacto (%d pedidos; nao mexa nele, mexa no script)" % tam)]
    cur.execute("SELECT to_regclass('chamados.alertas_j1') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.alertas_j1: rode o script (make rodar f=chamados/j1.py)"))
        return out
    cur.execute("SELECT id_pedido FROM chamados.alertas_j1")
    tem = {r[0] for r in cur.fetchall()}
    con.close()
    certo = alertas_fraude(evs)
    out.append((tem == certo,
                "o alerta olha o fluxo inteiro: %d alerta(s) (esperado %d, sobre todos os eventos)"
                % (len(tem), len(certo))))
    return out
