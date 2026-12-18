# O relatorio por minuto perde pedido e some com os atrasados

**De:** Carla, do time de dados

> O relatorio de pedidos por minuto esta com menos pedido do que o banco: alguns
> minutos aparecem vazios e o total não fecha com os 600 do dia. Quando eu olho os
> "atrasados", aparece gente que comprou quase na hora. So uns poucos pedidos
> chegaram MESMO muito atrasados; o resto chegou em segundos. O script e o
> `chamados/p2.py`. O que esta derrubando esses pedidos?

**Esta resolvido quando:** a janela por minuto conta **todo pedido que chegou dentro da tolerancia** (pela hora do evento), e so o que passou da tolerancia e contado a parte. As chegadas não foram alteradas.

## Como resolver

1. Rode e veja os numeros: `make rodar f=chamados/p2.py`
2. Olhe o atraso de cada pedido (no `chamados/p2.py` ou com `make psql`): quase todos chegaram em segundos.
3. Corrija o `chamados/p2.py` e rode de novo.
4. Confira: `make conferir c=p2`

Não mexa em `chamados.chegadas`: e o atraso real de cada pedido. O conserto e na tolerancia da janela.
