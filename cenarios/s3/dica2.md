**Dica 2: o que esta errado.** O `lsn` e a posicao real do evento no log de
transacoes do banco (a ordem em que as mudancas REALMENTE aconteceram). A `entrega`
e a ordem em que o consumidor recebeu, que pode vir trocada e com reentregas.
Aplicando por `entrega`, um `INSERT` antigo chega depois de um `UPDATE` novo e
sobrescreve o valor certo; um `DELETE` antigo chega antes do `INSERT` e não apaga
nada. Por isso a cidade antiga vence e os apagados voltam.
