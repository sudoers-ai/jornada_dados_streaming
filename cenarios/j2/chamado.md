# O painel voltou e pulou os pedidos da manha

**De:** Beto, do painel de operacoes

> O painel ficou fora ontem a tarde. Quando voltou hoje, o grafico de pedidos
> por minuto comeca do meio do dia: a manha inteira sumiu do painel. Mas os
> pedidos da manha aconteceram! O código do painel e o `chamados/j2.py`.

**Esta resolvido quando:** `chamados.contagem_j2` tem a contagem por minuto do **fluxo inteiro** (a manha de volta), e o offset salvo não foi alterado.

## Como resolver

1. Rode e veja o que sai: `make rodar f=chamados/j2.py`
2. Corrija o `chamados/j2.py` e rode de novo.
3. Confira: `make conferir c=j2`
