# -*- coding: utf-8 -*-
"""
Confere se a documentacao e consistente, SEM Docker:

    make testar-docs

  1. todo link relativo e ancora interna citados nos .md existem;
  2. todo 'make <alvo>' citado existe no Makefile, e todo e=N e uma etapa valida;
  3. todo arquivo 'pasta/arquivo.ext' citado em codigo no texto existe.
"""
import os
import re
import sys
from urllib.parse import unquote

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, R, F = "\033[92m", "\033[91m", "\033[0m"
erros, n_links, n_make = [], 0, 0


def ler(c):
    with open(os.path.join(RAIZ, c), encoding="utf-8") as fh:
        return fh.read()


def mds():
    for raiz, pastas, nomes in os.walk(RAIZ):
        pastas[:] = [p for p in pastas if p not in {".git", "saida", "dados", "resposta", "chamados",
                                                     "solucoes", "__pycache__"}]
        for n in sorted(nomes):
            if n.endswith(".md"):
                yield os.path.relpath(os.path.join(raiz, n), RAIZ)


def ancora(t):
    t = re.sub(r"[`*]", "", t.strip().lower())
    return re.sub(r"[^\w\- ]", "", t).replace(" ", "-")


def ancoras(md):
    return {ancora(t) for t in re.findall(r"^#+ (.*)$", ler(md), re.M)}


alvos = set(re.findall(r"^([a-zA-Z0-9_-]+):", ler("Makefile"), re.M))
if os.path.isfile(os.path.join(RAIZ, "liga.mk")):      # alvos vindos da peca comum (include)
    alvos |= set(re.findall(r"^([a-zA-Z0-9_-]+):", ler("liga.mk"), re.M))
etapas = sorted(d for d in os.listdir(os.path.join(RAIZ, "trilha")) if re.match(r"\d\d_", d))

for arq in mds():
    texto = ler(arq)
    for alvo in re.findall(r"\]\(([^)\s]+)", re.sub(r"```.*?```", "", texto, flags=re.S)):
        if re.match(r"(https?|mailto):", alvo):
            continue
        n_links += 1
        caminho, _, anc = unquote(alvo).partition("#")
        destino = os.path.normpath(os.path.join(os.path.dirname(arq), caminho)) if caminho else arq
        if not os.path.exists(os.path.join(RAIZ, destino)):
            erros.append("%s: link quebrado -> %s" % (arq, alvo))
        elif anc and destino.endswith(".md") and anc not in ancoras(destino):
            erros.append("%s: ancora inexistente -> %s" % (arq, alvo))
    for alvo, resto in re.findall(r"\bmake ([a-z][a-z0-9_-]*)([^\n`|]*)", texto):
        if alvo in ("git", "command", "install"):
            continue
        n_make += 1
        if alvo not in alvos:
            erros.append("%s: 'make %s' nao existe" % (arq, alvo))
        for e in re.findall(r"\be=(\d+)", resto):
            if not 1 <= int(e) <= len(etapas):
                erros.append("%s: etapa %s nao existe" % (arq, e))
    for c in re.findall(r"`((?:liga|carga|scripts|docs|trilha|tests|lab|cenarios)/[\w./-]+\.\w+)`", texto):
        if not os.path.exists(os.path.join(RAIZ, c)):
            erros.append("%s: arquivo citado nao existe -> %s" % (arq, c))

# o gabarito da trilha fica so no repositorio privado de provas -----------
for _raiz, _pastas, _nomes in os.walk(RAIZ):
    _pastas[:] = [p for p in _pastas
                  if p not in {".git", "__pycache__", "saida", "chamados", "node_modules", ".ipynb_checkpoints", "solucoes"}]
    for _n in _nomes:
        _rel = os.path.relpath(os.path.join(_raiz, _n), RAIZ)
        if any(p.startswith("gabarito") for p in _rel.split(os.sep)):
            erros.append("%s: o gabarito fica so no repositorio privado de provas" % _rel)
        elif _n == "Makefile" or _n.endswith((".py", ".sh", ".md", ".txt", ".ipynb", ".yml", ".mk")):
            with open(os.path.join(_raiz, _n), encoding="utf-8", errors="replace") as _fh:
                if re.search(r"make +gabarit[o]", _fh.read()):
                    erros.append("%s: ainda oferece o atalho de gabarito" % _rel)
with open(os.path.join(RAIZ, "Makefile"), encoding="utf-8") as _fh:
    if re.search(r"^gabarit[o][\w-]*:", _fh.read(), re.M):
        erros.append("Makefile: o alvo de gabarito voltou ao curso")

print("links: %d   comandos make: %d   etapas: %d" % (n_links, n_make, len(etapas)))
for e in erros:
    print("%sXX%s %s" % (R, F, e))
if erros:
    sys.exit(1)
print("%sOK documentacao consistente.%s" % (V, F))
