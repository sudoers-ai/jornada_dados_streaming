# -*- coding: utf-8 -*-
"""
Roda os jobs de referencia (solucoes/) em ordem e confere cada etapa.
Ferramenta de quem MANTEM o repositorio:

    make testar-trilha

Precisa das solucoes privadas montadas em ./solucoes (ou em ${GABARITO_DIR) e,
para a etapa 3 (CDC), do Connect no ar (make cdc). Antes de rodar o job de uma
etapa, confere que a prova dela NAO passa (estado limpo); depois de rodar,
confere que passa. Falha se um job der erro, se a prova passar antes da hora,
ou se nao passar depois.
"""
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga.comum import C, F, R, V                                # noqa: E402
from liga.conferir import conferiu                               # noqa: E402
from liga.etapas import ETAPAS                                   # noqa: E402

PASTA_SOL = os.getenv("GABARITO_DIR", os.path.join(RAIZ, "solucoes"))


def so_reprova():
    """Prova publica: num ambiente limpo, a prova de CADA etapa REPROVA (ninguem
    fez nada ainda). Nao roda job nem precisa das solucoes privadas."""
    for n, nome, _, _ in ETAPAS:
        if conferiu(n):
            print("%sXX a etapa %d (%s) passa sem nada feito%s" % (R, n, nome, F))
            return 1
        print("%sOK etapa %d reprova sem nada feito (%s)%s" % (V, n, nome, F), flush=True)
    print()
    print("%sOK todas as etapas reprovam no ambiente limpo.%s" % (V, F))
    return 0


def main():
    if "--so-reprova" in sys.argv:
        return so_reprova()
    so = None
    if "--so" in sys.argv:
        so = int(sys.argv[sys.argv.index("--so") + 1])
    for n, nome, _, _ in ETAPAS:
        if so and n != so:
            continue
        script = os.path.join(PASTA_SOL, "etapa_%02d.py" % n)
        if not os.path.isfile(script):
            print("%sXX falta a solucao %s%s" % (R, script, F))
            return 1
        if conferiu(n):
            print("%sXX a prova da etapa %d passa ANTES de rodar o job%s" % (R, n, F))
            return 1
        p = subprocess.run([sys.executable, script], cwd=RAIZ)
        if p.returncode != 0:
            print("%sXX o job da etapa %d terminou com erro%s" % (R, n, F))
            return 1
        if not conferiu(n, silencioso=False):
            print("%sXX a etapa %d nao passou depois de rodar o job%s" % (R, n, F))
            return 1
        print("%sOK etapa %d (%s)%s" % (V, n, nome, F), flush=True)
    print()
    print("%sOK trilha completa: todos os jobs de referencia passam.%s" % (V, F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
