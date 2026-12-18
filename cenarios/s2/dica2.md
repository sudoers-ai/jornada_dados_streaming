**Dica 2: o que esta errado.** Confirmar o offset antes de gravar e "no maximo uma
vez" (at-most-once): o job marca que ja leu o lote, cai antes de gravar, e ao
retomar comeca DEPOIS dele. Aquele lote se perde para sempre, por isso somem ~100
pedidos. O certo e gravar primeiro e confirmar depois ("ao menos uma vez"); como
pode haver reentrega, a gravacao precisa ser idempotente.
