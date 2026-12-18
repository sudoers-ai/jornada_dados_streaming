**Dica 3: como resolver.** Faca a contagem **idempotente**: use cada `id_pedido` uma
vez so. Por exemplo, guarde os `id_pedido` ja vistos num `set` e ignore os repetidos
antes de contar. Não apague linhas de `chamados.lote_dup`: o conserto e na contagem.
