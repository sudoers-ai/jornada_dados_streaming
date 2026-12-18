# Desafios

> ⬅️ [README principal](../README.md)

Terminou a trilha? Estes desafios vao alem do passo a passo. Escolha pelo seu
nível. Eles não tem conferencia automatica: valem como estudo e conversa com o
professor.

## Para firmar

- **Mais particoes.** Suba o topico `pedidos` para 6 particoes e observe como os
  eventos de um cliente continuam numa so. O que muda no paralelismo?
- **Outra janela.** Conte pedidos por **5 minutos** em vez de 1. Depois, janela
  **deslizante** (a cada minuto, olhando os ultimos 5).

## Para ir alem

- **Spark Structured Streaming.** Refaca a etapa 4 (janelas) com o Spark lendo o
  topico `pedidos`, em modo local. Compare o código e o peso com o consumidor em
  Python. (O ambiente foi desenhado para caber em 8 GB sem o Spark; rode-o so se
  a sua maquina tiver folga.)
- **Exactly-once de verdade.** Use transacoes do Kafka no job da etapa 6 e
  compare com a abordagem idempotente.
- **Alerta pelo canal.** Em vez de gravar no Postgres, publique o alerta da
  etapa 8 num topico `alertas` e consuma com um segundo programa.

Os **chamados do dia a dia** (Junior, Pleno e Senior) são a continuacao natural:
`make cenarios`.
