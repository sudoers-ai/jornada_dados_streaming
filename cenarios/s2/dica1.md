**Dica 1: onde olhar.** Olhe o `ORDEM` no topo do `chamados/s2.py` e o trecho do
"lote da queda". Hoje o job confirma o offset (commit) ANTES de gravar os pedidos.
Se ele cai entre o commit e a gravacao, o que acontece com aquele lote quando o
job reinicia e retoma do offset ja confirmado?
