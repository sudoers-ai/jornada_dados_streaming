# -*- coding: utf-8 -*-
"""s1: o replay anexou os alertas novos aos antigos, em vez de refazer o historico."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.fluxo import alertas_fraude
from liga.eventos import CLIENTES_FRAUDE
from liga.pg import conexao


def _eventos():
    try:
        return k.carregar_eventos()
    except Exception:
        raise Recusa("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")


def _stale(evs):
    """O resultado que o job ANTIGO (errado) deixou: alertou todo pedido caro avulso,
    que na verdade nao e fraude (sao os pedidos caros fora das rajadas)."""
    return sorted(e["id_pedido"] for e in evs
                  if e["valor_centavos"] >= 60000 and e["id_cliente"] not in CLIENTES_FRAUDE)


def abrir():
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS chamados;")
    cur.execute("DROP TABLE IF EXISTS chamados.alertas_estado, chamados.alertas_s1;")
    cur.execute("CREATE TABLE chamados.alertas_estado (id_pedido int PRIMARY KEY, regra text);")
    for idp in _stale(evs):
        cur.execute("INSERT INTO chamados.alertas_estado VALUES (%s, 'valor_alto')", (idp,))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.alertas_estado, chamados.alertas_s1;")
    con.close()


def conferir(aberto_em):
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.alertas_estado') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.alertas_estado sumiu: abra o chamado de novo (make cenario c=s1)")
    cur.execute("SELECT id_pedido FROM chamados.alertas_estado")
    estado = sorted(x for (x,) in cur.fetchall())
    intacto = estado == _stale(evs)
    out = [(intacto,
            "o resultado antigo continua intacto (%d alerta(s) da regra velha; refaca o historico, nao apague o estado)"
            % len(estado))]
    cur.execute("SELECT to_regclass('chamados.alertas_s1') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "ainda nao existe chamados.alertas_s1: rode o script (make rodar f=chamados/s1.py)"))
        return out
    cur.execute("SELECT id_pedido FROM chamados.alertas_s1")
    tem = {x for (x,) in cur.fetchall()}
    con.close()
    certo = alertas_fraude(evs)
    out.append((tem == certo,
                "o replay refez o historico com a regra corrigida: %d alerta(s) (esperado %d, so as rajadas de fraude)"
                % (len(tem), len(certo))))
    return out
