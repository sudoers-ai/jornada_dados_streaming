# -*- coding: utf-8 -*-
"""
O fluxo de eventos da Liga Sudoers, gerado de forma DETERMINISTICA a partir
do MOMENTO congelado da loja (a imagem liga-dados entrega /momento).

Este e o coracao das "duas regras" da disciplina: os eventos saem iguais em
qualquer maquina (o momento e congelado, a semente e fixa, nada e baixado da
internet). Por isso a conferencia pode ser a mesma para todos.

Cada evento e um PEDIDO REAL do e-commerce da Liga (entrega em SP, MG e RJ),
lido do momento (id_pedido, id_cliente e uf de verdade). Os campos que so o
STREAMING tem - quando a compra aconteceu, quanto demorou para chegar, a forma
de pagamento e o valor como micro-transacao - sao PLANTADOS pela extensao
(gerador/extensao_streaming.py), porque o momento nao os guarda. Cada evento:

    seq               a ordem em que o evento entra no log (ordenada por ts_log)
    id_pedido         identificador unico do pedido (id real do momento)
    id_cliente        quem comprou (a pessoa do momento; a chave natural do fluxo)
    uf                SP, MG ou RJ (a UF real do pedido no momento)
    valor_centavos    o valor da compra no evento, em centavos (inteiro)
    forma_pagamento   pix, credito, boleto...
    ts_evento         QUANDO a compra aconteceu (tempo do evento)
    atraso_s          quantos segundos o evento demorou para chegar ao log
    ts_log            ts_evento + atraso_s (tempo de processamento/chegada)

A diferenca entre ts_evento e ts_log e o que torna o fluxo realista: a maioria
chega em segundos, mas alguns chegam muito atrasados, e 5 clientes (membros de
aneis de fraude do momento) disparam rajadas de pedidos.

    from liga.eventos import eventos
    for e in eventos():
        ...
"""
import datetime as dt
import json
import os

import numpy as np

from gerador import extensao_streaming as ext

# ------------------------------------------------------------------ parametros
MOMENTO = os.getenv("MOMENTO", "v1-padrao-2026-09")
SEMENTE = ext.SEMENTE                           # derivada da semente 42 do momento
INICIO = dt.datetime(2026, 9, 1, 6, 0, 0)       # o fluxo cobre 3 horas: 06:00 a 09:00
DURACAO_MIN = 180
N_CLIENTES = 80
N_PEDIDOS = 600
PAGAMENTOS = ["pix", "credito", "boleto", "pix_parcelado"]

# atraso: a maioria chega em segundos; uma fracao chega muito atrasada
ATRASO_LIMITE_S = 120                           # a tolerancia a atraso da etapa 5 (watermark)

# fraude: clientes que disparam rajadas (muitos pedidos caros em poucos minutos)
FRAUDE_JANELA_MIN = 10                          # a janela deslizante da regra
FRAUDE_MIN_PEDIDOS = 4                          # a partir do 4o pedido na janela
FRAUDE_VALOR_CENTAVOS = 200000                  # e soma acima de R$ 2.000,00 -> alerta
# a regra ANTIGA (errada) da etapa de replay: so olhava o valor, alto demais
FRAUDE_VALOR_ANTIGO = 500000

# os clientes das rajadas vem do momento: membros de aneis de fraude (ids reais).
CLIENTES_FRAUDE, _CLIENTES_NORMAIS, _POR_CLIENTE = ext.escolher_clientes(
    MOMENTO, n_clientes=N_CLIENTES, n_fraude=5, min_pedidos_fraude=FRAUDE_MIN_PEDIDOS)


def _iso(t):
    return t.replace(microsecond=0).isoformat()


class _Pedidos:
    """Entrega, para cada cliente, pedidos REAIS do momento sem repetir id."""

    def __init__(self):
        self._cursor = {c: 0 for c in _POR_CLIENTE}

    def proximo(self, cliente):
        i = self._cursor[cliente]
        if i >= len(_POR_CLIENTE[cliente]):
            return None
        self._cursor[cliente] = i + 1
        return _POR_CLIENTE[cliente][i]      # (id_pedido, uf)


def eventos():
    """A lista canonica de eventos, ordenada por ts_log (a ordem do log)."""
    rng = np.random.default_rng(SEMENTE)
    estoque = _Pedidos()
    brutos = []

    def emitir(cliente, valor_centavos, forma, ts_evento, atraso):
        ped = estoque.proximo(cliente)
        if ped is None:
            return False
        id_pedido, uf = ped
        brutos.append(dict(
            id_pedido=id_pedido, id_cliente=cliente, uf=uf,
            valor_centavos=int(valor_centavos), forma_pagamento=forma,
            ts_evento=ts_evento, atraso_s=int(atraso)))
        return True

    # 1) as rajadas de fraude: cada cliente dispara FRAUDE_MIN_PEDIDOS pedidos
    #    caros dentro de uma janela de poucos minutos (reserva os 1os pedidos dele)
    for cliente in CLIENTES_FRAUDE:
        base = INICIO + dt.timedelta(seconds=int(rng.integers(600, (DURACAO_MIN - 20) * 60)))
        for _ in range(FRAUDE_MIN_PEDIDOS):
            ts_evento = base + dt.timedelta(seconds=int(rng.integers(0, (FRAUDE_JANELA_MIN - 2) * 60)))
            emitir(cliente, int(rng.integers(60000, 120000)), "pix_parcelado",
                   ts_evento, int(rng.integers(0, 20)))

    # 2) pedidos normais, espalhados pelas 3 horas, entre os clientes normais
    normais = N_PEDIDOS - FRAUDE_MIN_PEDIDOS * len(CLIENTES_FRAUDE) - 10
    feitos = 0
    while feitos < normais:
        cliente = _CLIENTES_NORMAIS[int(rng.integers(0, len(_CLIENTES_NORMAIS)))]
        offset_s = int(rng.integers(0, DURACAO_MIN * 60))
        ts_evento = INICIO + dt.timedelta(seconds=offset_s)
        # atraso: 90% ate 30s, 10% ate 20min (os "dados atrasados")
        if rng.random() < 0.90:
            atraso = int(rng.integers(0, 31))
        else:
            atraso = int(rng.integers(ATRASO_LIMITE_S + 1, 1200))
        if emitir(cliente, int(rng.integers(1000, 30000)),
                  PAGAMENTOS[int(rng.integers(0, 3))], ts_evento, atraso):
            feitos += 1

    # 3) alguns pedidos caros avulsos (NAO sao fraude: valor alto, mas sem rajada)
    feitos = 0
    while feitos < 10:
        cliente = _CLIENTES_NORMAIS[int(rng.integers(0, len(_CLIENTES_NORMAIS)))]
        offset_s = int(rng.integers(0, DURACAO_MIN * 60))
        if emitir(cliente, int(rng.integers(60000, 120000)), "credito",
                  INICIO + dt.timedelta(seconds=offset_s), int(rng.integers(0, 20))):
            feitos += 1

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
