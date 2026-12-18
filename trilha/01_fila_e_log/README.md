# 1. A fila e o log

> ⬅️ [README principal](../../README.md) · Etapa 1 de 8 · **conta na nota**

| | |
|---|---|
| **Voce constroi** | `resposta/01_fila.py`: um produtor e dois grupos de consumo |
| **Grava em** | `stream.topico` e `stream.leitura` (no Postgres) |
| **Tempo** | ~40 minutos |

## Por que esta etapa existe

A fraude da Liga e descoberta no dia seguinte, quando o relatorio roda. A
diretoria quer o alerta em **segundos**. O primeiro passo e parar de pensar em
"arquivos que chegam" e passar a pensar em um **log de eventos**: uma fila onde
cada pedido entra uma vez, na ordem em que acontece, e de onde varios programas
leem **sem se atrapalhar**.

Esse log e o Apache Kafka. Um **topico** e um fluxo de eventos (aqui, o topico
`pedidos`). Cada **grupo de consumo** le o topico inteiro no seu proprio ritmo:
o painel e o antifraude podem ler os mesmos pedidos sem um atrapalhar o outro.

> 📺 **Para a aula** (~20 min):
>
> - [Aula 18 - Streaming](https://www.youtube.com/watch?v=gnHJrsGMIQc&list=PLD3-a_5KsN3kBwoeBT78q1ZyARwtwhjwT&index=39)
> - [Aula 15 - Ferramentas para Realtime](https://www.youtube.com/watch?v=PHh2s2NsfoQ&list=PLD3-a_5KsN3kBwoeBT78q1ZyARwtwhjwT&index=36)

## Passo a passo

### 1. Confira que o ambiente esta no ar

```bash
make status
```

Tem que dizer **3 de 3 prontos** (`kafka`, `postgres`, `lab`). Se nao disser: `make subir`.

### 2. Conheca os eventos

O `make subir` ja gerou o fluxo canonico em `dados/eventos.jsonl` (600 pedidos,
sempre os mesmos, em qualquer maquina). Espie o primeiro:

```bash
head -1 dados/eventos.jsonl
```

Cada evento tem `id_pedido`, `id_cliente`, `uf`, `valor_centavos`, `ts_evento`
(quando a compra aconteceu) e `ts_log` (quando chegou ao log).

### 3. As ferramentas

Voce nao fala com o Kafka no osso: o modulo `liga.kafka_util` tem os atalhos.

```python
from liga import kafka_util as k
eventos = k.carregar_eventos()          # os 600 eventos
k.criar_topico("pedidos", particoes=3, limpar=True)
p = k.produtor()
for e in eventos:
    p.produce("pedidos", key=str(e["id_cliente"]), value=k.dumps(e))
p.flush()
# ler o topico inteiro, num grupo de consumo chamado "painel":
valores = k.consumir("pedidos", grupo="painel")
```

## Sua vez

Crie o arquivo **`resposta/01_fila.py`** (a sua resposta, so sua) que:

1. cria o topico `pedidos` com **3 particoes** e publica os 600 eventos, com a
   **chave = `id_cliente`**;
2. le o topico inteiro em **dois grupos de consumo diferentes** (ex.: `painel` e
   `antifraude`) e conta quantos pedidos cada um viu;
3. grava o resultado no Postgres (use `liga.pg.conexao()`):
   - `stream.topico(nome text, pedidos int)` com a linha `('pedidos', 600)`;
   - `stream.leitura(grupo text, pedidos int)` com uma linha por grupo.

Rode:

```bash
make rodar f=resposta/01_fila.py
```

## Como saber que deu certo

```bash
make conferir e=1
```

Tem que mostrar: o topico `pedidos` com 600 eventos, e **dois grupos** que leram
o fluxo inteiro (cada um 600). Se um grupo leu menos, ele comecou depois do
inicio do topico (use `offset="earliest"`, ja o padrao do `consumir`).

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `nada gravado em stream` | voce rodou `resposta/01_fila.py`? (`make rodar f=...`) |
| um grupo leu menos de 600 | o grupo nao leu do inicio; recrie o topico (`limpar=True`) e use `earliest` |
| `UNKNOWN_TOPIC_OR_PART` | o topico nao existe: `criar_topico` antes de produzir |

Mais casos no [FAQ](../../docs/faq.md).

## Antes de seguir

* [ ] `make conferir e=1` termina com **Etapa 1 conferida**

---

# ➡️ Continue em [trilha/02_ordem_e_particao/README.md](../02_ordem_e_particao/README.md)
