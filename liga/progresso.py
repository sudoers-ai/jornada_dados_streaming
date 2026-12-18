# -*- coding: utf-8 -*-
"""O seu placar na trilha:  make status  (ou  python -m liga.progresso)."""
from liga.comum import A, C, F, N, V
from liga.conferir import conferiu
from liga.etapas import ETAPAS, QUE_CONTAM


def progresso():
    feitas = feitas_contam = 0
    print()
    print("  %sO seu placar na trilha de Streaming%s" % (N, F))
    print()
    for n, nm, _, conta in ETAPAS:
        ok = conferiu(n)
        marca = "" if conta else "  %s(extra)%s" % (C, F)
        if ok:
            feitas += 1
            if conta:
                feitas_contam += 1
            estado = "%sconcluida%s" % (V, F)
        else:
            estado = "%sa fazer%s" % (C, F)
        print("  %d  %-32s %s%s" % (n, nm, estado, marca))
    total = len(ETAPAS)
    print()
    print("  [%s]  %d de %d etapas; %d de %d que contam na nota"
          % ("#" * feitas + "." * (total - feitas), feitas, total, feitas_contam, len(QUE_CONTAM)))
    if feitas == total:
        print("  %sTrilha completa. Os chamados do dia a dia: make cenarios%s" % (V, F))
    print()


if __name__ == "__main__":
    progresso()
