# -*- coding: utf-8 -*-
"""
A trilha de Streaming: numero, nome, pasta do roteiro e se a etapa CONTA na nota.

As duas primeiras aulas montam o produtor e o consumidor em Python; o Spark
Structured Streaming entra a partir da etapa 4 (janelas). As etapas marcadas
conta=True sao as que viram a entrada do app (as etapas que contam); as
outras sao extras que preparam o terreno.
"""

ETAPAS = [
    # n, nome,                               pasta,                     conta
    (1, "A fila e o log",                    "01_fila_e_log",           True),
    (2, "Ordem e particao",                  "02_ordem_e_particao",     True),
    (3, "CDC: o banco virando eventos",      "03_cdc",                  True),
    (4, "Janelas por tempo de evento",       "04_janelas",              True),
    (5, "Dados atrasados e watermark",       "05_dados_atrasados",      True),
    (6, "Entrega e atraso de consumo",       "06_entrega_e_lag",        False),
    (7, "Replay e reprocessamento",          "07_replay",               False),
    (8, "O alerta de fraude",                "08_alerta_de_fraude",     True),
]

QUE_CONTAM = [n for n, _, _, conta in ETAPAS if conta]


def etapa(n):
    for e in ETAPAS:
        if e[0] == n:
            return e
    raise KeyError(n)


def pasta(n):
    return "trilha/%s" % etapa(n)[2]


def nome(n):
    return etapa(n)[1]
