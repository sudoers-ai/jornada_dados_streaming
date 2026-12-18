**Dica 1: onde olhar.** Olhe o `TOLERANCIA_S` no topo do `chamados/p2.py`. Com
`make psql`, veja o atraso dos pedidos:
`SELECT atraso_s, count(*) FROM chamados.chegadas GROUP BY atraso_s ORDER BY 1;`.
Quantos chegaram com mais de dois minutos de atraso? E com menos?
