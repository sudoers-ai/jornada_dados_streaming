# -*- coding: utf-8 -*-
"""
Introspeccao do MOMENTO que esta disciplina usa (entregue pela imagem
liga-dados em /momento). O fluxo de eventos e montado a partir dos pedidos
deste momento (veja gerador/extensao_streaming.py).

    python -m liga.momento qual        imprime so o nome do momento
    python -m liga.momento conferir    confere que o momento esta integro

O momento vem imutavel da familia; a disciplina so o LE, nunca o altera. O
liga.mk usa a saida de 'qual' em conferir-momento e liga-momento-instalado.
"""
import hashlib
import json
import os
import sys

from gerador import extensao_streaming as ext

MOMENTO = os.getenv("MOMENTO", "v1-padrao-2026-09")


def qual():
    print(MOMENTO)
    return 0


def _sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def conferir():
    d = ext.diretorio_momento(MOMENTO)
    if not d:
        print("X momento '%s' nao encontrado: rode make subir" % MOMENTO)
        return 1
    caminho = os.path.join(d, "universo", "pedidos.csv")
    if not os.path.isfile(caminho):
        print("X o momento %s esta sem universo/pedidos.csv" % MOMENTO)
        return 1
    # confere o sha256 de universo/pedidos.csv contra o MOMENTO.json (se houver)
    mj = os.path.join(d, "MOMENTO.json")
    if os.path.isfile(mj):
        try:
            meta = json.load(open(mj, encoding="utf-8"))
        except ValueError:
            meta = {}
        info = (meta.get("arquivos") or {}).get("universo/pedidos.csv") or {}
        esperado = info.get("sha256")
        if esperado and _sha256(caminho) != esperado:
            print("X universo/pedidos.csv nao bate com o MOMENTO.json "
                  "(banco de outro momento?): rode make restaurar-momento")
            return 1
    print("OK momento %s integro (os pedidos da loja viram o fluxo de eventos)" % MOMENTO)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "qual"
    raise SystemExit({"qual": qual, "conferir": conferir}.get(cmd, qual)())
