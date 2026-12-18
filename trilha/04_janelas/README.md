# 4. Janelas por tempo de evento

> ⬅️ [README principal](../../README.md) · Etapa 4 de 8 · **conta na nota**

| | |
|---|---|
| **Voce constroi** | `resposta/04_janelas.py`: pedidos por minuto, pela hora do evento |
| **Grava em** | `stream.janela` |
| **Tempo** | ~40 minutos |

## Por que esta etapa existe

"Quantos pedidos por minuto?" parece simples, mas tem uma armadilha: contar
pela hora em que o evento **chegou** (`ts_log`) ou pela hora em que ele
**aconteceu** (`ts_evento`)? Um pedido das 8h01 que so chega as 8h20 pertence
ao minuto das **8h01**. Agrupar pela hora do evento (janela fixa de 1 minuto) e
o que faz a contagem bater com a realidade do negocio.

## Passo a passo

Leia `pedidos` e conte por minuto de `ts_evento` (zere os segundos):

```python
import datetime as dt
from liga import kafka_util as k
cont = {}
for v in k.consumir("pedidos", grupo="janelas"):
    m = dt.datetime.fromisoformat(v["ts_evento"]).replace(second=0, microsecond=0)
    cont[m] = cont.get(m, 0) + 1
```

## Sua vez

Crie **`resposta/04_janelas.py`** que le `pedidos`, conta por minuto de
**`ts_evento`** e grava em `stream.janela(minuto timestamp, pedidos int)`.

```bash
make rodar f=resposta/04_janelas.py
make conferir e=4
```

## Como saber que deu certo

A soma tem que dar 600, e a contagem por minuto tem que bater com a hora do
evento. Se voce contou por `ts_log`, a conferencia avisa: os minutos vao
bater com a hora de chegada, nao com a do evento.

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `contou pela hora de CHEGADA` | troque `ts_log` por `ts_evento` |
| a soma nao da 600 | voce filtrou algo; conte todos os eventos |

## Antes de seguir

* [ ] `make conferir e=4` termina com **Etapa 4 conferida**

---

# ➡️ Continue em [trilha/05_dados_atrasados/README.md](../05_dados_atrasados/README.md)
