# O total de pedidos no painel esta maior que o real

**De:** Diego, da Engenharia de Dados

> Depois que o consumidor caiu e voltou, o total de pedidos do dia ficou maior
> que o de verdade, e alguns minutos aparecem inflados. O Kafka reentregou
> mensagens que o job ja tinha lido, e o `chamados/j3.py` contou de novo.

**Esta resolvido quando:** `chamados.total_j3` e a contagem por minuto `chamados.contagem_j3` batem com o movimento real (um pedido conta uma vez), e o lote de entrada não foi alterado.

## Como resolver

1. Rode e veja o total: `make rodar f=chamados/j3.py`
2. Corrija o `chamados/j3.py` e rode de novo.
3. Confira: `make conferir c=j3`
