# 2. Ordem e particao

> ⬅️ [README principal](../../README.md) · Etapa 2 de 8 · **conta na nota**

| | |
|---|---|
| **Voce constroi** | `resposta/02_ordem.py`: a leitura em ordem por cliente |
| **Grava em** | `stream.ordem` |
| **Tempo** | ~30 minutos |

## Por que esta etapa existe

Um topico tem varias **particoes**, lidas em paralelo. O Kafka so garante
ordem **dentro de uma particao**. A particao de cada evento sai da sua
**chave**: mesma chave, mesma particao, ordem preservada.

Se a chave for o `id_cliente`, todos os eventos de um cliente caem na mesma
particao e sao lidos na ordem em que entraram no log. Se a chave for errada
(ou nenhuma), os eventos de um cliente se espalham pelas particoes, e quem le
os ve **embaralhados** — e a historia daquele cliente fica fora de ordem.

## Passo a passo

Voce ja publicou `pedidos` com `key=str(e["id_cliente"])` na etapa 1. Agora
**leia** o topico e reconstrua, para cada cliente, a sequencia dos seus pedidos
na ordem em que foram lidos.

```python
from liga import kafka_util as k
porc = {}
for v in k.consumir("pedidos", grupo="ordem"):
    porc.setdefault(v["id_cliente"], []).append(v["id_pedido"])
```

## Sua vez

Crie **`resposta/02_ordem.py`** que:

1. le o topico `pedidos`;
2. para cada cliente, guarda a lista dos `id_pedido` **na ordem lida**;
3. grava em `stream.ordem(id_cliente int, id_pedido int, pos int)`, em que `pos`
   e a posicao (0, 1, 2, ...) do pedido na sequencia do cliente.

```bash
make rodar f=resposta/02_ordem.py
make conferir e=2
```

## Como saber que deu certo

A conferencia tem a ordem certa de cada cliente (a ordem do log). Se algum
cliente vier fora de ordem, a chave do topico nao e o `id_cliente`: volte a
etapa 1 e publique com `key=str(e["id_cliente"])`.

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `cliente(s) fora de ordem` | a chave nao e o id_cliente; recrie o topico na etapa 1 |
| `nada gravado em stream` | rode `resposta/02_ordem.py` |

## Antes de seguir

* [ ] `make conferir e=2` termina com **Etapa 2 conferida**

---

# ➡️ Continue em [trilha/03_cdc/README.md](../03_cdc/README.md)
