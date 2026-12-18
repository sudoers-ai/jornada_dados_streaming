**Dica 2: o que esta errado.** Com a chave `uf`, os pedidos de um cliente se
espalham por varias particoes (uma por uf). O consumidor le uma particao inteira,
depois a outra, entao os pedidos SP de um cliente vem todos antes dos RJ dele,
mesmo que no tempo tenham se alternado. A ordem por cliente se perde. A chave tem
que manter cada cliente numa particao so.
