**Dica 2: o que esta errado.** Um replay não "remenda" o resultado antigo: ele
REFAZ o historico inteiro com a regra nova. Os alertas da regra velha (os pedidos
caros avulsos) eram falsos e não podem sobrar. Partir do estado antigo e somar
mantem esse lixo e ainda pode duplicar. O replay tem que ser idempotente: rodar
de novo da sempre o mesmo resultado, não um resultado que cresce.
