# -*- coding: utf-8 -*-
"""
Roda por voce o job de referencia de uma etapa:  make gabarito e=4

O job de referencia escreve em stream.* exatamente o que a etapa pede, usando
o Kafka de verdade. Ele NAO fica neste repositorio publico: mora na pasta de
solucoes da Liga (privada), que o app monta em ${GABARITO_DIR (padrao: ./solucoes).
Numa copia publica, sem essa pasta, o comando explica onde pedir ao Cogno.
O arquivo do seu job NAO e alterado.
"""
import os
import subprocess
import sys

from liga.comum import C, F, R, RAIZ, V
from liga.conferir import conferiu
from liga.etapas import ETAPAS, nome, pasta


def _script(n):
    pasta_sol = os.getenv("GABARITO_DIR", os.path.join(RAIZ, "solucoes"))
    for cand in ("etapa_%02d.py" % n, "etapa_%d.py" % n):
        caminho = os.path.join(pasta_sol, cand)
        if os.path.isfile(caminho):
            return caminho
    return None


def aplicar(n, conferir_depois=True):
    try:
        n = int(n)
        assert any(e[0] == n for e in ETAPAS)
    except (ValueError, AssertionError):
        print("uso: make gabarito e=<numero da etapa, de 1 a %d>" % len(ETAPAS))
        return False
    caminho = _script(n)
    if caminho is None:
        print("%sO job de referencia da etapa %d nao esta nesta copia.%s" % (R, n, F))
        print("   Ele fica com a Liga (o Cogno o entrega quando voce pede).")
        print("   %sO roteiro da etapa esta em %s/README.md.%s" % (C, pasta(n), F))
        return False
    print("%srodando %s ...%s" % (C, os.path.relpath(caminho, RAIZ), F), flush=True)
    p = subprocess.run([sys.executable, caminho], cwd=RAIZ)
    if p.returncode != 0:
        print("%sXX o job de referencia da etapa %d terminou com erro.%s" % (R, n, F))
        return False
    print("%sOK etapa %d (%s) rodada pelo gabarito.%s" % (V, n, nome(n), F))
    return conferiu(n, silencioso=False) if conferir_depois else True


if __name__ == "__main__":
    raise SystemExit(0 if aplicar(sys.argv[1] if len(sys.argv) > 1 else "") else 1)
