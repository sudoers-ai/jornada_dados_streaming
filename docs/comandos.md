# Comandos do dia a dia

> ⬅️ [README principal](../README.md)

Todo `make` e um atalho para um `docker compose`. A lista inteira: `make ajuda`.

## Ambiente

| Comando | O que faz |
|---|---|
| `make verificar` | confere Docker, portas (9620-9622) e memoria antes de subir |
| `make subir` | sobe o Kafka, o Postgres e o lab, e gera os dados |
| `make cdc` | sobe também o Kafka Connect + Debezium (so a etapa 3) |
| `make status` | onde eu parei? servicos e placar |
| `make derruba` | para os containers (mantem os dados) |
| `make limpar` | apaga os volumes do Kafka e do Postgres |
| `make consertar` | recria os containers sem apagar os dados |
| `make logs s=kafka` | segue os logs de um servico |
| `make diagnostico` | junta tudo que o instrutor precisa para ajudar |

## Trabalho

| Comando | O que faz |
|---|---|
| `make rodar f=resposta/01_fila.py` | roda um arquivo .py no container lab |
| `make shell` | abre um shell no container lab |
| `make psql` | abre o psql no banco da loja |
| `make topicos` | lista os topicos do Kafka |

## Provas

| Comando | O que faz |
|---|---|
| `make conferir e=N` | confere a etapa N |
| `make conferir c=j1` | confere um chamado |
| `make progresso` | o placar da trilha |
| `make gabarito e=N` | roda por você o job de referencia da etapa |

## Chamados

| Comando | O que faz |
|---|---|
| `make cenarios` | a lista dos chamados |
| `make cenario c=j1` | abre um chamado (c=0 desfaz os abertos) |
| `make dica c=j1` | a proxima dica |
