# -*- coding: utf-8 -*-
"""
Grava o fluxo canonico de eventos em dados/eventos.jsonl.

E a prova da 2a regra da disciplina: o arquivo sai IGUAL em qualquer maquina,
porque vem do gerador deterministico (liga.eventos), e nada e baixado da
internet. O seu produtor (etapa 1) le este arquivo e publica no Kafka.
"""
import os

from liga.comum import RAIZ, V, F
from liga.eventos import gravar_jsonl

if __name__ == "__main__":
    destino = os.path.join(RAIZ, "dados", "eventos.jsonl")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    n = gravar_jsonl(destino)
    print("%sOK %d eventos em dados/eventos.jsonl%s" % (V, n, F))
