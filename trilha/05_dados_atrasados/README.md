# 5. Dados atrasados e watermark

> ⬅️ [README principal](../../README.md) · Etapa 5 de 8 · **conta na nota**

| | |
|---|---|
| **Você constroi** | `resposta/05_atrasados.py`: a tolerancia a atraso |
| **Grava em** | `stream.janela_pontual` e `stream.atrasados` |
| **Tempo** | ~40 minutos |

## Por que esta etapa existe

Na etapa 4 você contou todo mundo no fim, com calma. Em tempo real, você não
pode esperar para sempre: em algum momento fecha o minuto e segue. Mas alguns
eventos chegam **muito atrasados** (um celular que ficou sem sinal). A
**watermark** e a regra que diz "até quanto de atraso eu ainda espero": o que
chega dentro da tolerancia entra na sua janela; o que chega depois e **contado
a parte**, sem baguncar os numeros ja fechados.

Aqui a tolerancia e de **120 segundos**. Um evento esta atrasado quando
`ts_log - ts_evento > 120s`.

## Sua vez

Crie **`resposta/05_atrasados.py`** que le `pedidos` e, para cada evento,
calcula o atraso (`ts_log - ts_evento`):

- **dentro** de 120s: conta no minuto do `ts_evento`;
- **fora** de 120s: soma no total de atrasados.

Grave `stream.janela_pontual(minuto timestamp, pedidos int)` (so os pontuais) e
`stream.atrasados(total int)`.

```bash
make rodar f=resposta/05_atrasados.py
make conferir e=5
```

## Como saber que deu certo

A contagem pontual por minuto bate com o esperado, e o total de atrasados
também (são os eventos com mais de 120s de atraso). Nenhum evento some: ou
entra na janela, ou e contado a parte.

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `nao bate com o esperado` | o atraso e `ts_log - ts_evento`, em segundos; a tolerancia e 120 |
| atrasados = 0 | você não comparou ts_log com ts_evento; nenhum ficou de fora |

## Antes de seguir

* [ ] `make conferir e=5` termina com **Etapa 5 conferida**

---

# ➡️ Continue em [trilha/06_entrega_e_lag/README.md](../06_entrega_e_lag/README.md)
