# -*- coding: utf-8 -*-
"""
Extensao da disciplina de Streaming: o fluxo de eventos SOBRE os pedidos do
MOMENTO da Liga.

O momento (imagem liga-dados) traz a loja congelada: 5.000 pedidos de 500
pessoas, com UF, valor e os aneis de fraude. Esta extensao NAO altera uma
linha do momento: ela so LE os pedidos e monta, de forma deterministica, o
log de eventos de streaming da disciplina (um recorte pequeno, que cabe no
lab):

  - escolhe 80 clientes da loja (pessoas com pedidos entregues em SP, MG e RJ)
    e, para cada evento, usa um pedido REAL do momento (id e UF de verdade);
  - 5 desses clientes sao membros de aneis de fraude do momento: eles disparam
    rajadas (varios pedidos caros em poucos minutos) -> o padrao que a etapa de
    alerta precisa aprender;
  - os campos que so existem no STREAMING (quando o evento aconteceu, quanto
    demorou para chegar, a forma de pagamento e o valor como micro-transacao
    da compra) sao PLANTADOS aqui, com semente propria derivada da semente 42
    do momento e do nome 'streaming'. O momento nao tem esses campos.

Tudo deterministico: mesmos bytes em qualquer maquina, porque o momento e
congelado e a semente e fixa.
"""
import csv
import hashlib
import os

UFS = ("SP", "MG", "RJ")

# semente propria, derivada da semente 42 do momento e do nome da extensao
SEMENTE = int(hashlib.sha256(b"streaming-eventos:42").hexdigest(), 16) % (2 ** 32)


def diretorio_momento(momento):
    """A pasta do momento montada pela imagem liga-dados (/momento/<momento>)."""
    base = os.getenv("LIGA_MOMENTO_DIR", "/momento")
    d = os.path.join(base, momento)
    return d if os.path.isdir(d) else None


def _abrir(momento, *partes):
    d = diretorio_momento(momento)
    if not d:
        raise FileNotFoundError(
            "momento '%s' nao encontrado em %s: rode 'make subir' (a imagem "
            "liga-dados entrega /momento)." % (momento, os.getenv("LIGA_MOMENTO_DIR", "/momento")))
    return os.path.join(d, *partes)


def pedidos_por_cliente(momento):
    """Os pedidos do momento entregues em SP, MG e RJ, por pessoa.

    Devolve {id_pessoa: [(id_pedido, uf), ...]} com os pedidos ordenados por
    id_pedido (deterministico). So le o momento; nunca o altera.
    """
    caminho = _abrir(momento, "universo", "pedidos.csv")
    por = {}
    with open(caminho, encoding="utf-8") as f:
        # colunas: id,id_pessoa,dt_venda,valor_total,fraude,motivo,geohash,lat,lon,disp,device,uf,tel
        for r in csv.reader(f):
            uf = r[11]
            if uf not in UFS:
                continue
            por.setdefault(int(r[1]), []).append((int(r[0]), uf))
    for c in por:
        por[c].sort()
    return por


def membros_fraude(momento):
    """As pessoas que sao membros de aneis de fraude do momento (ordenadas)."""
    caminho = _abrir(momento, "universo", "aneis_fraude_membros.csv")
    membros = set()
    with open(caminho, encoding="utf-8") as f:
        # colunas: id_anel, id_pessoa
        for r in csv.reader(f):
            membros.add(int(r[1]))
    return sorted(membros)


def escolher_clientes(momento, n_clientes=80, n_fraude=5, min_pedidos_fraude=4):
    """Escolhe os clientes do fluxo a partir do momento, de forma deterministica.

    Devolve (clientes_fraude, clientes_normais, pedidos_por_cliente):
      - clientes_fraude: os primeiros n_fraude membros de anel de fraude (por id)
        com pedidos suficientes para uma rajada;
      - clientes_normais: os (n_clientes - n_fraude) clientes com MAIS pedidos,
        fora dos aneis de fraude (desempate por id);
    """
    por = pedidos_por_cliente(momento)
    membros = membros_fraude(momento)
    fraude = [m for m in membros if len(por.get(m, [])) >= min_pedidos_fraude][:n_fraude]
    reservados = set(membros)
    normais = sorted((p for p in por if p not in reservados),
                     key=lambda p: (-len(por[p]), p))[:n_clientes - n_fraude]
    return fraude, normais, por
