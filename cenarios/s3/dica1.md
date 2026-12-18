**Dica 1: onde olhar.** Olhe o `ORDENAR_POR` no topo do `chamados/s3.py`: hoje os
eventos são aplicados na ordem de `entrega` (a ordem em que chegaram ao consumidor).
No log, compare a coluna `entrega` com a coluna `lsn`. Elas estao na mesma ordem? O
que cada uma representa?
