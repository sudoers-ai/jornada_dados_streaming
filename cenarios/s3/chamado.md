# O mesmo cliente aparece com duas cidades

**De:** Diego, da Engenharia de Dados

> No painel de clientes, um cliente que mudou para Guarulhos ainda aparece como
> Sao Paulo, e dois clientes que a gente apagou voltaram a aparecer. A gente usa o
> CDC do Debezium para refletir o banco, mas parece que os eventos estao sendo
> aplicados em ordem trocada e ate repetidos. O consumidor que reconstroi o estado
> e o `chamados/s3.py`, e o fluxo de CDC esta em `chamados.cdc_log_s3`.

**Esta resolvido quando:** `chamados.estado_s3` tem **a ultima cidade de cada cliente** (e os clientes apagados nao aparecem), e o log de CDC nao foi alterado.

## Como resolver

1. Rode e veja o estado reconstruido: `make rodar f=chamados/s3.py`
2. Olhe o log com `make psql`: `SELECT entrega, lsn, op, id_cliente, cidade FROM chamados.cdc_log_s3 ORDER BY entrega;`. A ordem de `entrega` bate com a de `lsn`?
3. Corrija o `chamados/s3.py` e rode de novo.
4. Confira: `make conferir c=s3`

Nao mexa em `chamados.cdc_log_s3`: em producao os eventos chegam assim mesmo, fora de ordem e as vezes repetidos. O conserto e em como voce os aplica.
