**Dica 2: o que esta errado.** Os dois relatorios estao no MESMO grupo de consumo
(`relatorios`). Num grupo, o Kafka DIVIDE as particoes entre os consumidores: um
pega umas, o outro pega as outras, e nenhum ve o fluxo inteiro. Isso serve para
escalar UM relatorio em varias maquinas, não para rodar relatorios diferentes.
Por isso 380 + 212 da o total, mas nenhum sozinho bate.
