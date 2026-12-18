# -*- coding: utf-8 -*-
"""
A LOGICA de referencia da disciplina, em Python puro.

Aqui ficam as respostas "certas" calculadas direto dos eventos canonicos
(liga.eventos). A conferencia de cada etapa compara o que o SEU job de
streaming produziu (lido do Kafka, do Postgres ou do Spark) com o que estas
funcoes dizem. Como os eventos sao deterministicos, estas funcoes sao a
unica fonte da verdade, e podem ser testadas sem subir nada
(tests/testar_logica.py).

Nada aqui usa relogio nem rede: tudo sai de ts_evento/ts_log dos eventos.
"""
import datetime as dt

from liga.eventos import (CLIENTES_FRAUDE, FRAUDE_JANELA_MIN, FRAUDE_MIN_PEDIDOS,
                          FRAUDE_VALOR_CENTAVOS, ATRASO_LIMITE_S)


def _ts(s):
    return dt.datetime.fromisoformat(s)


def por_cliente(evs):
    """Etapa 2 (ordem e particao): os pedidos de cada cliente, na ordem do LOG.

    O produtor publica os eventos na ordem em que eles chegam (o campo seq, que
    e a ordem de ts_log). Com a chave de particao certa (id_cliente), todos os
    eventos de um cliente caem numa UNICA particao e sao lidos nessa mesma
    ordem. Com a chave errada, eles se espalham e o consumidor os ve
    embaralhados. Devolve {id_cliente: [id_pedido, ...]} na ordem do log.
    """
    porc = {}
    for e in sorted(evs, key=lambda e: e["seq"]):
        porc.setdefault(e["id_cliente"], []).append(e["id_pedido"])
    return porc


def contagem_por_minuto(evs, por="ts_evento"):
    """Etapa 4 (janelas): pedidos por minuto, pela hora do EVENTO (janela fixa de 1 min).

    Devolve {minuto_iso: quantidade}. Com por='ts_log' conta pela hora de chegada
    (o jeito errado, que a aula contrasta com o certo).
    """
    cont = {}
    for e in evs:
        minuto = _ts(e[por]).replace(second=0).isoformat()
        cont[minuto] = cont.get(minuto, 0) + 1
    return cont


def separar_atrasados(evs, limite_s=ATRASO_LIMITE_S):
    """Etapa 5 (dados atrasados): separa o que chega dentro da tolerancia do que chega fora.

    Dentro da tolerancia (atraso_s <= limite) entra na contagem da sua janela de
    evento; fora dela e contado a parte (o que a watermark descartaria).
    Devolve (pontuais, atrasados) como duas listas de id_pedido.
    """
    pontuais = [e["id_pedido"] for e in evs if e["atraso_s"] <= limite_s]
    atrasados = [e["id_pedido"] for e in evs if e["atraso_s"] > limite_s]
    return sorted(pontuais), sorted(atrasados)


def contagem_pontual_por_minuto(evs, limite_s=ATRASO_LIMITE_S):
    """Etapa 5: a contagem por minuto de evento usando so o que chegou dentro da tolerancia."""
    dentro = [e for e in evs if e["atraso_s"] <= limite_s]
    return contagem_por_minuto(dentro, por="ts_evento")


def alertas_fraude(evs, valor_min=FRAUDE_VALOR_CENTAVOS,
                   janela_min=FRAUDE_JANELA_MIN, min_pedidos=FRAUDE_MIN_PEDIDOS):
    """Etapa 8 (o alerta de fraude) e etapa 7 (replay com a regra corrigida).

    Regra: um pedido dispara ALERTA quando, olhando a janela deslizante dos
    ultimos janela_min minutos de EVENTO (inclusive ele), o mesmo cliente
    acumulou >= min_pedidos pedidos E a soma dos valores passou de valor_min.

    Com valor_min alto (a regra ANTIGA, errada) quase nada dispara; com o valor
    certo, as rajadas aparecem. Devolve o conjunto de id_pedido em alerta.
    """
    janela = dt.timedelta(minutes=janela_min)
    alerta = set()
    porc = {}
    for e in evs:
        porc.setdefault(e["id_cliente"], []).append(e)
    for cliente, pedidos in porc.items():
        pedidos = sorted(pedidos, key=lambda e: (e["ts_evento"], e["id_pedido"]))
        for i, atual in enumerate(pedidos):
            t = _ts(atual["ts_evento"])
            janela_pedidos = [p for p in pedidos[:i + 1] if _ts(p["ts_evento"]) > t - janela]
            soma = sum(p["valor_centavos"] for p in janela_pedidos)
            if len(janela_pedidos) >= min_pedidos and soma >= valor_min:
                alerta.add(atual["id_pedido"])
    return alerta


def clientes_em_alerta(evs, **kw):
    """Os clientes com ao menos um pedido em alerta (conferir contra CLIENTES_FRAUDE)."""
    ids = alertas_fraude(evs, **kw)
    return sorted({e["id_cliente"] for e in evs if e["id_pedido"] in ids})
