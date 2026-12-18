# -*- coding: utf-8 -*-
"""s3: eventos de CDC chegam fora de ordem e duplicados; o estado final fica errado."""
from liga import cdc
from liga.cenarios import Recusa
from liga.pg import conexao


def _log_esperado():
    """A sequencia de ENTREGA (fora de ordem, com uma reentrega) dos eventos de CDC.

    Cada linha: (entrega, lsn, op, id_cliente, cidade). O lsn e a posicao real no
    log de transacoes (a ordem correta); a entrega e a ordem em que chegaram ao
    consumidor, aqui invertida e com o primeiro evento reentregue no fim."""
    mut = list(cdc.MUTACOES)                       # [(op, id_cliente, cidade), ...], em ordem de lsn
    ordem_entrega = list(reversed(range(len(mut)))) + [0]    # invertida + reentrega do lsn 0
    linhas = []
    for entrega, lsn in enumerate(ordem_entrega):
        op, cid, cidade = mut[lsn]
        linhas.append((entrega, lsn, op, cid, cidade))
    return linhas


def abrir():
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.cdc_log_s3, chamados.estado_s3;")
    cur.execute("CREATE TABLE chamados.cdc_log_s3 (entrega int PRIMARY KEY, lsn int, op text, "
                "id_cliente int, cidade text);")
    for entrega, lsn, op, cid, cidade in _log_esperado():
        cur.execute("INSERT INTO chamados.cdc_log_s3 VALUES (%s,%s,%s,%s,%s)",
                    (entrega, lsn, op, cid, cidade))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.cdc_log_s3, chamados.estado_s3;")
    con.close()


def conferir(aberto_em):
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.cdc_log_s3') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.cdc_log_s3 sumiu: abra o chamado de novo (make cenario c=s3)")
    cur.execute("SELECT entrega, lsn, op, id_cliente, cidade FROM chamados.cdc_log_s3 ORDER BY entrega")
    linhas = [tuple(r) for r in cur.fetchall()]
    intacto = linhas == _log_esperado()
    out = [(intacto,
            "o log de CDC continua intacto (%d entregas, fora de ordem e com reentrega; conserte o consumo, nao o log)"
            % len(linhas))]
    cur.execute("SELECT to_regclass('chamados.estado_s3') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.estado_s3: rode o script (make rodar f=chamados/s3.py)"))
        return out
    cur.execute("SELECT id_cliente, cidade FROM chamados.estado_s3")
    estado = {int(cid): cidade for cid, cidade in cur.fetchall()}
    con.close()
    _ops, certo = cdc.referencia_cdc()
    out.append((estado == certo,
                "o estado reconstruido tem a ultima cidade de cada cliente: %d cliente(s)%s"
                % (len(estado), "" if estado == certo else " (esperado %s, veio %s)" % (certo, estado))))
    return out
