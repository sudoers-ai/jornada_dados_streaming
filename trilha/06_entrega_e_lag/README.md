# 6. Entrega e atraso de consumo

> ⬅️ [README principal](../../README.md) · Etapa 6 de 8 · **extra** (nao conta na nota, mas prepara o replay)

| | |
|---|---|
| **Voce constroi** | `resposta/06_entrega.py`: consumo que aguenta a queda do job |
| **Grava em** | `stream.consumo_firme` |
| **Tempo** | ~45 minutos |

## Por que esta etapa existe

Um job de streaming cai — sempre cai. O que acontece com os eventos que ele
estava processando? Se ele confirmar (commit) o offset **antes** de gravar,
perde eventos. Se gravar duas vezes a mesma coisa quando reinicia, duplica. O
caminho firme: **confirmar o offset so depois de gravar**, e **gravar de forma
idempotente** (a mesma mensagem duas vezes nao vira duas linhas). Assim, depois
da queda, nada se perde e nada duplica, e o **lag** (quantos eventos faltam
consumir) volta a zero.

## Sua vez

Crie **`resposta/06_entrega.py`** que:

1. consome `pedidos` num grupo seu, **sem auto-commit**, gravando cada
   `id_pedido` em `stream.processados(id_pedido int PRIMARY KEY)` com
   `ON CONFLICT DO NOTHING` (idempotente);
2. simula uma **queda**: para no meio sem confirmar o ultimo lote, e retoma do
   ultimo offset confirmado;
3. ao fim, mede e grava `stream.consumo_firme(total int, duplicados int, lag int)`:
   `total` = linhas distintas processadas, `duplicados` = 0, `lag` = soma do
   lag nas particoes (fim da particao menos offset confirmado).

```bash
make rodar f=resposta/06_entrega.py
make conferir e=6
```

## Como saber que deu certo

Total 600, duplicados 0, lag 0: mesmo com a queda, nada se perdeu e nada
duplicou, e o consumo alcançou o fim do topico.

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `total` menor que 600 | o commit veio antes da gravacao: confirme o offset DEPOIS de gravar |
| `duplicados` > 0 | a gravacao nao e idempotente: use a chave id_pedido e ON CONFLICT |
| `lag` > 0 | sobrou evento sem consumir: rode de novo ate zerar |

## Antes de seguir

* [ ] `make conferir e=6` termina com **Etapa 6 conferida**

---

# ➡️ Continue em [trilha/07_replay/README.md](../07_replay/README.md)
