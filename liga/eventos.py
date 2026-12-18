# -*- coding: utf-8 -*-
"""
O fluxo de eventos da Liga Sudoers, gerado de forma DETERMINÍSTICA.

Este é o coração das "duas regras" da disciplina: os eventos saem iguais em
qualquer máquina (mesma semente, nada baixado da internet, tudo calculado
aqui). Por isso a conferência pode ser a mesma para todos.

Cada evento é um PEDIDO do e-commerce da Liga (entrega em SP, MG e RJ), com:

    seq               a ordem em que o evento entra no log (ordenada por ts_log)
    id_pedido         identificador único do pedido
    id_cliente        quem comprou (a chave natural do fluxo)
    uf                SP, MG ou RJ
    valor_centavos    o valor do pedido, em centavos (inteiro: sem erro de float)
    forma_pagamento   pix, credito, boleto...
    ts_evento         QUANDO a compra aconteceu (tempo do evento)
    atraso_s          quantos segundos o evento demorou para chegar ao log
    ts_log            ts_evento + atraso_s (tempo de processamento/chegada)

A diferença entre ts_evento e ts_log é o que torna o fluxo realista: a maioria
chega em segundos, mas alguns chegam muito atrasados, e alguns clientes
disparam rajadas de pedidos (o padrão de fraude).

    from liga.eventos import eventos
    for e in eventos():
        ...
"""
import datetime as dt
import json

import numpy as np

# ------------------------------------------------------------------ parâmetros
SEMENTE = 20260901
INICIO = dt.datetime(2026, 9, 1, 6, 0, 0)     # o fluxo cobre 3 horas: 06:00 a 09:00
DURACAO_MIN = 180
N_CLIENTES = 80
N_PEDIDOS = 600
UFS = ["SP", "MG", "RJ"]
PAGAMENTOS = ["pix", "credito", "boleto", "pix_parcelado"]

# atraso: a maioria chega em segundos; uma fração chega muito atrasada
ATRASO_LIMITE_S = 120                          # a tolerância a atraso da etapa 5 (watermark)

# fraude: clientes que disparam rajadas (muitos pedidos caros em poucos minutos)
CLIENTES_FRAUDE = [7, 13, 21, 34, 55]
FRAUDE_JANELA_MIN = 10                         # a janela deslizante da regra
FRAUDE_MIN_PEDIDOS = 4                         # a partir do 4º pedido na janela
FRAUDE_VALOR_CENTAVOS = 200000                 # e soma acima de R$ 2.000,00 -> alerta
# a regra ANTIGA (errada) da etapa de replay: só olhava o valor, alto demais
FRAUDE_VALOR_ANTIGO = 500000


def _iso(t):
    return t.replace(microsecond=0).isoformat()


def eventos():
    """A lista canônica de eventos, ordenada por ts_log (a ordem do log)."""
    rng = np.random.default_rng(SEMENTE)
    brutos = []
    id_pedido = 1000

    # 1) pedidos normais, espalhados pelas 3 horas
    normais = N_PEDIDOS - FRAUDE_MIN_PEDIDOS * len(CLIENTES_FRAUDE) - 10
    for _ in range(normais):
        id_pedido += 1
        cliente = int(rng.integers(1, N_CLIENTES + 1))
        offset_s = int(rng.integers(0, DURACAO_MIN * 60))
        ts_evento = INICIO + dt.timedelta(seconds=offset_s)
        # atraso: 90% até 30s, 10% até 20min (os "dados atrasados")
        if rng.random() < 0.90:
            atraso = int(rng.integers(0, 31))
        else:
            atraso = int(rng.integers(ATRASO_LIMITE_S + 1, 1200))
        brutos.append(dict(
            id_pedido=id_pedido, id_cliente=cliente, uf=UFS[int(rng.integers(0, 3))],
            valor_centavos=int(rng.integers(1000, 30000)),
            forma_pagamento=PAGAMENTOS[int(rng.integers(0, 3))],
            ts_evento=ts_evento, atraso_s=atraso))

    # 2) as rajadas de fraude: cada cliente dispara FRAUDE_MIN_PEDIDOS pedidos
    #    caros dentro de uma janela de poucos minutos
    for cliente in CLIENTES_FRAUDE:
        base = INICIO + dt.timedelta(seconds=int(rng.integers(600, (DURACAO_MIN - 20) * 60)))
        for _ in range(FRAUDE_MIN_PEDIDOS):
            id_pedido += 1
            ts_evento = base + dt.timedelta(seconds=int(rng.integers(0, (FRAUDE_JANELA_MIN - 2) * 60)))
            brutos.append(dict(
                id_pedido=id_pedido, id_cliente=cliente, uf=UFS[int(rng.integers(0, 3))],
                valor_centavos=int(rng.integers(60000, 120000)),
                forma_pagamento="pix_parcelado", ts_evento=ts_evento,
                atraso_s=int(rng.integers(0, 20))))

    # 3) alguns pedidos caros avulsos (NÃO são fraude: valor alto, mas sem rajada)
    for _ in range(10):
        id_pedido += 1
        cliente = int(rng.integers(1, N_CLIENTES + 1))
        while cliente in CLIENTES_FRAUDE:
            cliente = int(rng.integers(1, N_CLIENTES + 1))
        offset_s = int(rng.integers(0, DURACAO_MIN * 60))
        brutos.append(dict(
            id_pedido=id_pedido, id_cliente=cliente, uf=UFS[int(rng.integers(0, 3))],
            valor_centavos=int(rng.integers(60000, 120000)),
            forma_pagamento="credito", ts_evento=INICIO + dt.timedelta(seconds=offset_s),
            atraso_s=int(rng.integers(0, 20))))

    # calcula ts_log e ordena o log por ele (a ordem de chegada)
    for e in brutos:
        e["ts_log"] = e["ts_evento"] + dt.timedelta(seconds=e["atraso_s"])
    brutos.sort(key=lambda e: (e["ts_log"], e["id_pedido"]))
    saida = []
    for seq, e in enumerate(brutos):
        saida.append(dict(
            seq=seq, id_pedido=e["id_pedido"], id_cliente=e["id_cliente"], uf=e["uf"],
            valor_centavos=e["valor_centavos"], forma_pagamento=e["forma_pagamento"],
            ts_evento=_iso(e["ts_evento"]), atraso_s=e["atraso_s"], ts_log=_iso(e["ts_log"])))
    return saida


def gravar_jsonl(caminho):
    evs = eventos()
    with open(caminho, "w", encoding="utf-8") as fh:
        for e in evs:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    return len(evs)


if __name__ == "__main__":
    evs = eventos()
    print("%d eventos, de %s a %s" % (len(evs), evs[0]["ts_log"], evs[-1]["ts_log"]))
