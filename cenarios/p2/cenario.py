# -*- coding: utf-8 -*-
"""p2: a janela fecha cedo demais e descarta todo pedido que nao chegou na hora."""
from liga import kafka_util as k
from liga.cenarios import Recusa
from liga.fluxo import contagem_pontual_por_minuto, separar_atrasados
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
    cur.execute("DROP TABLE IF EXISTS chamados.chegadas, chamados.janela_p2, chamados.atrasados_p2;")
    cur.execute("CREATE TABLE chamados.chegadas (id_pedido int PRIMARY KEY, ts_evento text, "
                "ts_log text, atraso_s int);")
    for e in evs:
        cur.execute("INSERT INTO chamados.chegadas VALUES (%s,%s,%s,%s)",
                    (e["id_pedido"], e["ts_evento"], e["ts_log"], e["atraso_s"]))
    con.close()


def desfazer():
    con = conexao(); cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS chamados.chegadas, chamados.janela_p2, chamados.atrasados_p2;")
    con.close()


def conferir(aberto_em):
    evs = _eventos()
    con = conexao(); cur = con.cursor()
    cur.execute("SELECT to_regclass('chamados.chegadas') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        raise Recusa("chamados.chegadas sumiu: abra o chamado de novo (make cenario c=p2)")
    cur.execute("SELECT id_pedido, atraso_s FROM chamados.chegadas")
    linhas = cur.fetchall()
    esperado_atraso = {e["id_pedido"]: e["atraso_s"] for e in evs}
    intacto = (len(linhas) == len(evs)
               and all(a == esperado_atraso.get(idp) for idp, a in linhas))
    out = [(intacto,
            "as chegadas continuam intactas (%d pedidos, com o atraso de cada um; mexa no script, nao na tabela)"
            % len(linhas))]
    cur.execute("SELECT to_regclass('chamados.janela_p2') IS NOT NULL "
                "AND to_regclass('chamados.atrasados_p2') IS NOT NULL")
    if not cur.fetchone()[0]:
        con.close()
        out.append((False, "faltam chamados.janela_p2 e/ou chamados.atrasados_p2: rode o script (make rodar f=chamados/p2.py)"))
        return out
    cur.execute("SELECT minuto, pedidos FROM chamados.janela_p2")
    janela = {str(m): int(n) for m, n in cur.fetchall()}
    cur.execute("SELECT total FROM chamados.atrasados_p2")
    atrasados = cur.fetchone()[0]
    con.close()
    certo = {k2: v for k2, v in contagem_pontual_por_minuto(evs).items()}
    _, fora = separar_atrasados(evs)
    out.append((janela == certo,
                "a janela conta todo pedido dentro da tolerancia, pela hora do evento: %d pedido(s) em %d minuto(s) (esperado %d em %d)"
                % (sum(janela.values()), len(janela), sum(certo.values()), len(certo))))
    out.append((atrasados == len(fora),
                "so o que passou da tolerancia foi contado a parte: %s atrasado(s) (esperado %d)"
                % (atrasados, len(fora))))
    return out
