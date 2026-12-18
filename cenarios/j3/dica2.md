**Dica 2: o que esta errado.** O `chamados.lote_dup` tem o mesmo `id_pedido` mais de
uma vez: sao as reentregas do Kafka (entrega ao menos uma vez). O script conta cada linha,
entao os pedidos repetidos sobem o total e inflam alguns minutos.
