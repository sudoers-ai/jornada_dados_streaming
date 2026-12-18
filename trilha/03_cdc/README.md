# 3. CDC: o banco virando eventos

> ⬅️ [README principal](../../README.md) · Etapa 3 de 8 · **conta na nota**

| | |
|---|---|
| **Você constroi** | `resposta/03_cdc.py`: o Debezium ligado e o estado reconstruido |
| **Grava em** | `stream.cdc_ops` e `stream.cdc_estado` |
| **Precisa de** | `make cdc` (sobe o Kafka Connect + Debezium) |
| **Tempo** | ~50 minutos |

## Por que esta etapa existe

Nem todo evento comeca como mensagem: muita coisa nasce como uma **mudanca no
banco** (um cadastro novo, uma cidade corrigida, um cliente removido). O
**CDC** (Change Data Capture) le o log de transacoes do Postgres e transforma
cada `INSERT`, `UPDATE` e `DELETE` em um evento no Kafka, sem o banco nem a
aplicacao precisarem saber. A ferramenta e o **Debezium**.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [DBRE com PostgreSQL | Aula 23 – Durabilidade, WAL e streaming: ler o log para fazer CDC](https://www.youtube.com/watch?v=lddXcbE1zPs)
<!-- videos:fim -->

## Passo a passo

### 1. Suba o Connect

O Kafka Connect e pesado (uma JVM), por isso ele so sobe quando você pede:

```bash
make cdc
```

### 2. Registre o conector

A configuracao esta em [`debezium/clientes.json`](../../debezium/clientes.json): ela liga o
Debezium na tabela `loja.clientes` e publica no topico `loja_cdc.loja.clientes`.
Registre com um POST na API do Connect:

```python
import json, requests, os
cfg = json.load(open("debezium/clientes.json"))
requests.post(os.environ["CONNECT_URL"] + "/connectors", json=cfg)
```

### 3. Faca mudancas e veja virarem eventos

A sequencia de mudancas e fixa (liga.cdc): 5 inserts, 3 updates e 2 deletes.
Aplique-a e consuma o topico, montando a contagem por operacao e o **estado
atual** de cada cliente (a ultima cidade; quem foi apagado some).

```python
from liga import cdc, kafka_util as k
from liga.pg import conexao
# aplique cdc.sql_mutacoes() na tabela loja.clientes, uma linha por vez
# depois consuma "loja_cdc.loja.clientes": cada evento tem v["op"] (c/u/d),
# v["after"] (c, u) e v["before"] (d)
```

## Sua vez

Crie **`resposta/03_cdc.py`** que:

1. registra o conector do Debezium (espere ele ficar `RUNNING`);
2. aplica `cdc.sql_mutacoes()` em `loja.clientes` (uma mudanca por vez);
3. consome `loja_cdc.loja.clientes` e conta as operacoes (c, u, d);
4. reconstroi o estado atual e grava:
   - `stream.cdc_ops(op text, n int)`;
   - `stream.cdc_estado(id_cliente int, cidade text)`.

```bash
make rodar f=resposta/03_cdc.py
make conferir e=3
```

## Como saber que deu certo

A conferencia espera 5 inserts, 3 updates, 2 deletes, e o estado final com 3
clientes (os que sobraram, cada um com a ultima cidade).

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `connector nao ficou RUNNING` | `make logs s=connect`; confira que `make cdc` subiu o Connect |
| vieram eventos `op=r` | snapshot ligado; a config usa `snapshot.mode=never` — recrie o conector |
| estado errado nos deletes | a tabela precisa de `REPLICA IDENTITY FULL` (ja vem no DDL) |

## Antes de seguir

* [ ] `make conferir e=3` termina com **Etapa 3 conferida**

---

# ➡️ Continue em [trilha/04_janelas/README.md](../04_janelas/README.md)
