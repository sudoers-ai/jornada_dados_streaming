**Dica 3: como resolver.** Troque a `CHAVE` para `id_cliente`. Assim, todos os
pedidos de um cliente caem na MESMA particao e sao lidos na ordem em que o produtor
os publicou (a ordem do log). E a mesma ideia da etapa 2. Nao mexa em
`chamados.log_p3`: o conserto e so na chave.
