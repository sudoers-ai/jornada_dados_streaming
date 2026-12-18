**Dica 1: onde olhar.** No `chamados/j3.py`, veja `total = len(movimento)`. Rode
`make psql` e compare: `SELECT count(*), count(DISTINCT id_pedido) FROM chamados.lote_dup;`.
Os dois numeros sao iguais?
