# 7. Replay e reprocessamento

> ⬅️ [README principal](../../README.md) · Etapa 7 de 8 · **extra** (não conta na nota, mas prepara o alerta)

| | |
|---|---|
| **Você constroi** | `resposta/07_replay.py`: o reprocessamento com a regra corrigida |
| **Grava em** | `stream.replay` |
| **Tempo** | ~40 minutos |

## Por que esta etapa existe

A regra de fraude estava errada a semana toda: so olhava o valor, e alto demais
(acima de R$ 5.000), entao quase nada disparava. Corrigida a regra, não basta
valer **dali para a frente**: e preciso **refazer o historico inteiro**. Como o
Kafka guarda o log, da para **voltar ao inicio** (reposicionar o offset) e
reprocessar tudo com a regra nova. Isso e o **replay**.

## Passo a passo

A regra certa esta pronta em `liga.fluxo.alertas_fraude`: um pedido dispara
alerta quando, na janela deslizante de 10 minutos de evento, o mesmo cliente
acumulou 4+ pedidos **e** a soma passou de R$ 2.000. A regra antiga usava o
valor errado (R$ 5.000) e sem janela por cliente.

## Sua vez

Crie **`resposta/07_replay.py`** que:

1. le o topico `pedidos` do inicio (replay);
2. calcula os alertas com a **regra antiga** (`valor_min=500000`) e com a
   **regra corrigida** (o padrao de `liga.fluxo.alertas_fraude`);
3. grava `stream.replay(fase text, id_pedido int)` com `fase='antes'` (regra
   antiga) e `fase='depois'` (regra corrigida).

```bash
make rodar f=resposta/07_replay.py
make conferir e=7
```

## Como saber que deu certo

A regra antiga alertava pouco (ou nada); o replay com a regra corrigida refaz o
historico e encontra todas as rajadas. A conferencia compara os dois.

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `antes` e `depois` iguais | você usou a mesma regra nas duas fases |
| `depois` não bate | o replay não leu o historico inteiro: leia do inicio |

## Antes de seguir

* [ ] `make conferir e=7` termina com **Etapa 7 conferida**

---

# ➡️ Continue em [trilha/08_alerta_de_fraude/README.md](../08_alerta_de_fraude/README.md)
