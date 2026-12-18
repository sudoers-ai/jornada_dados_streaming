**Dica 2: o que esta errado.** O painel retoma do `offset_salvo` (200): ele comeca a
contar do pedido 200 em diante e perde tudo o que veio antes — a manha. E o mesmo erro de
um consumidor com `auto.offset.reset=latest`: ao voltar, so ve o que chega dali pra frente.
